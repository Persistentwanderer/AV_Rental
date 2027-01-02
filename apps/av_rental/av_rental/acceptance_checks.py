"""Additional transaction-scoped acceptance cases for the disposable ERPNext site."""
from datetime import datetime, timedelta
from uuid import uuid4
from zoneinfo import ZoneInfo

import frappe
from frappe.utils import add_days, nowdate

from av_rental import api, festival, reconciliation
from av_rental.site_checks import _fixture, _reject, _setup_accounts, _user


def run():
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Requires assertions and the disposable safety.localhost site")
    results = []
    for case in (_stock_serials, _daylight_saving, _exports, _billing, _legacy_records, _prep_and_pat):
        try:
            case()
            results.append(case.__name__)
        finally:
            frappe.set_user("Administrator")
            frappe.db.rollback()
    return {"passed": results}


def _alternate(project):
    return frappe.db.get_value("Warehouse", {
        "company": project.company, "is_group": 0, "name": ["!=", project.warehouse],
    })


def _item(uid, serialized=False):
    code = "ACCEPT-" + uid
    return frappe.get_doc({
        "doctype": "Item", "item_code": code, "item_name": code, "stock_uom": "Nos",
        "item_group": frappe.db.get_value("Item", "CONSOLE-GMA", "item_group"),
        "is_stock_item": 1, "has_serial_no": int(serialized),
    }).insert().name


def _stock_serials():
    frappe.db.set_single_value("Stock Settings", "enable_serial_and_batch_no_for_item", 1)
    project, truck, line, uid = _fixture()
    line.item_code = _item(uid, serialized=True)
    line.save()
    _setup_accounts(project)
    for purpose in ("Material Receipt", "Material Issue"):
        if not frappe.db.exists("Stock Entry Type", purpose):
            frappe.get_doc({"doctype": "Stock Entry Type", "name": purpose,
                            "purpose": purpose, "is_standard": 1}).insert()
    serials = ["ERP-" + uuid4().hex[:8].upper() for _ in range(3)]
    def post(purpose, items):
        entry = frappe.get_doc({"doctype": "Stock Entry", "company": project.company,
                                "stock_entry_type": purpose, "items": items})
        entry.insert()
        entry.submit()
    depots = [project.warehouse, _alternate(project), project.warehouse]
    post("Material Receipt", [
        {"item_code": line.item_code, "qty": 1, "t_warehouse": depot, "basic_rate": 10,
         "use_serial_batch_fields": 1, "serial_no": serial}
        for serial, depot in zip(serials, depots)
    ])
    post("Material Issue", [{"item_code": line.item_code, "qty": 1, "s_warehouse": project.warehouse,
                             "use_serial_batch_fields": 1, "serial_no": serials[2]}])
    for serial, depot in zip(serials[:2], depots):
        assert frappe.db.get_value("Serial No", serial, ["status", "warehouse"]) == ("Active", depot)
    assert frappe.db.get_value("Serial No", serials[2], "status") != "Active"
    operator = _user("Warehouse Technician", uid)
    frappe.set_user(operator)
    scans = []
    for serial in serials:
        resolved = api.resolve_scan(serial, truck.name)
        assert resolved["ok"] and resolved["serial_no"] == serial and not resolved.get("unit")
        scans.append({"rental_line": line.name, "serial_no": serial})
    for invalid in scans[1:]:
        _reject(lambda: api.commit_scan_batch(truck.name, "issue", [scans[0], invalid]))
        assert not frappe.db.exists("Rental Event", {"rental_line": line.name})
        assert frappe.db.get_value("Gear List", truck.name, "list_status") == "Planned"
    event = api.commit_scan_batch(truck.name, "issue", scans[:1])["events"][0]
    assert frappe.db.get_value("Rental Event", event, "actor") == operator
    assert api.scan_return_on_board(serials[0])["ok"]


def _daylight_saving():
    demo = frappe.get_doc("Rental Project", {"project_title": festival.PROJECT_TITLE})
    uid = uuid4().hex[:8].upper()
    sku = _item(uid)
    zone = ZoneInfo("Europe/London")
    frappe.db.set_single_value("System Settings", "time_zone", zone.key)
    # Frappe Datetime stores local wall time. Compare both clock changes in the 00–06 cell.
    for date in (datetime(2030, 3, 31), datetime(2030, 10, 27)):
        middle, end = date + timedelta(hours=6), date + timedelta(hours=12)
        assert date.replace(tzinfo=zone).utcoffset() != middle.replace(tzinfo=zone).utcoffset()
        for i, warehouse in enumerate((demo.warehouse, _alternate(demo))):
            project = frappe.get_doc({
                "doctype": "Rental Project", "customer": demo.customer, "company": demo.company,
                "project_title": f"Clock {uid} {date.month} {i}", "warehouse": warehouse,
                "project_status": "Confirmed", "planned_start": date, "planned_end": end,
            }).insert()
            gl = frappe.get_doc({
                "doctype": "Gear List", "list_name": project.project_title, "rental_project": project.name,
                "list_type": "Package", "planned_out": date, "planned_in": end, "warehouse": warehouse,
            }).insert()
            frappe.get_doc({
                "doctype": "Rental Line", "gear_list": gl.name, "rental_project": project.name,
                "item_code": sku, "qty": 1, "daily_rate": 10,
            }).insert()
            if i == 0:
                frappe.get_doc({
                    "doctype": "Sub Hire Order", "supplier": frappe.db.get_value("Sub Hire Order", {}, "supplier"),
                    "company": project.company, "rental_project": project.name, "gear_list": gl.name,
                    "item_code": sku, "qty": 1, "needed_from": date, "needed_until": middle,
                    "supplier_rate": 1, "status": "Confirmed",
                }).insert()
            cells = api.project_six_hour_timeline(project.name)["rows"][0]["cells"]
            assert len(cells) == 2
            for index, (start, stop) in enumerate(((date, middle), (middle, end))):
                row = api.equipment_availability(str(start), str(stop), sku, warehouse)["rows"][0]
                cell = cells[index]
                assert row["shortage_qty"] == cell["shortage_qty"] == int(i or index), (row, cell)
                assert row["available_qty"] == cell["available_qty"]


def _exports():
    from frappe.desk.reportview import _export_query
    from av_rental.permissions import PROJECT_RECORDS
    from av_rental import hooks

    project, truck, line, uid = _fixture()
    other, _, _, _ = _fixture()
    sales = _user("Sales User", uid)
    viewer = _user("Availability Viewer", uid)
    manager = _user("Rental Manager", uid)
    frappe.get_doc("User", viewer).add_roles("Sales User")
    frappe.db.set_value("Rental Project", project.name, {"account_manager": sales, "warehouse_lead": viewer})
    frappe.db.set_value("Rental Project", other.name, "owner", manager)
    items = [{"item_code": line.item_code, "qty": 1}]
    start, end = add_days(nowdate(), 8), add_days(nowdate(), 10)
    hold = api.create_rental_hold("Private " + uid, project.customer, start, end, items,
                                  warehouse=project.warehouse, company=project.company)["rental_hold"]
    linked = []
    for job in (project, other):
        linked.append(frappe.get_doc({
            "doctype": "Rental Deposit Hold", "rental_project": job.name,
            "currency": job.currency, "amount": 100,
        }).insert().name)
    assert PROJECT_RECORDS.issubset(hooks.has_permission.keys())
    assert PROJECT_RECORDS.issubset(hooks.permission_query_conditions.keys())

    def export():
        _, _, data = _export_query(frappe._dict(
            doctype="Rental Project", fields=["name", "project_title"], file_format_type="CSV",
            filters={}, as_list=True, visible_names=[project.name, other.name],
        ), frappe._dict(), populate_response=False)
        return data.decode("utf-8-sig")

    frappe.set_user(sales)
    data = export()
    assert project.project_title in data and other.project_title not in data
    assert not frappe.has_permission("Rental Hold", "read", hold)
    conflict = api.check_hold_conflicts(start, end, items, project.warehouse)["items"][0]
    assert conflict["held_qty"] >= 1 and not conflict["challengeable_holds"]
    _reject(lambda: api.check_hold_conflicts(start, end, items, project.warehouse, hold), frappe.PermissionError)
    assert frappe.has_permission("Rental Deposit Hold", "read", linked[0])
    assert not frappe.has_permission("Rental Deposit Hold", "read", linked[1])
    for doctype in sorted(PROJECT_RECORDS):
        if frappe.has_permission(doctype, "read"):
            assert not frappe.get_list(doctype, filters={"rental_project": other.name}, pluck="name")
    frappe.set_user(viewer)
    assert not frappe.get_list("Rental Project", pluck="name")
    assert not frappe.get_list("Rental Hold", pluck="name")
    rows = api.equipment_availability(start, end, line.item_code, project.warehouse)["rows"]
    assert rows[0]["active_holds"] == "Unavailable"
    assert not frappe.has_permission("Rental Deposit Hold", "read", linked[0])
    assert project.project_title not in export()
    frappe.set_user(manager)
    data = export()
    assert project.project_title in data and other.project_title in data
    conflict = api.check_hold_conflicts(start, end, items, project.warehouse)["items"][0]
    assert hold in {ch["hold_name"] for ch in conflict["challengeable_holds"]}
    assert frappe.has_permission("Rental Deposit Hold", "read", linked[1])


def _billing():
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    if not frappe.db.exists("Party Type", "Customer"):
        frappe.get_doc({"doctype": "Party Type", "party_type": "Customer", "account_type": "Receivable"}).insert()
    group = frappe.get_doc({
        "doctype": "Rental Factor Group", "factor_group_name": "Curve " + uid,
        "day_factors": [{"day_number": 1, "multiplier": 1}, {"day_number": 2, "multiplier": 1.8},
                        {"day_number": 3, "multiplier": 2.4}], "extra_day_increment": 0.25,
    }).insert()
    project.reload()
    project.factor_group = group.name
    project.damage_waiver_pct = 10
    moment = project.append("invoice_moments", {"milestone_label": "First", "percentage": 25})
    project.save()
    line.item_code = _item(uid)
    line.charge_days = 0
    line.discount_pct = 10
    line.replacement_value = 120
    line.save()
    api.issue_lines([{"rental_line": line.name, "qty": 2}], "Dispatch", truck.name)
    specs = [{"rental_line": line.name, "qty": 1}]
    api.extend_lines(specs, add_days(project.planned_end, 1), "Extra day", truck.name)
    api.record_missing(specs, "One missing", truck.name)
    summary = api.project_financial_summary(project.name)
    assert summary["baseline_total"] == 810 and summary["extension_total"] == 135, summary
    assert summary["missing_total"] == 120 and summary["waiver_total"] > 0
    frappe.db.savepoint("full_invoice")
    full = api.create_sales_invoice_from_project(project.name)
    doc = frappe.get_doc("Sales Invoice", full["sales_invoice"])
    assert len(doc.items) == 4 and doc.net_total == summary["grand_total"]
    frappe.db.rollback(save_point="full_invoice")
    invoice = api.create_partial_sales_invoice(project.name, moment_row_name=moment.name)
    doc = frappe.get_doc("Sales Invoice", invoice["sales_invoice"])
    account = frappe.db.get_value("Account", {"company": project.company, "account_type": "Tax", "is_group": 0})
    assert account
    doc.append("taxes", {"charge_type": "On Net Total", "account_head": account,
                         "description": "Fixture tax", "rate": 10})
    doc.save()
    doc.submit()
    assert doc.grand_total > doc.net_total
    def queue():
        return next(r for r in api.pending_invoice_queue()["rows"] if r["rental_project"] == project.name)
    assert queue()["invoiced_total"] == doc.net_total and queue()["draft_total"] == 0
    doc.cancel()
    assert queue()["uninvoiced_balance"] == summary["grand_total"]
    recreated = api.create_partial_sales_invoice(project.name, moment_row_name=moment.name)
    assert recreated["sales_invoice"] != doc.name
    assert queue()["draft_total"] == doc.net_total


def _legacy_records():
    project, truck, line, uid = _fixture()
    _setup_accounts(project)
    invoice = api.create_partial_sales_invoice(project.name, amount=50)["sales_invoice"]
    assert invoice not in {r["invoice"] for r in reconciliation.review()["unlinked_invoice_candidates"]}
    # Reproduce pre-migration states in this rollback-only fixture.
    frappe.db.set_value("Sales Invoice", invoice, "av_rental_project", None)
    frappe.db.set_value("Rental Project", project.name, {"sales_invoice": None, "contract_status": "Signed"})
    _reject(lambda: api.render_project_contract(project.name))
    ticket = frappe.get_doc({
        "doctype": "Gear Maintenance Ticket", "item_code": line.item_code, "qty": 1,
        "warehouse": project.warehouse, "status": "Open", "quarantined": 1, "issue_description": "Import",
    }).insert()
    serial = "OLD-" + uid
    frappe.get_doc({"doctype": "Rental Unit", "unit_code": serial, "serial_no": serial,
                    "item_code": line.item_code, "warehouse": project.warehouse}).insert()
    event = api.issue_lines([{"rental_line": line.name, "qty": 1}], "Fixture", truck.name, serial)["events"][0]
    frappe.db.set_value("Rental Event", event, "serial_numbers", None)
    # A legacy unchecked quarantine flag alone does not clear a repair.
    frappe.db.set_value("Gear Maintenance Ticket", ticket.name, "quarantined", 0)
    findings = reconciliation.review()
    assert not frappe.db.get_value("Gear Maintenance Ticket", ticket.name, "quarantined")
    assert event in findings["incomplete_serial_events"]
    assert ticket.name in findings["unmatched_quarantine_tickets"]
    assert project.name in findings["signed_without_archive"]
    assert {"invoice": invoice, "docstatus": 0, "possible_projects": [project.name]} in findings["unlinked_invoice_candidates"]
    assert not frappe.db.get_value("Sales Invoice", invoice, "av_rental_project")
    frappe.set_user(_user("Warehouse Technician", uid))
    _reject(reconciliation.review, frappe.PermissionError)


def _prep_and_pat():
    project, truck, line, uid = _fixture(qty=1)
    other, second, sibling, _ = _fixture(qty=1)
    sku = _item(uid)
    for row in (line, sibling):
        row.item_code = sku
        row.shortage_severity = "Warning"
        row.save()
    sales = _user("Sales User", uid)
    viewer = _user("Availability Viewer", uid)
    manager = _user("Rental Manager", uid)
    frappe.get_doc("User", viewer).add_roles("Sales User")
    frappe.db.set_value("Rental Project", project.name, "account_manager", sales)

    def check_prep(expected):
        report = api.equipment_availability(nowdate(), add_days(nowdate(), 1), sku, project.warehouse)
        assert report["rows"][0]["shortage_qty"] == 2, report
        prep = api.source_before_prep(warehouse=project.warehouse)
        for payload in (report, prep):
            warnings = [w for w in payload["component_warnings"] if w["item_code"] == sku]
            assert {w["gear_list"] for w in warnings} == expected, warnings
            grouped = [w for day in payload["source_before_prep"] for w in day["items"] if w["item_code"] == sku]
            assert grouped == warnings

    frappe.set_user(sales)
    check_prep({truck.name})
    _reject(lambda: api.project_pat_pack(other.name), frappe.PermissionError)
    frappe.set_user(viewer)
    check_prep(set())
    _reject(lambda: api.project_pat_pack(project.name), frappe.PermissionError)
    frappe.set_user(manager)
    check_prep({truck.name, second.name})
    assert any(a["category"] == "source_before_prep" and sku in a["title"]
               for a in api.get_operational_alerts()["alerts"])

    frappe.set_user("Administrator")
    serial = "PAT-" + uid
    unit = frappe.get_doc(dict(doctype="Rental Unit", unit_code=serial, serial_no=serial,
                               item_code=sku, warehouse=project.warehouse)).insert()
    api.record_unit_inspection(unit.name, "PAT Electrical", 1, 30, "private workshop notes")
    frappe.set_user(_user("Warehouse Technician", uid))
    assert not api.project_pat_pack(project.name)["rows"]
    specs = [{"rental_line": line.name, "qty": 1}]
    api.issue_lines(specs, "Fixture", truck.name, serial)
    pack = api.project_pat_pack(project.name)
    assert len(pack["rows"]) == 1 and "private workshop notes" not in str(pack)
    row = pack["rows"][0]
    assert (row["serial_no"], row["status"], row["last_test"]) == (serial, "Current", nowdate()), row
    assert not api.project_pat_pack(other.name)["rows"]
    api.partial_return(specs, "Fixture", truck.name, serial)
    assert not api.project_pat_pack(project.name)["rows"]
