"""Playwright acceptance tests. Pipe av_rental.site_checks.browser_fixtures into stdin."""
import json
import os
import sys
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def login(page, email, password):
    page.locator("#login_email").fill(email)
    page.locator("#login_password").fill(password)
    page.locator("#login_password").press("Enter")


def customer(page, data):
    page.goto("/rental_request")
    expect(page.locator("#catalogue-login")).to_be_visible()
    expect(page.locator("[data-product], #rental-wishlist")).to_have_count(0)
    search = page.locator("#catalogue-search")
    search.fill("missing-" + data["uid"])
    expect(page.locator("#catalogue-empty")).to_be_visible()
    search.fill("")
    expect(page.locator("#rental-catalogue tbody tr").first).to_be_visible()
    page.goto(data["url"])
    assert urlsplit(page.url).path == "/login"
    login(page, data["customer"], data["password"])
    page.locator("#av-signer-name").fill("Test Customer")
    page.locator("#av-signer-email").fill(data["customer"])
    expect(page.get_by_text("Public remark " + data["uid"])).to_be_visible()
    expect(page.locator("#av-appointments")).to_contain_text("Public dock " + data["uid"])
    qr = page.locator("#av-appointments img").first
    expect(qr).to_be_visible()
    assert qr.evaluate("img => img.naturalWidth > 0")
    certificate = page.context.browser.new_page()
    certificate.set_content("<p>Disposable insurance fixture</p>")
    pdf = certificate.pdf(format="A4")
    certificate.close()
    form = page.locator("#av-certificate-form")
    form.locator("input").set_input_files({"name":"insurance.pdf", "mimeType":"application/pdf", "buffer":pdf})
    def is_upload(response):
        request = response.request
        return request.method == "POST" and "submit_insurance" in (request.url + (request.post_data or ""))

    with page.expect_response(is_upload) as uploaded:
        form.locator("button").click()
    assert uploaded.value.ok, uploaded.value.json().get("_server_messages", uploaded.value.status)
    assert uploaded.value.json()["message"] == {"status": "Pending"}
    expect(form).to_be_hidden()
    pad = page.locator("#av-sig-canvas")
    pad.scroll_into_view_if_needed()
    box = pad.bounding_box()
    page.mouse.move(box["x"] + 15, box["y"] + 50)
    page.mouse.down()
    page.mouse.move(box["x"] + 50, box["y"] + 15, steps=6)
    page.mouse.move(box["x"] + 120, box["y"] + 90, steps=8)
    page.mouse.up()
    page.locator("#av-accept-terms").check()
    def is_signature(response):
        request = response.request
        return request.method == "POST" and "sign_online_quote" in ((request.post_data or "") + request.url)

    with page.expect_response(is_signature) as signed:
        page.locator("#av-sig-submit").click()
    assert signed.value.ok, signed.value.json().get("_server_messages", signed.value.status)
    digest = signed.value.json()["message"]["signature_hash"]
    expect(page.locator("code").filter(has_text=digest)).to_be_visible(timeout=12000)
    expect(pad).to_have_count(0)
    expect(page.locator("#av-insurance-status")).to_have_attribute("data-status", "Pending")
    with page.expect_popup() as printed:
        page.locator("#av-print-signed").click()
    copy = printed.value
    expect(copy.locator("#av-quote-copy")).to_contain_text(digest)
    assert not copy.locator("#av-insurance, #av-appointments, script").count()
    assert "Public dock" not in copy.locator("body").inner_text()
    assert copy.pdf(format="A4").startswith(b"%PDF")
    copy.close()
    print("PASS private insurance PDF, pickup QR and isolated signed quote print", flush=True)
    print("PASS customer login redirect, canvas, acceptance and signed reload", flush=True)


def requests(page, data):
    page.goto("/rental_request?embed=1")
    page.locator("[data-product]").first.fill("2")
    page.locator('[name="requested_from"]').fill("2098-04-04T10:00")
    page.locator('[name="requested_until"]').fill("2098-04-06T10:00")
    method = page.locator('[name="fulfilment_method"]')
    address = page.locator('[name="delivery_address"]')
    method.select_option("Delivery")
    expect(address).to_be_visible()
    assert not address.evaluate("e => e.checkValidity()")
    address.fill("Dock 3, Dublin")
    method.select_option("Collection")
    expect(address).to_be_disabled()
    expect(address).to_be_hidden()
    method.select_option("Delivery")
    page.locator("#rental-wishlist button").click()
    expect(page.locator("#request-reference")).to_contain_text("RFQ-")
    print("PASS signed-in embedded rental request and receipt", flush=True)


def shortages(page, data):
    page.goto("/login")
    login(page, data["manager"], data["password"])
    page.wait_for_url("**/desk**")
    page.goto("/desk/gear-list/" + data["empty"])
    page.get_by_role("button", name="Warehouse", exact=True).first.click()
    with page.expect_file_chooser() as picker:
        page.get_by_text("Import SKU and Qty", exact=True).filter(visible=True).first.click()
    picker.value.set_files({"name":"gear.csv", "mimeType":"text/csv", "buffer": b"SKU,Qty\nCONSOLE-GMA,2"})
    expect(page.locator(".modal:visible")).to_contain_text("CONSOLE-GMA")
    with page.expect_response("**/av_rental.smart_tools.equipment_import") as imported:
        page.get_by_role("button", name="Add to Gear List", exact=True).click()
    assert imported.value.ok and len(imported.value.json()["message"]) == 1
    page.goto("/desk/gear-list/" + data["truck"])
    with page.expect_download() as label:
        page.get_by_text("Zebra Labels", exact=True).filter(visible=True).first.click()
    assert "^BCN" in label.value.path().read_text()
    print("PASS CSV review, approved import and ZPL download", flush=True)
    page.goto("/desk/av-rental")
    expect(page.get_by_text("Rental Equipment Revenue", exact=True).filter(visible=True).first).to_be_visible(timeout=12000)
    expect(page.locator(".chart-container:visible").first).to_be_visible(timeout=12000)
    page.goto("/desk/query-report/Revenue%20by%20Rental%20Equipment")
    expect(page.locator(".chart-container").first).to_be_visible(timeout=12000)
    page.locator('.dt-scrollable input[type="checkbox"]').first.check()
    page.get_by_text("Export Selected", exact=True).filter(visible=True).first.click()
    with page.expect_download() as download:
        page.get_by_role("button", name="Export", exact=True).filter(visible=True).last.click()
    csv = download.value.path().read_text()
    assert "Revenue" in csv and len(csv.splitlines()) == 2, csv[:160]
    print("PASS revenue chart and selected-row CSV export", flush=True)
    page.goto("/desk/rental-unit")
    expect(page.get_by_text("Inspections Due", exact=True).first).to_be_visible()
    page.goto("/desk/gear-product-reference")
    page.locator(".list-row .list-row-checkbox").first.check()
    page.get_by_role("button", name="Actions", exact=True).first.click()
    expect(page.get_by_text("Add to Gear List", exact=True).filter(visible=True).first).to_be_visible()
    print("PASS inspection queue and selected-product action", flush=True)
    page.goto("/desk/query-report/Equipment%20Availability")
    page.locator(".av-shortage").first.click()
    methods = page.locator('.modal:visible select[data-fieldname="method"]')
    methods.select_option("rfq")
    expect(methods).to_have_value("rfq")
    methods.select_option("swap")
    expect(page.locator('.modal:visible input[data-fieldname="replacement"]').first).to_be_visible()
    methods.select_option("hire")
    page.get_by_role("button", name="Continue", exact=True).click()
    expect(page.locator('input[data-fieldname="item_code"]:visible').first).not_to_have_value("")
    print("PASS shortage choices and draft sub-hire", flush=True)
    page.goto("/desk/query-report/Equipment%20Availability")
    button = page.locator(".av-shortage").first
    button.click()
    code = button.get_attribute("data-sku")
    methods.select_option("transfer")
    for field in ("source", "target"):
        entry = page.locator(f'.modal:visible input[data-fieldname="{field}"]').first
        # Select the actual Link result. Tabbing before the asynchronous
        # lookup completes can leave its menu covering Continue.
        # Wait for the dialog to settle, then search a prefix. A full value can
        # validate and close the Link dropdown before the selection is made.
        entry.click()
        expect(entry).to_be_focused()
        warehouse = data[field]
        entry.fill(warehouse.rsplit(" - ", 1)[0])
        option = page.locator(".modal:visible p[title]:visible").and_(page.get_by_title(warehouse, exact=True))
        option.first.click()
        expect(entry).to_have_value(warehouse)
        expect(option).to_have_count(0)
    page.get_by_role("button", name="Continue", exact=True).click()
    page.wait_for_url("**/stock-entry/**")
    expect(page.locator('.frappe-control[data-fieldname="items"]:visible').first).to_contain_text(code)
    print("PASS shortage transfer draft contains selected SKU", flush=True)


def board(page, data):
    page.goto("/login")
    login(page, data["operator"], data["password"])
    page.wait_for_url("**/desk**")
    page.goto("/desk/warehouse-day-board")
    incoming = page.locator(".av-supplier-card").filter(has_text=data["inbound"])
    incoming.locator(".av-receive").click()
    with page.expect_response("**/av_rental.subhire_actions.receive_order") as receipt:
        page.get_by_role("button", name="Yes", exact=True).click()
    assert receipt.value.ok and receipt.value.json()["message"]
    expect(incoming).to_have_count(0)
    print("PASS confirmed sub-hire receipt on the Day Board", flush=True)
    page.get_by_role("button", name="Scan Return").first.click()
    page.locator('.modal:visible input[data-fieldname="code"]').fill(data["sku"])
    page.get_by_role("button", name="Process Return").click()
    select = page.locator('.modal:visible select[data-fieldname="rental_line"]')
    expect(select).to_have_value("")
    for line, label in zip(data["lines"], ("Truck A", "Truck B")):
        expect(select.locator(f'option[value="{line}"]')).to_contain_text(label)
    select.select_option(data["lines"][1])
    with page.expect_response("**/av_rental.api.scan_return_on_board") as returned:
        page.get_by_role("button", name="Submit", exact=True).click()
    result = returned.value.json()["message"]
    assert result["ok"] and result["gear_list"] == data["second"]
    assert result["rental_line"] == data["lines"][1]
    cards = page.locator(".av-day-board-card")
    for truck, state in ((data["truck"], "Issued"), (data["second"], "Returned")):
        card = cards.filter(has=page.locator(f'a[href$="/gear-list/{truck}"]'))
        expect(card).to_contain_text("List Status: " + state)
    print("PASS Day Board chooser, selected return and unchanged sibling truck", flush=True)


def packing(page, data):
    page.goto("/desk/rental-project/" + data["project"])
    expect(page.locator(".av-progress")).to_be_visible()
    for attempt in range(2):
        page.goto("/desk/gear-list/" + data["truck"])
        page.get_by_role("button", name="Warehouse", exact=True).first.click()
        page.get_by_text("Packing List", exact=True).filter(visible=True).first.click()
        pane = page.locator(".av-pack")
        expect(pane).to_contain_text(data["sku"])
        expect(pane.locator(":scope > div").first).to_have_css("position", "sticky")
        if not attempt:
            pane.locator("[data-row]").first.select_option("note")
            page.locator('.modal:visible textarea[data-fieldname="note"]').fill("Internal warehouse note")
            with page.expect_response("**/av_rental.operations.packing_note") as note:
                page.get_by_role("button", name="Submit", exact=True).click()
            assert note.value.ok and note.value.json()["message"]
            pane.locator(".av-group").select_option("item_code")
            pane.locator("summary").click()
            pane.locator('[data-col="warehouse"]').uncheck()
        expect(pane.locator(".av-group")).to_have_value("item_code")
        expect(pane.locator('[data-col="warehouse"]')).not_to_be_checked()
    print("PASS project progress, packing note, sticky totals and persisted grouping and columns", flush=True)


def open_scanner(page, data):
    page.goto("/desk/gear-list/" + data["truck"])
    page.get_by_role("button", name="Warehouse", exact=True).first.click()
    page.get_by_text("Scan Checkout / Check-In", exact=True).filter(visible=True).first.click()
    scan = page.locator('.modal:visible input[data-fieldname="scan_input"]')
    # Wait for the scanner to take focus after the opening transition. The
    # keyboard wedge itself cannot refocus an input halfway through a scan.
    expect(scan).to_be_focused()
    return scan


def scanner(page, data):
    path = "**/av_rental.api.commit_scan_batch"
    scan = open_scanner(page, data)
    expect(page.locator(".av-operator").first).to_contain_text(data["operator"])
    # No pause between barcodes. A keyboard wedge must not lose characters
    # while the previous lookup or a dialog update is still pending.
    sent = []

    def record_lookup(request):
        if request.url.endswith("/av_rental.api.resolve_scan"):
            sent.append(request.post_data_json["code"])

    page.on("request", record_lookup)
    try:
        for code in data["units"]:
            page.keyboard.type(code)
            page.keyboard.press("Enter")
        expect(page.locator(".modal:visible tbody tr")).to_have_count(2)
        assert sent == data["units"], sent
        expect(scan).to_have_value("")
    finally:
        page.remove_listener("request", record_lookup)
    with page.expect_response(path) as blocked:
        page.get_by_role("button", name="Commit Scan Batch").click()
    assert blocked.value.status == 417 and "not ready" in blocked.value.json()["_server_messages"]
    print("PASS mixed batch rejected for a retired unit", flush=True)
    # Retrying the ready unit alone succeeds only if the failed HTTP request rolled it back.
    scan = open_scanner(page, data)
    scan.press_sequentially(data["units"][0])
    scan.press("Enter")
    expect(page.locator(".modal:visible tbody tr")).to_have_count(1)
    commit = page.get_by_role("button", name="Commit Scan Batch")
    accepted = {}

    def lose_response(route):
        response = route.fetch()
        assert response.ok, response.status
        accepted.update(response.json()["message"])
        route.abort("connectionreset")

    page.route(path, lose_response, times=1)
    with page.expect_event("requestfailed", predicate=lambda req: req.url.endswith("commit_scan_batch")):
        commit.click()
    with page.expect_response(path) as replay:
        commit.click()
    result = replay.value.json()["message"]
    assert result["existing"] and result["events"] == accepted["events"] and len(result["events"]) == 1
    print("PASS lost response and idempotent scanner replay", flush=True)


def personal_and_mobile(page, data):
    page.goto("/desk/my-rental-schedule")
    expect(page.locator(".av-booking")).to_contain_text("Driver " + data["uid"])
    page.set_viewport_size({"width":390, "height":844})
    page.goto("/desk/rental-scanner")
    gear = page.locator('.layout-main-section input[data-fieldname="gear_list"]:visible').first
    gear.fill(data["truck"])
    page.get_by_text(data["truck"], exact=True).filter(visible=True).first.click()
    page.locator(".av-scan-start").click()
    page.locator('.modal:visible input[data-fieldname="sound"]').check()
    page.get_by_role("button", name="Read RFID tags").click()
    tag = "TAG-WEB-" + data["uid"] + "-READY"
    page.locator('textarea[data-fieldname="tags"]:visible').fill(tag + "\n" + tag.lower())
    page.get_by_role("button", name="Review", exact=True).click()
    expect(page.locator(".modal:visible tbody tr")).to_have_count(1)
    expect(page.locator(".modal:visible tbody")).to_contain_text(tag[4:])
    page.set_viewport_size({"width":1500, "height":950})
    open_scanner(page, data)
    expect(page.locator('.modal:visible input[data-fieldname="sound"]')).to_be_checked()
    print("PASS personal week, phone-sized RFID staging, deduplication and saved scan sounds", flush=True)


def bulk_booking(page, data):
    page.goto("/desk/gear-list/" + data["booking"])
    page.get_by_role("button", name="Warehouse", exact=True).first.click()
    page.get_by_text("Packing List", exact=True).filter(visible=True).first.click()
    page.locator(".av-book-all").click()
    with page.expect_response("**/av_rental.api.issue_gear_list") as issued:
        page.get_by_role("button", name="Confirm", exact=True).click()
    assert issued.value.ok and len(issued.value.json()["message"]["events"]) == 1
    expect(page.locator(".av-pack")).to_contain_text("Issued 2 / 2")
    expect(page.locator(".av-book-all")).to_have_count(0)
    page.goto("/desk/warehouse-day-board")
    card = page.locator(".av-day-board-card").filter(has_text="Bulk " + data["uid"])
    card.locator(".av-list-action").select_option("return")
    page.get_by_role("button", name="Confirm", exact=True).click()
    expect(card).to_contain_text("List Status: Returned")
    print("PASS Book Everything and Day Board return", flush=True)


def project_desk(page, data):
    page.goto("/desk/rental-project")
    page.get_by_text("Project Timeline", exact=True).filter(visible=True).first.click()
    page.locator(".av-booking").filter(has_text="Safety " + data["uid"]).click()
    expect(page.locator(".av-progress progress")).to_be_visible()
    for title, field in (("Equipment","equipment_panel"), ("Crew and Transport","transport_panel"),
                         ("Subrent","subrent_panel"), ("Financial","profit_panel")):
        page.get_by_text(title, exact=True).filter(visible=True).first.click()
        expect(page.locator(f'.frappe-control[data-fieldname="{field}"]:visible').first).to_be_visible()
    expect(page.locator(".av-profit")).to_contain_text("Crew Cost")
    page.get_by_text("Project Documents", exact=True).filter(visible=True).first.click()
    picker = page.locator('select[data-fieldname="document"]:visible')
    expect(picker.locator("option")).to_have_count(5)
    picker.select_option("quote")
    with page.expect_popup() as popup:
        page.get_by_role("button", name="Open", exact=True).click()
    expect(popup.value.get_by_text("Public remark " + data["uid"])).to_be_visible()
    popup.value.close()
    page.get_by_text("Project Documents", exact=True).filter(visible=True).first.click()
    picker.select_option("pat")
    with page.expect_popup() as pat:
        page.get_by_role("button", name="Open", exact=True).click()
    pack = pat.value
    expect(pack.get_by_role("heading", name="PAT inspection list")).to_be_visible()
    issued = pack.locator("tbody tr").filter(has_text="WEB-" + data["uid"] + "-READY")
    expect(issued).to_have_count(1)
    expect(issued).to_contain_text("Current")
    expect(pack.locator("body")).not_to_contain_text("Internal test notes")
    expect(pack.locator("body")).not_to_contain_text("WEB-" + data["uid"] + "-RETIRED")
    expect(pack.get_by_role("button", name="Print")).to_be_visible()
    assert pack.pdf(format="A4").startswith(b"%PDF")
    pack.close()
    print("PASS issued PAT inspection list, retry deduplication and A4 printing", flush=True)
    page.goto("/desk/item")
    page.locator(".list-row .list-row-checkbox").first.check()
    page.get_by_role("button", name="Actions", exact=True).first.click()
    expect(page.get_by_text("Add to Gear List", exact=True).filter(visible=True).first).to_be_visible()
    with page.expect_popup() as labels:
        page.get_by_text("QR Labels", exact=True).filter(visible=True).first.click()
    expect(labels.value.locator("figure img")).to_be_visible()
    labels.value.close()
    print("PASS project timeline, tabs, margin, document picker, Item actions and QR preview", flush=True)


def electronic_invoice(page, data):
    page.goto("/login")
    login(page, data["accounts"], data["password"])
    page.wait_for_url("**/desk**")
    page.goto("/desk/sales-invoice/" + data["invoice"])
    page.get_by_text("Electronic Invoice Validation", exact=True).filter(visible=True).first.click()
    panel = page.locator(".av-invoice-validation:visible")
    expect(panel.locator("details")).to_have_count(3)
    expect(panel.locator('[data-profile="ubl23"] summary')).to_contain_text("Passed")
    expect(panel.locator('[data-profile="facturx"] summary')).to_contain_text("Passed")
    peppol = panel.locator('[data-profile="peppol"]')
    peppol.locator("summary").click()
    expect(peppol).to_contain_text("PEPPOL-EN16931-R003")
    panel.locator('input[type="text"]').fill("PO-123")
    expect(peppol.locator("summary")).to_contain_text("Passed", timeout=12000)
    expect(peppol).not_to_contain_text("PEPPOL-EN16931-R003")
    with page.expect_response("**/av_rental.desk_tools.validate_invoice") as checked:
        panel.get_by_role("button", name="Recheck").click()
    assert checked.value.ok and "7300010000001" not in checked.value.text()
    print("PASS invoice preview, expanded Peppol error, automatic correction and recheck", flush=True)


def main():
    if not __debug__:
        raise RuntimeError("Browser checks require assertions")
    origin = sys.argv[1]
    if origin != f"http://safety.localhost:{urlsplit(origin).port}":
        raise ValueError("Supply the local disposable site origin")
    data = json.load(sys.stdin)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        for steps in ([customer, requests], [board, packing, personal_and_mobile, bulk_booking, scanner], [shortages, project_desk], [electronic_invoice]):
            page = browser.new_page(base_url=origin, viewport={"width": 1500, "height": 950})
            page.set_default_timeout(12000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text) if "Error connecting to socket.io" in msg.text else None)
            try:
                for step in steps:
                    step(page, data)
                assert not errors, errors
            except Exception:
                print("Failed at", step.__name__, urlsplit(page.url).path, page.locator("body").inner_text()[-400:])
                raise
            finally:
                page.context.close()
        browser.close()


if __name__ == "__main__":
    main()
