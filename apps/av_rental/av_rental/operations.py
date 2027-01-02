"""Desk operations that share the rental controllers and permissions."""
import json

import frappe
from frappe.utils import cint, getdate, now_datetime

from av_rental import domain, planning
from av_rental.guards import VALIDATED_INSERT


def validate_fulfilment(doc):
    try:
        doc.fulfilment_method, doc.delivery_address = planning.fulfilment(
            doc.get("fulfilment_method"), doc.get("delivery_address"))
    except domain.DomainError as exc:
        frappe.throw(frappe._(str(exc)))


def holiday_dates(calendar):
    if not calendar:
        return set()
    return {getdate(day) for day in frappe.get_all(
        "Holiday", filters={"parent": calendar, "parenttype": "Holiday List"}, pluck="holiday_date",
    )}


def apply_vehicle(doc):
    if not doc.fleet_vehicle:
        return
    vehicle = frappe.get_doc("Rental Vehicle", doc.fleet_vehicle)
    if vehicle.disabled:
        frappe.throw("Choose an active fleet vehicle")
    doc.vehicle_ref = vehicle.plate
    if doc.get("doctype") != "Sub Hire Order":
        doc.max_payload_kg = vehicle.max_payload_kg


def project_defaults(doc):
    before = doc.get_doc_before_save()
    if doc.project_type and (not before or doc.project_type != before.project_type):
        defaults = frappe.get_doc("Rental Project Type", doc.project_type)
        for key in ("pricing_profile", "prep_buffer_hours", "turnaround_hours"):
            doc.set(key, defaults.get(key))
    try:
        planning.project_charges(doc.services, doc.additional_costs)
    except domain.DomainError as exc:
        frappe.throw(str(exc))


def update_project_prices(project, changed_dates=(), reset_profile=False):
    """Refresh affected estimates only. Signed snapshots and ERPNext documents stay immutable."""
    from av_rental import api
    _lists, lines, events = api._load_project_rows(project)
    affected = set()
    for line in lines:
        if domain.is_comment_line(line) or line.is_consumable:
            continue
        start, end = domain.usage_window(line)
        if reset_profile or (start and end and planning.intersects_closure(start, end, changed_dates)):
            line.charge_days = None
            affected.add(line.name)
    summary = api._financials(project, lines, events)
    for row in summary["baseline_rows"]:
        if row["rental_line"] in affected:
            frappe.db.set_value("Rental Line", row["rental_line"], {
                "charge_days": row["charge_days"], "line_total": row["amount"],
            })
    frappe.db.set_value("Rental Project", project, "estimated_hire_total", summary["grand_total"],
                        update_modified=False)
    return summary["grand_total"]


def calendar_changed(doc, method=None):
    before = doc.get_doc_before_save()
    if not before or not frappe.db.exists("DocType", "Rental Project"):
        return
    dates = {getdate(r.holiday_date) for r in before.holidays} ^ {getdate(r.holiday_date) for r in doc.holidays}
    if not dates or not frappe.db.has_column("Rental Project", "non_working_days"):
        return
    for name in frappe.get_all("Rental Project", filters={"non_working_days": doc.name}, pluck="name"):
        update_project_prices(name, changed_dates=dates)


def _fields(row, names):
    return {key: row.get(key) for key in names.split()}


@frappe.whitelist(methods=["POST"])
def save_template(project: str, template_name: str):
    """Snapshot only planning fields. Do not copy customers, assignments or custody."""
    from av_rental import api
    api._require_perm("Rental Project Template", "create")
    lists, lines, _ = api._snapshot(project)
    doc = frappe.get_doc("Rental Project", project)
    if not lists:
        frappe.throw("Add a gear list first")
    for row in lines:
        if domain.is_comment_line(row) and not row.item_name:
            row.item_name = frappe.db.get_value("Rental Line", row.name, "description")
    blueprint = {
        "anchor": doc.planned_start,
        "lists": [_fields(row, "name list_name list_type parent_gear_list is_group planned_out planned_in max_payload_kg")
                  for row in lists],
        "lines": [_fields(row, "name gear_list parent_rental_line item_code item_name line_type qty is_consumable "
                        "daily_rate unit_weight_kg unit_power_watts replacement_value planned_out planned_in "
                        "usage_start usage_end schedule_name kit_component kit_source is_locked allow_removal "
                        "show_on_customer_documents returnable shortage_severity") for row in lines],
        "schedules": [_fields(row, "schedule_name period_type start_datetime end_datetime is_usage_period linked_gear_list")
                      for row in doc.time_schedules],
    }
    template = frappe.get_doc({
        "doctype": "Rental Project Template", "template_name": template_name,
        "blueprint": json.dumps(blueprint, default=str),
        "summary": f"{len(lists)} lists, {len(lines)} lines, {len(doc.time_schedules)} schedules",
    })
    template.flags.rental_validation = VALIDATED_INSERT
    return template.insert().name


def _ordered(rows, parent):
    inserted = set()
    remaining = list(rows)
    while remaining:
        ready = [row for row in remaining if not row.get(parent) or row[parent] in inserted]
        if not ready:
            frappe.throw("Invalid template hierarchy")
        for row in ready:
            inserted.add(row["name"])
            remaining.remove(row)
            yield row


@frappe.whitelist(methods=["POST"])
def apply_template(project: str, template: str):
    from av_rental import api
    api._require_perm("Rental Project", "write", project)
    api._require_perm("Rental Project Template", "read", template)
    target = frappe.get_doc("Rental Project", project, for_update=True)
    if (target.project_status != "Draft" or target.time_schedules
            or frappe.db.exists("Gear List", {"rental_project": project})):
        frappe.throw("Templates require an empty draft project")
    data = json.loads(frappe.get_doc("Rental Project Template", template).blueprint)
    shift = domain.parse_dt(target.planned_start) - domain.parse_dt(data["anchor"])
    for group in ("lists", "lines", "schedules"):
        for row in data[group]:
            for key in ("planned_out", "planned_in", "start_datetime", "end_datetime", "usage_start", "usage_end"):
                if row.get(key):
                    row[key] = domain.parse_dt(row[key]) + shift
    lists = {}
    lines = {}
    for row in _ordered(data["lists"], "parent_gear_list"):
        old = row.pop("name")
        row["parent_gear_list"] = lists.get(row["parent_gear_list"])
        lists[old] = frappe.get_doc(dict(row, doctype="Gear List", rental_project=project,
                                         warehouse=target.warehouse)).insert().name
    for row in data["schedules"]:
        row["linked_gear_list"] = lists.get(row["linked_gear_list"])
        target.append("time_schedules", row)
    target.save()
    # New templates snapshot the children. Re-expanding parents here would
    # duplicate those reservations and restore intentionally removed add-ons.
    snapshot_parents = {r["parent_rental_line"] for r in data["lines"] if r.get("kit_component")}
    for row in _ordered(data["lines"], "parent_rental_line"):
        old = row.pop("name")
        row["gear_list"] = lists[row["gear_list"]]
        row["parent_rental_line"] = lines.get(row["parent_rental_line"])
        line = frappe.get_doc(dict(row, doctype="Rental Line", rental_project=project, warehouse=target.warehouse))
        if old in snapshot_parents:
            line.flags.restore_kit_snapshot = VALIDATED_INSERT
        lines[old] = line.insert().name
    return {"lists": len(lists), "lines": len(lines)}


@frappe.whitelist()
def packing(project: str, gear_list: str | None = None):
    from av_rental import api
    lists, lines, events = api._snapshot(project)
    if gear_list:
        names = set(domain.subtree_names(lists, gear_list))
        lines = [row for row in lines if row.gear_list in names]
    rows = domain.pull_sheet_rows(lists, lines, events)
    by_line = {}
    for event in events:
        by_line.setdefault(event.rental_line, []).append(event)
    alternatives = {}
    if gear_list:
        codes = {row["item_code"] for row in rows if row["item_code"]}
        if codes:
            alternatives = dict(frappe.get_all("Item", filters={"name": ["in", list(codes)]},
                                                fields=["name", "av_alternative_item"], as_list=True))
    for row in rows:
        prior = by_line.get(row["rental_line"], [])
        if (not prior and not row["serial_no"] and not row["is_subrented"] and not row["sub_hire_order"]
                and row["line_type"] == domain.LINE_TYPE_CATALOG):
            row["can_substitute"] = True
            row["alternative"] = alternatives.get(row["item_code"])
        row["returned_qty"] = domain.returned_qty(prior)
        row["missing_qty"] = domain.unresolved_missing_qty(prior)
    keys = ("planned_qty", "issued_qty", "returned_qty", "missing_qty", "to_pull_qty", "total_weight_kg")
    totals = {k: round(sum(row[k] for row in rows), 3) for k in keys}
    selected = next((gl for gl in lists if gl.name == gear_list), None)
    if selected and selected.fleet_vehicle:
        vehicle = frappe.get_doc("Rental Vehicle", selected.fleet_vehicle)
        selected.max_payload_kg = None if vehicle.disabled else vehicle.max_payload_kg
    totals["capacity"] = selected.get("max_payload_kg") if selected else None
    totals["unknown_weight"] = any(r["planned_qty"] and not r["total_weight_kg"] for r in rows)
    return dict(rows=rows, totals=totals, status=domain.fulfilment_status(lines, events))


@frappe.whitelist(methods=["POST"])
def substitute(line: str, replacement: str, original: str):
    """Only substitute a still-planned catalog line. Keep quoted rates, reset asset metadata."""
    from av_rental import api
    api._require_perm("Rental Line", "read", line)
    doc = frappe.get_doc("Rental Line", line, for_update=True)
    api._require_perm("Rental Project", "read", doc.rental_project)
    approved = frappe.db.get_value("Item", doc.item_code, "av_alternative_item")
    warehouse_swap = not frappe.has_permission("Rental Line", "write", doc)
    if warehouse_swap:
        api._require_roles({"Warehouse Technician"}, "Only warehouse staff may use approved swaps")
        api._require_perm("Gear List", "write", doc.gear_list)
        if not approved or replacement != approved:
            frappe.throw("Choose the approved alternative", frappe.PermissionError)
    else:
        api._require_perm("Rental Project", "write", doc.rental_project)
    if (doc.item_code != original or replacement == original or doc.sub_hire_order or doc.serial_no or doc.is_subrented
            or doc.line_type != domain.LINE_TYPE_CATALOG or frappe.db.exists("Rental Event", {"rental_line": line})):
        frappe.throw("Choose an unassigned, unused catalog line of the original item")
    item = frappe.get_doc("Item", replacement)
    if item.disabled or not item.is_stock_item:
        frappe.throw("Choose an active stock item")
    doc.item_code = item.name
    for field in ("item_name", "gear_item_type", "brand", "uom", "unit_weight_kg", "unit_power_watts",
                  "replacement_value", "is_consumable", "assigned_frankenstein_note"):
        doc.set(field, None)
    # Warehouse staff may only apply the catalog's pre-approved change to this locked row.
    doc.flags.approved_swap = VALIDATED_INSERT
    doc.save(ignore_permissions=warehouse_swap)
    return doc.name


def selected_equipment(source, products):
    from av_rental import api
    codes = api._as_list(products)
    if (source not in ("Gear Product Reference", "Item") or len(codes) > 100
            or not all(isinstance(code, str) and code for code in codes) or len(set(codes)) != len(codes)):
        frappe.throw("Select up to 100 distinct products")
    fields = ["name"] if source == "Item" else ["name", "linked_item", "external_remarks"]
    rows = frappe.get_list(source, filters={"name": ["in", codes]}, fields=fields, limit_page_length=0)
    by_name = {row.name: row for row in rows}
    if len(rows) != len(codes):
        frappe.throw("Choose visible equipment", frappe.PermissionError)
    items = [(code, None) if source == "Item" else (by_name[code].linked_item, by_name[code].external_remarks)
             for code in codes]
    if not all(code for code, _ in items) or len(set(code for code, _ in items)) != len(items):
        frappe.throw("Every selected product needs a distinct linked Item")
    return items


@frappe.whitelist(methods=["POST"])
def add_products(gear_list: str, products, qty: float = 1, source: str = "Gear Product Reference"):
    from av_rental import api
    api._require_perm("Gear List", "write", gear_list)
    api._require_perm("Rental Line", "create")
    gl = frappe.get_doc("Gear List", gear_list)
    api._require_perm("Rental Project", "write", gl.rental_project)
    items = selected_equipment(source, products)
    available = frappe.get_all("Item", filters={"name": ["in", [code for code, _ in items]],
                                                "disabled": 0, "is_stock_item": 1}, pluck="name")
    if len(available) != len(items) or domain.qty(qty) <= 0:
        frappe.throw("Select active stock items and enter a positive quantity")
    return [frappe.get_doc({"doctype": "Rental Line", "gear_list": gl.name, "rental_project": gl.rental_project,
                            "item_code": code, "external_remarks": note, "qty": domain.qty(qty)}).insert().name
            for code, note in items]


@frappe.whitelist(methods=["POST"])
def clear_repair(ticket: str, reason: str):
    """Release only this minor repair hold, never an inspection, seal or QC block."""
    from av_rental import api, custody
    api._require_roles({"Rental Manager", "System Manager"}, "Manager clearance required")
    api._require_perm("Gear Maintenance Ticket", "write", ticket)
    doc = frappe.get_doc("Gear Maintenance Ticket", ticket, for_update=True)
    serials = custody.serials(doc.serial_no)
    if (doc.status not in ("In Repair", "Awaiting Parts") or doc.severity != "Minor"
            or len(serials) != 1 or doc.qty != 1 or not reason.strip()):
        frappe.throw("Only a single identified unit in a minor repair can be cleared with a reason")
    unit = frappe.get_doc("Rental Unit", {"serial_no": serials[0]}, for_update=True)
    if unit.item_code != doc.item_code or custody.unit_block(unit.as_dict(), getdate()):
        frappe.throw("Resolve unit, inspection and QC holds before clearing a repair")
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.repair_clearance = 1
    doc.clearance_reason = reason.strip()
    doc.cleared_at = now_datetime()
    doc.cleared_by = frappe.session.user
    doc.save()
    return doc.name


@frappe.whitelist(methods=["POST"])
def inspect_batch(template: str, inspections):
    """Each serial gets its own immutable evidence and normal quarantine processing."""
    from av_rental import api
    api._require_perm("Bench QC Record", "create")
    entries = _inspection_entries(inspections)
    return [api.submit_bench_qc(template, row["unit"], row.get("results"), row["notes"], 1)
            for row in entries]


def _signed_in():
    if not frappe.session.user or frappe.session.user == "Guest":
        frappe.throw("Sign in to request equipment", frappe.PermissionError)


def published_products(codes=None):
    """Internal identifiers are only available to signed-in requesters."""
    _signed_in()
    return _published_products(codes)


def guest_catalogue():
    """Never pass item links, record names or stock figures to the public template."""
    if not cint(frappe.db.get_single_value("AV Rental Settings", "allow_guest_catalogue")):
        return None
    return [dict(product_name=p.product_name, featured_online=p.featured_online, online_rate=p.online_rate)
            for p in _published_products()]


def _published_products(codes=None):
    filters = {"published_online": 1, "online_rate": [">", 0]}
    if codes is not None:
        filters["name"] = ["in", codes]
    products = frappe.get_all(
        "Gear Product Reference", filters=filters,
        fields=["name", "product_name", "linked_item", "featured_online", "online_rate"],
        order_by="featured_online desc, product_name asc",
    )
    if not products:
        return []
    active = set(frappe.get_all("Item", filters={
        "name": ["in", [r.linked_item for r in products]], "disabled": 0, "is_stock_item": 1,
    }, pluck="name"))
    return [p for p in products if p.linked_item in active]


@frappe.whitelist(methods=["POST"])
def submit_request(requested_from: str, requested_until: str, items, notes: str = "",
                   fulfilment_method: str = "", delivery_address: str = ""):
    from av_rental import api
    _signed_in()
    try:
        start, end = (domain.parse_dt(v + ":00" if len(v) == 16 else v)
                      for v in (requested_from, requested_until))
        if not start or not end or start <= now_datetime() or end <= start:
            frappe.throw("Choose a future rental period")
    except (ValueError, TypeError, domain.DomainError):
        frappe.throw("Invalid rental dates")
    entries = api._as_list(items)
    if not 1 <= len(entries) <= 100 or len(notes) > 2000:
        frappe.throw("Invalid request size")
    quantities = {}
    for entry in entries:
        if not isinstance(entry, dict):
            frappe.throw("Invalid request item")
        code = entry.get("product")
        qty = entry.get("qty")
        if (not isinstance(code, str) or not code or code in quantities or
                type(qty) is not int or not 1 <= qty <= 10000):
            frappe.throw("Choose distinct products with positive whole quantities")
        quantities[code] = qty
    products = published_products(list(quantities))
    if len(products) != len(entries):
        frappe.throw("An item is no longer available for requests")
    doc = frappe.get_doc({
        "doctype": "Rental Request", "requested_by": frappe.session.user, "requested_from": start,
        "requested_until": end, "notes": notes.strip(),
        "fulfilment_method": fulfilment_method, "delivery_address": delivery_address,
        "items": [dict(item_code=p.linked_item, item_name=p.product_name, qty=quantities[p.name],
                       daily_rate=p.online_rate) for p in products],
    })
    # Portal users have no Desk access to requests. Only this fixed, server-built record is allowed.
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.insert(ignore_permissions=True)
    return doc.name


@frappe.whitelist(methods=["POST"])
def request_hold(request: str, customer: str, company: str, warehouse: str):
    from av_rental import api, holds
    api._require_roles({"Rental Manager", "System Manager"}, "Manager review required")
    api._require_perm("Rental Request", "write", request)
    doc = frappe.get_doc("Rental Request", request, for_update=True)
    if doc.rental_hold:
        api._require_perm("Rental Hold", "read", doc.rental_hold)
        return doc.rental_hold
    if doc.requested_from <= now_datetime():
        frappe.throw("The requested start has passed")
    if not warehouse or not frappe.db.exists("Warehouse", {
        "name": warehouse, "company": company, "is_group": 0, "disabled": 0,
    }):
        frappe.throw("Choose a warehouse for the selected company")
    if not customer or frappe.db.get_value("Customer", customer, "disabled"):
        frappe.throw("Choose an active customer")
    for item in doc.items:
        if frappe.db.get_value("Item", item.item_code, "disabled"):
            frappe.throw("An item has been disabled")
    hold = api.create_rental_hold(
        hold_title=doc.name, customer=customer, company=company, warehouse=warehouse,
        hold_start=str(doc.requested_from), hold_end=str(doc.requested_until),
        items=[_fields(r, "item_code qty daily_rate") for r in doc.items],
        fulfilment_method=doc.fulfilment_method or "", delivery_address=doc.delivery_address or "",
        site_contact=doc.requested_by, notes=doc.notes or "", hold_priority=holds.PRIORITY_SECOND,
    )
    doc.rental_hold = hold["rental_hold"]
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return doc.rental_hold


@frappe.whitelist(methods=["POST"])
def packing_note(line: str, note: str):
    """Keep warehouse notes on the internal timeline, separate from quote descriptions."""
    from html import escape
    from av_rental import api
    api._require_perm("Rental Line", "read", line)
    doc = frappe.get_doc("Rental Line", line)
    api._require_perm("Rental Project", "read", doc.rental_project)
    api._require_perm("Gear List", "write", doc.gear_list)
    if not note.strip() or len(note) > 2000:
        frappe.throw("Enter a note of up to 2000 characters")
    return doc.add_comment("Comment", escape(note.strip())).name

def _inspection_entries(inspections):
    from av_rental import api
    entries = api._as_list(inspections)
    if not 1 <= len(entries) <= 50:
        frappe.throw("Select between one and fifty units")
    units = set()
    for entry in entries:
        name = entry.get("unit") if isinstance(entry, dict) else None
        if (not isinstance(name, str) or not name or name in units
                or not isinstance(entry.get("notes"), str) or not entry["notes"].strip()):
            frappe.throw("Provide one inspection with evidence per unit")
        units.add(name)
    return sorted(entries, key=lambda row: row["unit"])


@frappe.whitelist(methods=["POST"])
def record_due_inspections(inspections):
    """Renew only scheduled inspections, without overriding independent Bench QC holds."""
    from av_rental import api
    api._require_roles({"Rental Manager", "System Manager", "Warehouse Technician", "Service Technician"},
                       "Workshop access required")
    entries = _inspection_entries(inspections)
    checked = []
    for row in entries:
        name = row["unit"]
        api._require_perm("Rental Unit", "write", name)
        unit = frappe.get_doc("Rental Unit", name, for_update=True)
        if (unit.status == "Retired" or not unit.inspection_type or not unit.next_inspection_due
                or getdate(unit.next_inspection_due) > getdate() or unit.inspection_type != row.get("inspection_type")
                or type(row.get("passed")) is not int or row["passed"] not in (0, 1)):
            frappe.throw("Each unit needs a matching due inspection and an explicit result")
        checked.append((unit, row))
    return [
        api.record_unit_inspection(unit.name, unit.inspection_type, row["passed"], unit.inspection_interval_days,
                                   f"{frappe.session.user}: {row['notes'].strip()}")
        for unit, row in checked
    ]
