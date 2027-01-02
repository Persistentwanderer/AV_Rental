"""Transactional integration checks. Run with bench execute after the two-truck demo on a disposable site."""
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import frappe
from frappe.utils import add_days, nowdate

from av_rental import api, festival, warehouse


def _reject(action, exception=frappe.ValidationError):
    frappe.db.savepoint("expect_failure")
    try:
        action()
    except exception:
        frappe.db.rollback(save_point="expect_failure")
        return
    raise AssertionError("Expected action to be rejected")


def run():
    """Never commit fixtures, including when a check fails."""
    if not __debug__:
        raise RuntimeError("Integration checks require Python assertions")
    try:
        return _run()
    finally:
        frappe.db.rollback()


def _fixture(qty=2):
    demo = frappe.get_doc("Rental Project", {"project_title": festival.PROJECT_TITLE})
    uid = uuid4().hex[:8].upper()
    project = frappe.get_doc({
        "doctype": "Rental Project", "customer": demo.customer, "company": demo.company,
        "project_title": "Safety " + uid, "warehouse": demo.warehouse, "project_status": "Confirmed",
        "planned_start": nowdate(), "planned_end": add_days(nowdate(), 2), "currency": demo.currency,
    }).insert()
    gl = frappe.get_doc({
        "doctype": "Gear List", "list_name": "Safety " + uid, "rental_project": project.name,
        "list_type": "Package", "planned_out": project.planned_start,
        "planned_in": project.planned_end, "warehouse": project.warehouse,
    }).insert()
    sku = "CONSOLE-GMA"
    line = frappe.get_doc({
        "doctype": "Rental Line", "gear_list": gl.name, "rental_project": project.name,
        "item_code": sku, "qty": qty, "unit_weight_kg": 5, "daily_rate": 250,
    }).insert()
    return project, gl, line, uid


def _planned_kit():
    from av_rental.catalog_set_contents import SET_CONTENTS

    # Use the demo stock items so the check needs no catalogue import.
    component = {"component_product": "SAFETY-BOND", "qty": 2, "is_locked": 1, "allow_removal": 0}
    with patch.dict(SET_CONTENTS, {"CONSOLE-GMA": (component,)}):
        project, gl, parent, _ = _fixture(qty=1)
        children = frappe.get_all("Rental Line", filters={"parent_rental_line": parent.name}, pluck="name")
        assert len(children) == 1
        child = frappe.get_doc("Rental Line", children[0])
        assert child.qty == 2, child.qty
        assert child.kit_component and child.get("is_locked"), (child.kit_component, child.get("is_locked"))
        parent.reload()
        parent.qty = 3
        parent.planned_in = add_days(nowdate(), 4)
        parent.save()
        child.reload()
        assert child.qty == 6 and str(child.planned_in)[:10] == str(parent.planned_in)[:10]
        child.qty = 1
        _reject(child.save)
        _reject(lambda: frappe.delete_doc("Rental Line", child.name))
        parent.reload()
        parent.qty = 2
        parent.save()
        assert frappe.db.get_value("Rental Line", child.name, "qty") == 4
        frappe.delete_doc("Rental Line", parent.name)
        assert not frappe.db.exists("Rental Line", child.name)


def _run():
    item_meta = frappe.get_meta("Item")
    for field in ("av_product_url", "av_image_source_url"):
        assert int(item_meta.get_field(field).length) >= 512
    source = frappe.db.get_value("Gear Product Reference", "LT-ARRI-S60C", "photo_source_url")
    assert source and frappe.db.get_value("Item", "LT-ARRI-S60C", "av_image_source_url") == source
    frappe.db.savepoint("kit_fixture")
    _planned_kit()
    frappe.db.rollback(save_point="kit_fixture")
    project, gl, line, uid = _fixture()
    sku = line.item_code
    initial_holds = api._availability_context(sku, project.warehouse)[2].get(sku, 0)
    assert api.project_six_hour_timeline(project.name)["rows"]
    parent = frappe.get_doc({
        "doctype": "Gear List", "list_name": "Parent " + uid, "rental_project": project.name,
        "list_type": "Show", "planned_out": project.planned_start,
        "planned_in": project.planned_end, "warehouse": project.warehouse, "is_group": 1,
    }).insert()
    gl.parent_gear_list = parent.name
    gl.save()
    statuses = warehouse.default_warehouse_statuses()
    statuses[0]["allowed_next_statuses"] = "Testing"
    statuses.append({"status_name": "Testing", "display_order": 7, "color": "blue"})
    api.save_warehouse_statuses(statuses)
    _reject(lambda: api.set_prep_status(gl.name, "Loaded"))
    _reject(lambda: api.move_gear_list_status(gl.name, "Loaded"))
    gl.prep_status = "Loaded"
    _reject(gl.save)
    api.set_prep_status(gl.name, "Testing")
    gl.reload()
    assert gl.prep_status == "Testing"
    api.move_gear_list_status(gl.name, "In Prep")
    assert frappe.db.get_value("Gear List", gl.name, "list_status") == "Planned"
    _reject(lambda: frappe.get_doc({
        "doctype": "Rental Event", "rental_line": line.name, "event_type": "Issue", "qty": 1,
    }).insert(), frappe.PermissionError)
    serial = "SAFE-" + uid
    unit = frappe.get_doc({
        "doctype": "Rental Unit", "unit_code": serial, "serial_no": serial, "item_code": sku,
        "warehouse": project.warehouse,
    }).insert()
    unit.append("components", {"role_code": "TEST", "component_role": "Test part",
                               "component_serial_no": serial + "-OLD", "condition": "Operational"})
    unit.save()
    template = frappe.get_doc({
        "doctype": "Bench QC Template", "template_name": "Safety " + uid,
        "stage": "Pre-Dispatch", "items": [{"code": "power", "label": "Power", "critical": 1}],
    }).insert()
    _reject(lambda: api.submit_bench_qc(template.name, unit.name, []))
    row = {"code": "power", "critical": 0, "passed": 0}
    with patch.object(api, "_quarantine_ticket", side_effect=frappe.ValidationError("Ticket write failed")):
        _reject(lambda: api.submit_bench_qc(template.name, unit.name, [row]))
    assert not frappe.db.exists("Bench QC Record", {"rental_unit": unit.name})
    assert frappe.db.get_value("Rental Unit", unit.name, "status") == "Ready"
    assert api.submit_bench_qc(template.name, unit.name, [row], open_ticket_on_fail=0)["auto_quarantined"]
    unit.reload()
    unit.notes = "Unrelated change"
    unit.save()
    assert unit.status == "Donor / Quarantined"
    assert api._availability_context(sku, project.warehouse)[2][sku] == initial_holds + 1
    unit.components[-1].component_serial_no = serial + "-NEW"
    unit.save()
    assert unit.status == "Donor / Quarantined"
    frappe.db.savepoint("other_unit")
    other = frappe.get_doc({
        "doctype": "Rental Unit", "unit_code": serial + "-B", "serial_no": serial + "-B",
        "item_code": sku, "warehouse": project.warehouse,
    }).insert()
    assert api.commit_scan_batch(gl.name, "issue", [{"rental_line": line.name, "serial_no": other.serial_no}])["events"]
    frappe.db.rollback(save_point="other_unit")
    failed = api.submit_bench_qc(template.name, unit.name, [row])
    ticket = frappe.get_doc("Gear Maintenance Ticket", frappe.db.get_value("Bench QC Record", failed["name"], "maintenance_ticket"))
    assert ticket.serial_no == serial and ticket.warehouse == project.warehouse
    assert api._availability_context(sku, project.warehouse)[2][sku] == initial_holds + 1
    ticket.status = "Resolved"
    ticket.save()
    scan = [{"rental_line": line.name, "serial_no": serial}]
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan))
    assert api.submit_bench_qc(template.name, unit.name, [dict(row, passed=1)])["passed"]
    api.update_unit_seal(unit.name, "Seal-1")
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan))
    scan[0]["seal_number"] = "Seal-1"
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan * 2))
    frappe.db.set_value("Rental Project", project.name, "block_dispatch_on_compliance_fail", 1)
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan))
    frappe.db.set_value("Rental Project", project.name, {
        "coi_coverage_limit": 1000000, "coi_policy_number": "Test", "coi_expiry_date": project.planned_end,
    })
    frappe.db.set_value("Gear List", gl.name, {"list_type": "Truck", "max_payload_kg": 9})
    _reject(lambda: api.issue_lines([dict(scan[0], qty=1)], "Test", gl.name, serial))
    _reject(lambda: api.issue_gear_list(gl.name, "Test"))
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan))
    assert not frappe.db.exists("Rental Event", {"rental_line": line.name})
    frappe.db.set_value("Gear List", gl.name, "max_payload_kg", 10)
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", [*scan, dict(scan[0], serial_no="INVALID-" + uid)]))
    assert not frappe.db.exists("Rental Event", {"rental_line": line.name})
    assert frappe.db.get_value("Rental Unit", unit.name, "seal_status") == "Sealed"
    _deposit(project, uid)
    key = str(uuid4())
    first = api.commit_scan_batch(gl.name, "issue", scan, request_id=key)
    assert api.commit_scan_batch(gl.name, "issue", scan, request_id=key)["events"] == first["events"]
    _reject(lambda: api.commit_scan_batch(gl.name, "issue", scan))
    line.reload()
    line.line_type = "Comment / Section"
    _reject(line.save)
    line.reload()
    line.is_consumable = 1
    _reject(line.save)
    parent.reload()
    parent.rental_project = frappe.db.get_value("Rental Project", {"project_title": festival.PROJECT_TITLE})
    _reject(parent.save)
    _reject(lambda: api.extend_gear_list(gl.name, add_days(project.planned_end, 1), "Too late"))
    _setup_accounts(project)
    alternate = frappe.db.get_value("Warehouse", {
        "company": project.company, "is_group": 0, "name": ["!=", project.warehouse],
    })
    assert alternate
    _reject(lambda: api.scan_return_on_board(serial, target_warehouse="Missing-" + uid,
                                              condition="Damaged", seal_number="Mismatch"),
            frappe.LinkValidationError)
    assert frappe.db.count("Rental Event", {"rental_line": line.name}) == 1
    assert frappe.db.get_value("Rental Unit", unit.name, "seal_status") == "Verified"
    result = api.scan_return_on_board(serial, target_warehouse=alternate, condition="Damaged", seal_number="Mismatch")
    assert frappe.db.get_value("Stock Entry", result["result"]["stock_entry"], "docstatus") == 0
    assert result["ok"] and result["maintenance_ticket"] and result["rental_line"] == line.name
    assert not api.scan_return_on_board(serial)["ok"]
    assert frappe.db.get_value("Rental Unit", unit.name, "seal_status") == "Broken"
    assert api._availability_context(sku, project.warehouse)[2][sku] == initial_holds + 1
    _roles_and_quotes(project, template, unit, uid, sku)
    _holds(project, gl)
    _billing(project)
    return {"ok": True}


def _deposit(project, uid):
    frappe.db.set_value("Rental Project", project.name, {"security_deposit_required": 100, "deposit_status": "Held"})

    def blocked():
        return api.check_project_compliance(project.name)["deposit"]["blocking"]

    def authorization(provider, expiry):
        return frappe.get_doc({
            "doctype": "Rental Deposit Hold", "rental_project": project.name, "amount": 100,
            "currency": project.currency, "provider": provider, "external_intent_id": "test-" + uid,
            "authorization_expires_at": expiry,
        }).insert()

    assert blocked()
    authorization("dry-run", project.planned_end)
    assert blocked()
    hold = authorization("stripe", nowdate())
    assert blocked()
    hold.authorization_expires_at = project.planned_end
    hold.save()
    assert not blocked()
    frappe.db.savepoint("duplicate_hold")
    authorization("stripe", project.planned_end)
    assert blocked()
    frappe.db.rollback(save_point="duplicate_hold")
    assert not blocked()
    frappe.db.savepoint("deposit_lifecycle")
    hold.status = "Captured"
    hold.save()
    assert blocked()
    frappe.db.set_value("Rental Project", project.name, "security_deposit_received", 100)
    assert not blocked()
    frappe.db.set_value("Rental Project", project.name, "security_deposit_required", 200)
    assert blocked()  # A captured reference cannot add another 100 to the received balance.
    frappe.db.set_value("Rental Project", project.name, {"security_deposit_required": 100, "deposit_status": "Refunded"})
    assert blocked()
    frappe.db.rollback(save_point="deposit_lifecycle")


def _user(role, uid):
    address = f"{role.split()[0].lower()}-{uid.lower()}@example.com"
    return frappe.get_doc({
        "doctype": "User", "email": address, "first_name": "Safety", "send_welcome_email": 0,
        "roles": [{"role": role}],
    }).insert().name


def _roles_and_quotes(project, template, unit, uid, sku):
    from frappe.desk.query_report import get_report_doc

    manager = _user("Rental Manager", uid)
    viewer = _user("Availability Viewer", uid)
    project.reload()
    sales = _user("Sales User", uid)
    project.account_manager = sales
    project.primary_client_email = viewer
    project.contract_terms = "Original terms"
    project.save()
    pickup_token = api.prepare_online_pickup(project.name)["pickup_token"]
    old_token = api.prepare_online_quote(project.name)["quote_token"]
    token = api.prepare_online_quote(project.name)["quote_token"]
    assert token != old_token
    actions = [
        api.get_workshop_settings,
        lambda: api.apply_workshop_preset("camera_house"),
        lambda: api.set_workshop_sku_stock("CAM-ARRI-ALEXA35", 2),
        lambda: api.department_catalog("library", query="ALEXA"),
        api.plan_sub_hire_route,
        lambda: api.analyze_rma_email_api("Repair", "Status"),
        lambda: api.rfid_gate_scan(["TAG"]),
        lambda: api.submit_bench_qc(template.name, unit.name, [{"code": "power", "passed": 1}]),
        api.get_operational_alerts,
    ]
    try:
        frappe.set_user(sales)
        assert api.project_six_hour_timeline(project.name)["rows"]
        other = frappe.db.get_value("Rental Project", {"project_title": festival.PROJECT_TITLE})
        _reject(lambda: api.project_six_hour_timeline(other), frappe.PermissionError)
        assert not frappe.has_permission("Rental Project", "read", other)
        for doctype in ("Gear List", "Rental Line", "Rental Event"):
            hidden = frappe.db.get_value(doctype, {"rental_project": other}, "name")
            visible = frappe.db.get_value(doctype, {"rental_project": project.name}, "name")
            assert hidden and visible
            assert not frappe.has_permission(doctype, "read", hidden)
            assert frappe.has_permission(doctype, "read", visible)
            names = frappe.get_list(doctype, pluck="name", limit_page_length=0)
            assert visible in names and hidden not in names
        frappe.set_user(manager)
        for action in actions:
            action()
        assert api.get_warehouse_day_board()
        frappe.set_user(viewer)
        for action in actions:
            _reject(action, frappe.PermissionError)
        assert get_report_doc("Equipment Availability").ref_doctype == "Gear Item Type"
        assert frappe.has_permission("Gear Item Type", "report")
        assert not frappe.has_permission("Rental Project", "write", project.name)
        rows = api.equipment_availability(project.planned_start, project.planned_end, sku)["rows"]
        assert rows[0]["conflicting_projects"] == "Unavailable"
        _reject(lambda: api.project_six_hour_timeline(project.name), frappe.PermissionError)
        _reject(lambda: api.get_online_pickup(project.name, "wrong"), frappe.PermissionError)
        pickup = api.get_online_pickup(project.name, pickup_token)
        assert "items" in pickup and not {"handover_rows", "fleet_suggestion", "customer"}.intersection(pickup)
        _reject(lambda: api.get_online_quote(project.name, old_token), frappe.PermissionError)
        frappe.set_user("Administrator")
        expiry = frappe.db.get_value("Rental Project", project.name, "quote_expires_at")
        frappe.db.set_value("Rental Project", project.name, "quote_expires_at", nowdate())
        frappe.set_user(viewer)
        _reject(lambda: api.get_online_quote(project.name, token))
        frappe.set_user("Administrator")
        frappe.db.set_value("Rental Project", project.name, "quote_expires_at", expiry)
        frappe.set_user(viewer)
        quote = api.get_online_quote(project.name, token)

        template_html = Path(frappe.get_app_path("av_rental", "www", "online_quote.html")).read_text()
        body = template_html.split("{% block page_content %}")[1].split("{% endblock %}")[0]
        rendered = frappe.render_template(body, {"quote": quote, "quote_token": token, "error": None})
        assert quote["revision"] in rendered and token in rendered and "av-sig-submit" in rendered

        def sign():
            return api.sign_online_quote(project.name, "Fixture", viewer, [[[1, 2], [4, 5]]], 1, token, quote["revision"])
        frappe.set_user("Administrator")
        frappe.db.set_value("Rental Project", project.name, "contract_terms", "Revised terms")
        frappe.set_user(viewer)
        _reject(sign)
        quote = api.get_online_quote(project.name, token)
        assert sign()["contract_status"] == "Signed"
        _reject(sign, frappe.PermissionError)
    finally:
        frappe.set_user("Administrator")
    project.reload()
    project.contract_terms = "Later edit"
    project.save()
    html = api.render_project_contract(project.name)["html"]
    assert "Revised terms" in html and "Later edit" not in html


def _setup_accounts(project):
    if not frappe.db.exists("Stock Entry Type", "Material Transfer"):
        frappe.get_doc({"doctype": "Stock Entry Type", "name": "Material Transfer",
                        "purpose": "Material Transfer", "is_standard": 1}).insert()
    year = nowdate()[:4]
    if not frappe.db.exists("Fiscal Year", {"year_start_date": ["<=", nowdate()], "year_end_date": [">=", nowdate()]}):
        frappe.get_doc({"doctype": "Fiscal Year", "year": year,
                        "year_start_date": year + "-01-01", "year_end_date": year + "-12-31"}).insert()
    if not frappe.db.get_single_value("Selling Settings", "selling_price_list"):
        price_list = frappe.get_doc({"doctype": "Price List", "price_list_name": "Safety Test " + project.name,
                                     "currency": project.currency, "selling": 1, "enabled": 1}).insert()
        frappe.db.set_single_value("Selling Settings", "selling_price_list", price_list.name)


def _billing(project):
    total = api.project_financial_summary(project.name)["grand_total"]
    frappe.db.savepoint("milestone")
    project.reload()
    row = project.append("invoice_moments", {"milestone_label": "First", "percentage": 20})
    project.save()
    issued = api.create_partial_sales_invoice(project.name, moment_row_name=row.name)
    retry = api.create_partial_sales_invoice(project.name, moment_row_name=row.name)
    assert retry["existing"] and retry["sales_invoice"] == issued["sales_invoice"]
    frappe.db.rollback(save_point="milestone")
    for _ in range(2):
        api.create_partial_sales_invoice(project.name, amount=200)
    rows = api.pending_invoice_queue()["rows"]
    queued = next(r for r in rows if r["rental_project"] == project.name)
    assert queued["draft_total"] == 400 and queued["invoiced_total"] == 0
    assert queued["uninvoiced_balance"] == total - 400
    _reject(lambda: api.create_sales_invoice_from_project(project.name))
    final = api.create_partial_sales_invoice(project.name, is_final=1)
    assert final["plan"]["net_billable"] == total - 400
    _reject(lambda: api.create_partial_sales_invoice(project.name, amount=1, deduct_previous=0))


def _holds(project, gl):
    start, end = add_days(nowdate(), 60), add_days(nowdate(), 62)
    sku = "SAFETY-BOND"
    def create():
        return api.create_rental_hold(
            "Test " + project.name, project.customer, start, end, [{"item_code": sku, "qty": 1}],
            fulfilment_method="Delivery", delivery_address="Stage door, Cork",
            warehouse=project.warehouse, company=project.company,
        )["rental_hold"]

    expired = create()
    frappe.db.set_value("Rental Hold", expired, "expires_at", nowdate())
    _reject(lambda: api.extend_hold(expired, end))
    _reject(lambda: api.convert_hold_to_project(expired))
    first = create()
    _reject(lambda: api.convert_hold_to_project(first))
    frappe.get_doc({
        "doctype": "Sub Hire Order", "supplier": frappe.db.get_value("Sub Hire Order", {}, "supplier"),
        "company": project.company, "rental_project": project.name, "gear_list": gl.name,
        "item_code": sku, "qty": 1, "needed_from": start, "needed_until": end,
        "supplier_rate": 1, "status": "Confirmed",
    }).insert()
    result = api.convert_hold_to_project(first)
    converted = frappe.get_doc("Rental Project", result["rental_project"])
    assert (converted.fulfilment_method, converted.delivery_address) == ("Delivery", "Stage door, Cork")
    assert api.convert_hold_to_project(first)["rental_project"] == result["rental_project"]
    second = create()
    _reject(lambda: api.convert_hold_to_project(second))


def _race(action, args, *, same_order=False):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    site = frappe.local.site
    barrier = Barrier(2)

    def worker(arg):
        frappe.init(site=site)
        try:
            frappe.connect()
            # Both workers have a database snapshot before either takes the lock.
            frappe.db.get_value("Company", {}, "name")
            barrier.wait(timeout=20)
            try:
                result = action(arg)
                frappe.db.commit()
                return result if same_order else True
            except frappe.ValidationError:
                frappe.db.rollback()
                return False
        finally:
            frappe.destroy()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(worker, args))
    frappe.db.rollback()  # Refresh the caller's snapshot.
    if same_order:
        assert all(results), results
        assert sorted(r["existing"] for r in results) == [False, True], results
        assert results[0]["purchase_order"] == results[1]["purchase_order"]
        assert frappe.db.get_value("Sub Hire Order", args[0], "purchase_order") == results[0]["purchase_order"]
    else:
        assert sorted(results) == [False, True], results


def run_concurrently():
    """Commits fixtures, so only run as the last check in the disposable CI stack."""
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Requires assertions and the disposable safety.localhost site")
    project, gl, line, uid = _fixture(qty=1)
    serial = "RACE-" + uid
    frappe.get_doc({
        "doctype": "Rental Unit", "unit_code": serial, "serial_no": serial, "item_code": line.item_code,
        "warehouse": project.warehouse,
    }).insert()
    start, end = add_days(nowdate(), 120), add_days(nowdate(), 122)
    sku = "SAFETY-BOND"
    _setup_accounts(project)
    subhire = frappe.get_doc({
        "doctype": "Sub Hire Order", "supplier": frappe.db.get_value("Sub Hire Order", {}, "supplier"),
        "company": project.company, "rental_project": project.name, "gear_list": gl.name,
        "item_code": sku, "qty": 1, "needed_from": start, "needed_until": end,
        "supplier_rate": 1, "status": "Confirmed",
    }).insert()
    holds = [
        api.create_rental_hold(
            f"Race {uid}-{i}", project.customer, start, end, [{"item_code": sku, "qty": 1}],
            hold_priority="2nd Hold", warehouse=project.warehouse, company=project.company,
        )["rental_hold"] for i in range(2)
    ]
    frappe.db.commit()
    count = frappe.db.count("Purchase Order")
    _race(api.create_purchase_order_from_sub_hire, [subhire.name, subhire.name], same_order=True)
    assert frappe.db.count("Purchase Order") == count + 1
    scans = [{"rental_line": line.name, "serial_no": serial}]
    for mode, event in (("issue", "Issue"), ("return", "Partial Return")):
        _race(lambda key: api.commit_scan_batch(gl.name, mode, scans, request_id=key),
              [str(uuid4()), str(uuid4())])
        assert frappe.db.count("Rental Event", {"rental_line": line.name, "event_type": event}) == 1
    _race(api.convert_hold_to_project, holds)
    assert frappe.db.count("Rental Hold", {"name": ["in", holds], "status": "Converted"}) == 1
    return {"ok": True}


def _browser_invoice():
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    if not frappe.db.exists("Party Type", "Customer"):
        frappe.get_doc(dict(doctype="Party Type", party_type="Customer", account_type="Receivable")).insert()
    if not frappe.db.exists("Address Template", "Ireland"):
        frappe.get_doc(dict(doctype="Address Template", country="Ireland", template="{{ address_line1 }}")).insert()
    frappe.db.set_value("Company", project.company, {"phone_no": "+353 1 555 0100", "email": "seller@example.org"})
    office = frappe.get_doc(dict(doctype="Address", address_title="Office " + uid, address_type="Office",
                                 city="Dublin", country="Ireland", address_line1="Test Office",
                                 links=[dict(link_doctype="Company", link_name=project.company)])).insert()
    address = frappe.get_doc(dict(doctype="Address", address_title=uid, address_type="Billing", city="Dublin",
                                  country="Ireland", pincode="D02 TEST", address_line1="Test Street",
                                  links=[dict(link_doctype="Customer", link_name=project.customer)])).insert()
    frappe.db.set_value("Customer", project.customer, {"av_endpoint_scheme": "0088", "av_endpoint_id": "7300010000018"})
    name = api.create_sales_invoice_from_project(project.name)["sales_invoice"]
    doc = frappe.get_doc("Sales Invoice", name)
    doc.company_address = office.name
    doc.customer_address = address.name
    doc.disable_rounded_total = 1
    account = frappe.db.get_value("Account", {"company": project.company, "account_type": "Tax", "is_group": 0})
    doc.append("taxes", {"charge_type": "On Net Total", "account_head": account,
                         "description": "Fixture tax", "rate": 23})
    doc.save()
    doc.submit()
    return name


def browser_fixtures():
    """Seed throwaway browser logins and two trucks. Pipe output directly to verify-browser.py."""
    from secrets import token_urlsafe
    from frappe.utils.password import update_password

    if frappe.local.site != "safety.localhost":
        raise RuntimeError("Browser fixtures require the disposable safety.localhost site")
    # A separate unissued booking guarantees a shortage even on a freshly seeded demo.
    _fixture(qty=10000)
    project, first, line, uid = _fixture()
    draft = frappe.copy_doc(project)
    draft.project_title = "Import " + uid
    draft.project_status = "Draft"
    draft.insert()
    empty = frappe.copy_doc(first)
    empty.rental_project = draft.name
    empty.list_barcode = ""
    empty.insert()
    # The demo supplies the setup records, but bench new-site leaves Desk in wizard mode.
    frappe.db.set_value("Installed Application", {"app_name": ["in", ["frappe", "erpnext"]]},
                        "is_setup_complete", 1)
    operator = _user("Warehouse Technician", uid)
    customer = frappe.get_doc({
        "doctype": "User", "email": f"client-{uid.lower()}@example.com", "first_name": "Client",
        "send_welcome_email": 0, "user_type": "Website User",
    }).insert().name
    password = token_urlsafe(24)
    manager = _user("Rental Manager", uid)
    frappe.get_doc("User", manager).add_roles("Stock User")
    alternate = frappe.db.get_value("Warehouse", {
        "company": project.company, "is_group": 0, "name": ["!=", project.warehouse], "disabled": 0,
    })
    if not frappe.db.exists("Stock Entry Type", "Material Transfer"):
        frappe.get_doc({"doctype": "Stock Entry Type", "name": "Material Transfer",
                        "purpose": "Material Transfer", "is_standard": 1}).insert()
    frappe.db.set_single_value("AV Rental Settings", "allow_guest_catalogue", 1)
    product = frappe.db.get_value("Gear Product Reference", {}, "name")
    frappe.db.set_value("Gear Product Reference", product, {
        "linked_item": line.item_code, "online_rate": 45, "published_online": 1, "featured_online": 1,
    })
    accounts = _user("Accounts User", uid)
    frappe.get_doc("User", accounts).add_roles("Rental Manager")
    for user in (customer, operator, manager, accounts):
        update_password(user, password)
    project.reload()
    project.primary_client_email = customer
    project.contract_terms = "Review terms " + uid
    project.save()
    first.reload()
    first.list_type = "Truck"
    first.list_name = "Truck A " + uid
    first.save()
    frappe.get_doc({
        "doctype": "Rental Pickup Pass", "rental_project": project.name, "gear_list": first.name,
        "dock_bay": "Public dock " + uid, "pickup_window_start": nowdate(),
        "pickup_window_end": add_days(nowdate(), 2), "show_on_portal": 1,
    }).insert()
    second = frappe.copy_doc(first)
    second.list_name = "Truck B " + uid
    second.list_barcode = ""
    second.insert()
    sku = "SAFETY-BOND"
    lines = []
    for truck in (first, second):
        bulk = frappe.get_doc({
            "doctype": "Rental Line", "gear_list": truck.name, "rental_project": project.name,
            "item_code": sku, "qty": 1, "daily_rate": 5,
        }).insert()
        api.issue_lines([{"rental_line": bulk.name, "qty": 1}], "Browser fixture", truck.name)
        lines.append(bulk.name)
    inbound = frappe.get_doc(dict(
        doctype="Sub Hire Order", supplier=frappe.db.get_value("Sub Hire Order", {}, "supplier"),
        company=project.company, rental_project=project.name, gear_list=first.name,
        item_code=sku, qty=1, status="Confirmed", needed_from=nowdate(), needed_until=add_days(nowdate(), 2),
        supplier_rate=10,
    )).insert()
    booking = frappe.copy_doc(first)
    booking.list_name = "Bulk " + uid
    booking.list_barcode = ""
    booking.insert()
    frappe.get_doc(dict(doctype="Rental Line", rental_project=project.name, gear_list=booking.name,
                        item_code="DIM-12", qty=2, external_remarks="Public remark " + uid)).insert()
    frappe.get_doc(dict(doctype="Rental Crew Assignment", rental_project=project.name,
                        staff_user=operator, role="Driver " + uid, external_crew_ref=uid, day_rate=100,
                        start_at=project.planned_start, end_at=project.planned_end)).insert()
    units = []
    for state in ("Ready", "Retired"):
        serial = f"WEB-{uid}-{state.upper()}"
        unit = frappe.get_doc({
            "doctype": "Rental Unit", "serial_no": serial, "unit_code": serial, "item_code": line.item_code,
            "warehouse": project.warehouse, "status": state, "rfid_tag": "TAG-" + serial,
        }).insert()
        assert unit.status == state
        if state == "Ready":
            api.record_unit_inspection(unit.name, "PAT Electrical", 1, 30, "Internal test notes")
        units.append(unit.unit_barcode)
    return {
        "accounts": accounts, "invoice": _browser_invoice(), "inbound": inbound.name,
        "operator": operator, "manager": manager, "customer": customer, "password": password, "sku": sku, "lines": lines,
        "source": alternate, "target": project.warehouse, "empty": empty.name,
        "project": project.name, "truck": first.name, "second": second.name, "units": units, "line": line.name,
        "url": api.prepare_online_quote(project.name)["portal_url"], "uid": uid, "booking": booking.name,
    }
