"""Desk regressions on the seeded disposable site, always rolled back."""
import frappe
from frappe.utils import add_days, nowdate

from av_rental import api, desk_tools, operations
from av_rental.site_checks import _fixture, _reject, _user


def run():
    if not __debug__ or frappe.local.site != "safety.localhost":
        raise RuntimeError("Run on the disposable safety.localhost with assertions enabled")
    passed = []
    for case in (_calendar, _catalog, _packing, _reader):
        try:
            case()
            passed.append(case.__name__)
        finally:
            frappe.set_user("Administrator")
            frappe.db.rollback()
    return dict(passed=passed)


def _calendar():
    project, truck, line, uid = _fixture()
    sales = _user("Sales User", uid)
    warehouse = _user("Warehouse Technician", uid)
    project.reload()
    project.account_manager = sales
    project.save()
    other = _fixture()[0]
    data = dict(doctype="Rental Crew Assignment", rental_project=project.name, role="Driver",
                external_crew_ref=uid, start_at=add_days(nowdate(), -1), end_at=add_days(nowdate(), 1),
                status="Confirmed", day_rate=50, staff_user=sales)
    shift = frappe.get_doc(data.copy()).insert()
    frappe.get_doc(dict(data, status="Declined")).insert()
    frappe.get_doc(dict(data, staff_user=warehouse)).insert()
    profit = api.project_profit(project.name)
    assert profit["crew_cost"] == 200 and profit["total_cost"] == 200
    cash = next(row for row in api.project_cashflow_rows() if row["rental_project"] == project.name)
    assert cash["projected_margin"] == profit["projected_margin"]
    frappe.set_user(sales)
    rows = desk_tools.schedule_week(nowdate(), "mine")
    assert len(rows) == 1 and rows[0].name == shift.name and "day_rate" not in rows[0]
    assert (rows[0].offset, rows[0].days) == (0, 1)
    assert not desk_tools.schedule_week(add_days(nowdate(), 1), "mine")
    visible = {r.name for r in desk_tools.schedule_week(nowdate(), "projects")}
    assert project.name in visible and other.name not in visible
    _reject(lambda: api.project_profit(project.name), frappe.PermissionError)
    assert all("crew_cost" not in r for r in api.project_cashflow_rows())
    _reject(lambda: desk_tools.schedule_week(nowdate(), warehouse))


def _catalog():
    project, truck, line, uid = _fixture()
    sku = line.item_code
    frappe.db.set_value("Item", sku, dict(av_internal_remarks="Private " + uid, av_external_remarks="Public " + uid))
    added = operations.add_products(truck.name, [sku, "SAFETY-BOND"], 2, "Item")
    assert len(added) == 2
    _reject(lambda: operations.add_products(truck.name, [sku, sku], 1, "Item"))
    _reject(lambda: operations.add_products(truck.name, [sku], 1, "User"))
    frappe.db.set_value("Item", sku, "av_external_remarks", "Changed " + uid)
    payload = api.get_online_quote(project.name)
    assert "Public " + uid in str(payload)
    assert "Private " + uid not in str(payload) and "Changed " + uid not in str(payload)
    labels = desk_tools.qr_labels("Item", [sku, "SAFETY-BOND"])
    assert len(labels) == 2 and labels[0]["label"] == sku
    assert "<path" in labels[0]["svg"] and api.resolve_scan(labels[0]["code"])["item_code"] == sku
    assert len(desk_tools.qr_labels("Gear List", [truck.name])) == 4


def _packing():
    project, truck, line, uid = _fixture()
    sku = line.item_code
    substitute = "SAFETY-BOND"
    frappe.db.set_value("Item", sku, "av_alternative_item", substitute)
    operator = _user("Warehouse Technician", uid)
    frappe.set_user(operator)
    assert not frappe.has_permission("Rental Line", "write", line)
    row = operations.packing(project.name, truck.name)["rows"][0]
    assert row["alternative"] == substitute and row["can_substitute"]
    _reject(lambda: operations.substitute(line.name, "DIM-12", sku), frappe.PermissionError)
    _reject(lambda: operations.substitute(line.name, substitute, "wrong"))
    operations.substitute(line.name, substitute, sku)
    swapped = frappe.get_doc("Rental Line", line.name)
    assert swapped.item_code == substitute and swapped.daily_rate == line.daily_rate
    assert swapped.qty == line.qty and swapped.gear_list == truck.name
    api.issue_gear_list(truck.name, "Book Everything")
    _reject(lambda: api.issue_gear_list(truck.name, "Book Everything"))
    assert not operations.packing(project.name, truck.name)["rows"][0].get("can_substitute")
    api.return_gear_list(truck.name, "Board return")
    assert operations.packing(project.name, truck.name)["totals"]["returned_qty"] == line.qty


def _reader():
    project, truck, line, uid = _fixture()
    tag = "EPC-" + uid
    unit = frappe.get_doc(dict(doctype="Rental Unit", serial_no=uid, unit_code=uid, status="Ready",
                               item_code=line.item_code, warehouse=project.warehouse, rfid_tag=tag.lower())).insert()
    viewer = _user("Availability Viewer", uid)
    operator = _user("Warehouse Technician", uid)
    frappe.set_user(operator)
    result = api.rfid_gate_scan([tag.lower(), " " + tag, "UNKNOWN-" + uid])
    assert result["total_unique"] == 2 and result["unknown"] == ["UNKNOWN-" + uid]
    assert len(result["matched"]) == 1 and result["matched"][0]["name"] == unit.name
    scan = api.rfid_gate_scan([tag, tag.lower()], gear_list=truck.name)["matched"]
    assert len(scan) == 1 and scan[0]["rental_line"] == line.name and "seal_number" not in scan[0]
    label = desk_tools.qr_labels("Rental Unit", [unit.name])[0]
    assert label["code"] == result["matched"][0]["unit_barcode"]
    assert api.resolve_scan(label["code"], truck.name)["serial_no"] == uid
    assert not frappe.db.exists("Rental Event", {"rental_line": line.name})
    issued = api.commit_scan_batch(truck.name, "issue", scan, "Reader review")
    assert len(issued["events"]) == 1
    assert frappe.db.get_value("Rental Event", issued["events"][0], "serial_numbers") == uid
    _reject(lambda: api.commit_scan_batch(truck.name, "issue", scan, "Already in custody"))
    api.commit_scan_batch(truck.name, "return", scan, "Reader check-in")
    assert operations.packing(project.name, truck.name)["totals"]["returned_qty"] == 1
    frappe.set_user("Administrator")
    frappe.copy_doc(line).insert()
    frappe.set_user(operator)
    _reject(lambda: api.rfid_gate_scan([tag], gear_list=truck.name))
    frappe.set_user(viewer)
    _reject(lambda: api.rfid_gate_scan([tag]), frappe.PermissionError)
    _reject(lambda: desk_tools.qr_labels("Rental Unit", [unit.name]), frappe.PermissionError)
