"""Integration checks with an isolated demo and per-scenario rollback."""
import frappe
from frappe.utils import add_days, nowdate

from av_rental import api
from av_rental.site_checks import _fixture, _reject, _user


def run():
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Run only on the disposable safety.localhost site with assertions enabled")
    passed = []
    for case in (_reports, _contacts, _warehouse, _delivery, _imports, _automation, _ubl, _invalid_xml, _supplier_orders):
        try:
            case()
            passed.append(case.__name__)
        finally:
            frappe.set_user("Administrator")
            frappe.db.rollback()
    return dict(passed=passed)


def _reports():
    from av_rental.av_rental.report.projects_by_type import projects_by_type
    from av_rental.av_rental.report.revenue_by_rental_equipment import revenue_by_rental_equipment as revenue
    from av_rental.av_rental.report.subrental_analytics import subrental_analytics

    project, truck, line, uid = _fixture()
    assert frappe.db.exists("Dashboard Chart", "Rental Equipment Revenue")
    assert frappe.db.exists("Workspace Chart", {"parent": "AV Rental", "chart_name": "Rental Equipment Revenue"})
    kind = frappe.get_doc(dict(doctype="Rental Project Type", type_name=uid, pricing_profile="Linear Daily")).insert()
    project.reload()
    project.project_type = kind.name
    project.save()
    filters = dict(company=project.company, from_date=nowdate(), to_date=add_days(nowdate(), 1))
    row = projects_by_type.execute(dict(filters, project_type=kind.name))[1][0]
    assert row["projects"] == 1 and row["project_status"] == "Confirmed"
    order = frappe.get_doc({
        "doctype": "Sub Hire Order", "supplier": frappe.db.get_value("Sub Hire Order", {}, "supplier"),
        "rental_project": project.name, "gear_list": truck.name, "company": project.company,
        "item_code": line.item_code, "qty": 2, "supplier_rate": 10, "status": "Confirmed",
        "needed_from": add_days(nowdate(), 1), "needed_until": add_days(nowdate(), 2),
    }).insert()
    order.status = "Received"
    order.received_at = "2001-01-01"
    order.save()
    assert str(order.received_at).startswith(nowdate())
    report = subrental_analytics.execute(dict(filters, item_code=line.item_code))[1]
    assert any(r["supplier"] == order.supplier and r["on_time"] >= 1 for r in report)
    details = revenue.execute(dict(filters, item_code=line.item_code, view="Data"))[1]
    assert sum(r.get("revenue", 0) for r in details if r["reference"] == line.name) == 1000
    assert sum(r.get("sub_cost", 0) for r in details if r["reference"] == order.name) == 20
    manager = _user("Rental Manager", uid)
    viewer = _user("Availability Viewer", uid)
    sales = _user("Sales User", uid)
    frappe.set_user(manager)
    result = revenue.execute(dict(filters, chart_type="Line"))
    assert result[1][-1]["total"] == "Grand Total" and result[3]["type"] == "line"
    frappe.set_user(sales)
    assert line.name not in {r["reference"] for r in revenue.execute(dict(filters, view="Data"))[1]}
    frappe.set_user(viewer)
    _reject(lambda: revenue.execute(filters), frappe.PermissionError)


def _contacts():
    project, truck, line, uid = _fixture()
    assert frappe.get_meta("Contact").has_field("av_travel_notes")
    frappe.db.set_value("Customer", project.customer, {
        "av_endpoint_scheme": "0088", "av_endpoint_id": "001234", "av_planning_notes": uid,
    })
    clone = frappe.copy_doc(project)
    clone.project_title = "Notes " + uid
    clone.insert()
    assert clone.customer_planning_notes == uid
    clone.customer_planning_notes = "Internal only " + uid
    clone.save()
    assert clone.customer_planning_notes not in str(api.get_online_quote(clone.name))
    assert frappe.db.get_value("Customer", project.customer, "av_endpoint_id") == "001234"


def _warehouse():
    from av_rental import desk_tools
    project, truck, line, uid = _fixture()
    operator = _user("Warehouse Technician", uid)
    viewer = _user("Availability Viewer", uid)
    try:
        desk_tools.scan_presence(truck.name, "issue", 2)
        frappe.set_user(operator)
        participants = desk_tools.scan_presence(truck.name, "return", 1)
        assert {(r["operator"], r["staged"]) for r in participants} == {("Administrator", 2), (operator, 1)}
        assert not frappe.db.exists("Rental Event", {"rental_project": project.name})
        desk_tools.scan_presence(truck.name, "leave")
        zpl = desk_tools.zebra_labels("Gear List", truck.name)
        assert zpl.count("^XA") == 2 and truck.list_barcode in zpl
        frappe.set_user(viewer)
        _reject(lambda: desk_tools.scan_presence(truck.name, "issue"), frappe.PermissionError)
        _reject(lambda: desk_tools.zebra_labels("Gear List", truck.name), frappe.PermissionError)
    finally:
        frappe.set_user("Administrator")
        frappe.cache.delete_value("av-scan:" + truck.name)


def _delivery():
    from av_rental import desk_tools
    from av_rental.site_checks import _setup_accounts
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    if not frappe.db.exists("Party Type", "Customer"):
        frappe.get_doc({"doctype": "Party Type", "party_type": "Customer", "account_type": "Receivable"}).insert()
    invoice = api.create_sales_invoice_from_project(project.name)["sales_invoice"]
    args = (invoice, "Test Platform", uid)
    _reject(lambda: desk_tools.record_delivery(*args, "Queued", "No receipt"))
    _reject(lambda: desk_tools.invoice_export(invoice, "sage"))
    posted = frappe.get_doc("Sales Invoice", invoice).submit()
    ledger = dict(currency=project.currency, customers={posted.customer: "C001"},
                  accounts={r.income_account: "4000" for r in posted.items})
    from unittest.mock import patch
    with patch.dict(frappe.conf, {"av_invoice_exports": {
        project.company: {
            "quickbooks": {"currency": project.currency, "tax_codes": {"0": "NONE"}},
            "sage": dict(ledger, tax_codes={"0": "T0"}),
            "accountsiq": dict(ledger, tax_codes={"0": "ZERO"}),
        }
    }}):
        assert invoice in desk_tools.invoice_export(invoice, "quickbooks")
        _reject(lambda: desk_tools.invoice_export(invoice, "xero"))
        for target in ("sage", "accountsiq"):
            rows = desk_tools.invoice_export(invoice, target)
            assert invoice in rows and "C001,4000" in rows
        frappe.db.set_value("Sales Invoice", invoice, "av_exclude_accounting_export", 1)
        for target in ("quickbooks", "sage", "accountsiq"):
            _reject(lambda: desk_tools.invoice_export(invoice, target))
        frappe.db.set_value("Sales Invoice", invoice, "av_exclude_accounting_export", 0)
    first = desk_tools.record_delivery(*args, "Sent", "Ref 1")
    assert desk_tools.record_delivery(*args, "Sent", "Ref 1") == first
    desk_tools.record_delivery(*args, "Accepted", "Ref 2")
    _reject(lambda: desk_tools.record_delivery(*args, "Sent", "Ref 3"))
    assert [r.status for r in desk_tools.delivery_history(invoice)] == ["Accepted", "Sent"]
    frappe.set_user(_user("Warehouse Technician", uid))
    _reject(lambda: desk_tools.delivery_history(invoice), frappe.PermissionError)
    _reject(lambda: desk_tools.invoice_export(invoice, "accountsiq"), frappe.PermissionError)


def _imports():
    import base64
    import io
    from unittest.mock import patch
    from openpyxl import Workbook
    from av_rental import smart_tools

    project, truck, line, uid = _fixture()
    target = frappe.copy_doc(project)
    target.project_title = "Import " + uid
    target.project_status = "Draft"
    target.insert()
    gl = frappe.copy_doc(truck)
    gl.list_barcode = ""
    gl.rental_project = target.name
    gl.insert()
    book = Workbook()
    book.active.append(["SKU", "Qty"])
    book.active.append([line.item_code, 3])
    output = io.BytesIO()
    book.save(output)
    payload = base64.b64encode(output.getvalue()).decode()
    args = (gl.name, "kit.xlsx", payload)
    preview = smart_tools.equipment_import(*args)
    assert preview[0]["qty"] == 3 and not frappe.db.exists("Rental Line", {"gear_list": gl.name})
    _reject(lambda: smart_tools.equipment_import(*args, approved=[dict(preview[0], qty=1)]))
    csv = base64.b64encode(b"item_code,qty\nCONSOLE-GMA,3").decode()
    assert smart_tools.equipment_import(gl.name, "kit.csv", csv) == preview
    from frappe.utils.pdf import get_pdf
    pdf = get_pdf("<p>CONSOLE-GMA 3</p>")
    assert smart_tools.equipment_import(gl.name, "kit.pdf", base64.b64encode(pdf).decode()) == preview
    assert len(smart_tools.equipment_import(*args, approved=preview)) == 1
    _reject(lambda: smart_tools.equipment_import(*args, approved=preview))
    product = frappe.db.get_value("Gear Product Reference", {}, "name")
    with patch.dict(frappe.conf, {"av_ollama_model": ""}):
        _reject(lambda: smart_tools.suggest_specs(product, "Source"))
    with patch.dict(frappe.conf, {"av_ollama_model": "local"}), patch.object(
            smart_tools, "_model_response", return_value={"daily_rate": 999, "weight_kg": 7}) as model:
        assert smart_tools.suggest_specs(product, "Weight 7kg") == {"weight_kg": 7}
        model.assert_called_once_with("local", "Weight 7kg")
        frappe.set_user(_user("Warehouse Technician", uid))
        _reject(lambda: smart_tools.suggest_specs(product, "Source"), frappe.PermissionError)
        _reject(lambda: smart_tools.equipment_import(*args), frappe.PermissionError)


def _automation():
    from frappe.integrations.doctype.webhook.webhook import get_webhook_data
    project, truck, line, uid = _fixture()
    line.item_code = "SAFETY-BOND"
    line.save()
    api.issue_lines([{"rental_line": line.name, "qty": 1}], "Private reason", truck.name)
    event = frappe.get_doc("Rental Event", {"rental_line": line.name})
    fields = [frappe._dict(key=k, fieldname=k) for k in ("name", "event_type", "qty")]
    data = get_webhook_data(event, frappe._dict(webhook_data=fields))
    assert data == {"name": event.name, "event_type": "Issue", "qty": 1}


def _ubl(*, preview=True):
    from unittest.mock import patch
    from xml.etree import ElementTree as ET
    from av_rental import desk_tools
    from av_rental.site_checks import _setup_accounts

    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    if not frappe.db.exists("Party Type", "Customer"):
        frappe.get_doc({"doctype": "Party Type", "party_type": "Customer", "account_type": "Receivable"}).insert()
    if not frappe.db.exists("Address Template", "Germany"):
        frappe.get_doc(dict(doctype="Address Template", country="Germany", template="{{ address_line1 }}")).insert()
    address = frappe.get_doc(dict(doctype="Address", address_title=uid, address_type="Billing", city="Bonn",
                                  country="Germany", pincode="53111", address_line1="Testweg 1",
                                  links=[dict(link_doctype="Customer", link_name=project.customer)])).insert()
    frappe.db.set_value("Customer", project.customer, {"av_endpoint_scheme": "EM", "av_endpoint_id": "buyer@example.org"})
    name = api.create_sales_invoice_from_project(project.name)["sales_invoice"]
    doc = frappe.get_doc("Sales Invoice", name)
    doc.customer_address = address.name
    doc.disable_rounded_total = 1
    account = frappe.db.get_value("Account", {"company": project.company, "account_type": "Tax", "is_group": 0})
    doc.append("taxes", {"charge_type": "On Net Total", "account_head": account,
                         "description": "Fixture tax", "rate": 19})
    doc.save()
    seller = dict(name="Test GmbH", country="DE", city="Bonn", postcode="53111", street="Testweg 1",
                  scheme="EM", endpoint="billing@example.org", email="billing@example.org", contact="Test Sales",
                  phone="+49 228 000000", iban="DE89370400440532013000", vat_id="DE123456789",
                  units={r.uom: "C62" for r in doc.items})
    args = (name, "xrechnung", "REF-123", nowdate())
    with patch.dict(frappe.conf, {"av_invoice_exports": {project.company: {"xrechnung": seller}}}):
        if preview:
            country = frappe.db.get_value("Company", project.company, "country")
            frappe.db.set_value("Company", project.company, "country", "Germany")
            draft = desk_tools.validate_invoice(name, "REF-123", nowdate())
            assert draft["ubl23"]["status"] == draft["facturx"]["status"] == "passed", draft
            _reject(lambda: desk_tools.invoice_export(*args))
            frappe.db.set_value("Company", project.company, "country", country)
        doc.submit()
        _reject(lambda: desk_tools.invoice_export(*args))
        frappe.db.set_value("Company", project.company, "country", "Germany")
        xml = desk_tools.invoice_export(*args)
        root = ET.fromstring(xml)
        assert float(root.findtext(".//{*}PayableAmount")) == doc.grand_total
        assert root.findtext(".//{*}AccountingCustomerParty/{*}Party/{*}EndpointID") == "buyer@example.org"
        if preview:
            _validate_preview(doc, seller, project, uid)
        return xml


def _validate_preview(doc, seller, project, uid):
    from av_rental import desk_tools

    def check():
        return desk_tools.validate_invoice(doc.name, buyer_reference="REF-123", service_date=nowdate())

    before = frappe.db.get_value("Sales Invoice", doc.name, ["modified", "grand_total", "docstatus"])
    result = check()
    assert result["ubl23"]["status"] == result["facturx"]["status"] == "passed", result
    assert "PEPPOL-EN16931-CL008" in str(result["peppol"]), result
    seller.update(scheme="0088", endpoint="7300010000001")
    frappe.db.set_value("Customer", project.customer, {"av_endpoint_scheme": "0088", "av_endpoint_id": "7300010000018"})
    result = check()
    assert all(r["status"] == "passed" for r in result.values()), result
    assert seller["iban"] not in str(result)
    assert before == frappe.db.get_value("Sales Invoice", doc.name, ["modified", "grand_total", "docstatus"])
    assert not frappe.db.exists("Invoice Delivery Update", {"sales_invoice": doc.name})
    _reject(lambda: desk_tools.validate_invoice(doc.name, modified="stale"))
    frappe.db.set_value("Sales Invoice", doc.name, "av_exclude_accounting_export", 1)
    _reject(check)
    frappe.db.set_value("Sales Invoice", doc.name, "av_exclude_accounting_export", 0)
    try:
        accounts = _user("Accounts User", uid)
        warehouse = _user("Warehouse Technician", uid)
        frappe.set_user(warehouse)
        _reject(check, frappe.PermissionError)
        frappe.set_user(accounts)
        _reject(check, frappe.PermissionError)  # no project access
    finally:
        frappe.set_user("Administrator")


def _invalid_xml():
    """Reject schema and business rule violations with the installed engine."""
    from av_rental import invoice_exchange, invoice_preview

    invoice = dict(name="TEST", docstatus=0, currency="EUR", posting_date=nowdate(), due_date=nowdate(),
                   customer_name="Buyer", net_total=100, total_taxes_and_charges=19, grand_total=119,
                   taxes=[dict(charge_type="On Net Total", rate=19)],
                   items=[dict(item_code="AV01", qty=1, net_rate=100, net_amount=100, uom="Nos")])
    seller = dict(name="Seller", city="Bonn", postcode="53111", street="Testweg", country="DE",
                  iban="DE89370400440532013000", vat_id="DE123456789", units={"Nos": "C62"})
    buyer = dict(seller, name="Buyer")
    docs = {key: invoice_exchange.ubl(invoice, seller, buyer, key) for key in ("ubl23", "peppol")}
    docs["peppol"] = docs["peppol"].replace("119.00", "120.00")
    docs["ubl23"] = docs["ubl23"].replace("cbc:InvoiceTypeCode", "cbc:InvalidType")
    docs["facturx"] = invoice_exchange.facturx(invoice, seller, buyer).replace("119.00", "120.00")
    results = invoice_preview.validate_documents(docs)
    assert all(r["status"] == "failed" for r in results.values()), results
    assert "XSD" in str(results["ubl23"])
    assert "BR-CO-15" in str(results["facturx"]) and "BR-CO-15" in str(results["peppol"])
    assert "PEPPOL-EN16931-R003" in str(results["peppol"])


def validation_sample():
    """Export a synthetic rolled-back document to exercise the optional external CLI."""
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Only for the disposable site")
    try:
        return {"xml": _ubl(preview=False)}
    finally:
        frappe.db.rollback()


def _supplier_orders():
    from av_rental import subhire_actions as actions

    project, truck, line, uid = _fixture()
    supplier = frappe.db.get_value("Sub Hire Order", {}, "supplier")
    other = frappe.get_doc(dict(doctype="Supplier", supplier_name="Backup " + uid,
                                supplier_group="AV Partners", supplier_type="Company")).insert().name
    manager = _user("Rental Manager", uid)
    viewer = _user("Availability Viewer", uid)
    operator = _user("Warehouse Technician", uid)
    rfq = frappe.get_doc(dict(
        doctype="Sub Hire RFQ", rental_project=project.name, gear_list=truck.name,
        item_code=line.item_code, qty=3, needed_from=nowdate(), needed_until=add_days(nowdate(), 2),
        offers=[dict(supplier=supplier, offered_qty=3, allocated_qty=1, supplier_rate=12),
                dict(supplier=other, offered_qty=2, allocated_qty=1, supplier_rate=10)],
    )).insert()
    assert rfq.remaining_qty == 1
    version = str(rfq.modified)
    _reject(lambda: actions.create_orders(rfq.name, version))
    rfq.reload()
    rfq.offers[1].allocated_qty = 2
    rfq.save()
    assert rfq.estimated_cost == 48
    frappe.set_user(viewer)
    _reject(lambda: actions.create_orders(rfq.name, version), frappe.PermissionError)
    frappe.set_user(manager)
    _reject(lambda: actions.create_orders(rfq.name, "stale"))
    version = str(rfq.modified)
    names = actions.create_orders(rfq.name, version)
    assert len(names) == 2 and names == actions.create_orders(rfq.name, version)
    orders = [frappe.get_doc("Sub Hire Order", name) for name in names]
    assert all(s.status == "Requested" and not s.purchase_order for s in orders)
    assert sum(s.estimated_cost for s in orders) == 48
    rfq.reload()
    rfq.qty = 4
    _reject(rfq.save)
    order = orders[0]
    _reject(lambda: actions.receive_order(order.name, str(order.modified)))
    order.status = "Confirmed"
    order.save()
    frappe.set_user(operator)

    def movements(date):
        return [r for r in api.get_warehouse_day_board(date, project.warehouse)["supplier_movements"]
                if r["order"] in names]

    card, = movements(nowdate())
    assert card["direction"] == "in" and card["order"] == order.name
    assert "supplier_rate" not in card and "estimated_cost" not in card
    _reject(lambda: actions.receive_order(order.name, "stale"))
    received = actions.receive_order(order.name, card["modified"])
    assert received == actions.receive_order(order.name, card["modified"])
    assert not movements(nowdate())
    outbound, = movements(add_days(nowdate(), 2))
    assert outbound["direction"] == "out" and outbound["status"] == "Received"
    frappe.set_user(viewer)
    _reject(lambda: actions.receive_order(order.name, card["modified"]), frappe.PermissionError)
