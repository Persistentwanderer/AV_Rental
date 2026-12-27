"""Desk and HTTP actions for AV Rental.

Each hire action appends immutable Rental Event rows and refreshes only the
affected gear-list subtree. Also provides fleet availability, warehouse pull
sheets, gear kit expansion, maintenance/quarantine integration, and native
ERPNext bridges (Quotation, Sales Invoice, Purchase Order, Stock Entry).
"""

from __future__ import annotations

from collections import defaultdict

import frappe
from frappe.utils import now_datetime, nowdate

from av_rental import availability, domain, pricing

EVENT_COLUMNS = [
    "name",
    "rental_project",
    "gear_list",
    "rental_line",
    "event_type",
    "scope",
    "qty",
    "event_timestamp",
    "reason",
    "actor",
    "extended_until",
    "batch_id",
    "serial_numbers",
    "maintenance_ticket",
]

LINE_COLUMNS = [
    "name",
    "gear_list",
    "rental_project",
    "parent_rental_line",
    "kit_source",
    "item_code",
    "item_name",
    "qty",
    "uom",
    "warehouse",
    "serial_no",
    "is_consumable",
    "unit_weight_kg",
    "unit_power_watts",
    "daily_rate",
    "charge_days",
    "discount_pct",
    "line_total",
    "replacement_value",
    "planned_out",
    "planned_in",
]

LIST_COLUMNS = [
    "name",
    "list_name",
    "parent_gear_list",
    "rental_project",
    "list_type",
    "list_status",
    "prep_status",
    "vehicle_ref",
    "planned_out",
    "planned_in",
    "warehouse",
    "is_group",
]

REPORT_COLUMNS = [
    {"label": "List Path", "fieldname": "list_path", "fieldtype": "Data", "width": 220},
    {"label": "Gear List", "fieldname": "gear_list_name", "fieldtype": "Data", "width": 130},
    {"label": "Parent List", "fieldname": "parent_gear_list", "fieldtype": "Link", "options": "Gear List", "width": 120},
    {"label": "Line", "fieldname": "rental_line", "fieldtype": "Link", "options": "Rental Line", "width": 130},
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
    {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 170},
    {"label": "Consumable", "fieldname": "is_consumable", "fieldtype": "Check", "width": 90},
    {"label": "Planned Qty", "fieldname": "planned_qty", "fieldtype": "Float", "width": 100},
    {"label": "Issued", "fieldname": "issued_qty", "fieldtype": "Float", "width": 80},
    {"label": "Returned", "fieldname": "returned_qty", "fieldtype": "Float", "width": 85},
    {"label": "Damaged", "fieldname": "damaged_qty", "fieldtype": "Float", "width": 85},
    {"label": "Missing", "fieldname": "missing_qty", "fieldtype": "Float", "width": 80},
    {"label": "On Hire", "fieldname": "on_hire_qty", "fieldtype": "Float", "width": 85},
    {"label": "Line Total", "fieldname": "line_total", "fieldtype": "Currency", "width": 110},
    {"label": "Planned Out", "fieldname": "planned_out", "fieldtype": "Datetime", "width": 160},
    {"label": "Planned In", "fieldname": "planned_in", "fieldtype": "Datetime", "width": 160},
    {"label": "Effective Expected In", "fieldname": "effective_expected_in", "fieldtype": "Datetime", "width": 170},
]

AVAILABILITY_COLUMNS = [
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
    {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 190},
    {"label": "Owned Fleet", "fieldname": "owned_qty", "fieldtype": "Float", "width": 105},
    {"label": "Quarantined", "fieldname": "quarantined_qty", "fieldtype": "Float", "width": 105},
    {"label": "Net Fleet", "fieldname": "net_fleet_qty", "fieldtype": "Float", "width": 95},
    {"label": "Sub-Hire Supply", "fieldname": "subhire_qty", "fieldtype": "Float", "width": 115},
    {"label": "Peak Committed", "fieldname": "committed_qty", "fieldtype": "Float", "width": 120},
    {"label": "Available", "fieldname": "available_qty", "fieldtype": "Float", "width": 95},
    {"label": "Shortage", "fieldname": "shortage_qty", "fieldtype": "Float", "width": 95},
    {"label": "Peak At", "fieldname": "peak_at", "fieldtype": "Datetime", "width": 160},
    {"label": "Overlapping Projects", "fieldname": "conflicting_projects", "fieldtype": "Data", "width": 220},
]

PULL_SHEET_COLUMNS = [
    {"label": "List Path", "fieldname": "list_path", "fieldtype": "Data", "width": 200},
    {"label": "Type", "fieldname": "list_type", "fieldtype": "Data", "width": 100},
    {"label": "Prep Status", "fieldname": "prep_status", "fieldtype": "Data", "width": 100},
    {"label": "Vehicle / Ref", "fieldname": "vehicle_ref", "fieldtype": "Data", "width": 120},
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
    {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 170},
    {"label": "Planned Qty", "fieldname": "planned_qty", "fieldtype": "Float", "width": 100},
    {"label": "Issued", "fieldname": "issued_qty", "fieldtype": "Float", "width": 80},
    {"label": "To Pull", "fieldname": "to_pull_qty", "fieldtype": "Float", "width": 85},
    {"label": "In Stock", "fieldname": "warehouse_stock_qty", "fieldtype": "Float", "width": 90},
    {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 140},
    {"label": "Weight (kg)", "fieldname": "total_weight_kg", "fieldtype": "Float", "width": 95},
    {"label": "Power (W)", "fieldname": "total_power_watts", "fieldtype": "Float", "width": 95},
    {"label": "Serial Nos", "fieldname": "serial_no", "fieldtype": "Data", "width": 150},
    {"label": "Planned Out", "fieldname": "planned_out", "fieldtype": "Datetime", "width": 160},
]


def has_app_permission() -> bool:
    return bool(frappe.has_permission("Rental Project", "read"))


def _require_event_create():
    if not frappe.has_permission("Rental Event", "create"):
        frappe.throw("Not permitted to record hire events", frappe.PermissionError)


def _as_list(value):
    if isinstance(value, str):
        value = frappe.parse_json(value)
    if isinstance(value, dict):
        value = [value]
    if not isinstance(value, (list, tuple)) or not value:
        frappe.throw("Pass at least one line as {rental_line, qty}")
    return list(value)


def _snapshot(project: str):
    if not project or not frappe.db.exists("Rental Project", project):
        frappe.throw(f"Rental Project {project} was not found")
    if not frappe.has_permission("Rental Project", "read", project):
        frappe.throw("Not permitted to read this rental project", frappe.PermissionError)
    gear_lists = frappe.get_all("Gear List", filters={"rental_project": project}, fields=LIST_COLUMNS)
    lines = frappe.get_all("Rental Line", filters={"rental_project": project}, fields=LINE_COLUMNS)
    events = frappe.get_all(
        "Rental Event",
        filters={"rental_project": project},
        fields=EVENT_COLUMNS,
        order_by="event_timestamp asc, creation asc",
    )
    return gear_lists, lines, events


def _project_of_list(gear_list: str) -> str:
    project = frappe.db.get_value("Gear List", gear_list, "rental_project")
    if not project:
        frappe.throw(f"Gear List {gear_list} was not found")
    return project


def _raise_domain(exc: domain.DomainError):
    frappe.throw(str(exc), frappe.ValidationError)


def _stamp_public(value):
    if value is None:
        return None
    parsed = domain.parse_dt(value)
    if parsed is None:
        return None
    return parsed.strftime("%Y-%m-%d %H:%M:%S")


def _stock_by_item(item_codes: list[str], warehouse: str | None = None) -> dict[str, float]:
    if not item_codes or not frappe.db.exists("DocType", "Bin"):
        return {}
    filters: dict = {"item_code": ["in", sorted(set(item_codes))]}
    if warehouse:
        filters["warehouse"] = warehouse
    totals: dict[str, float] = defaultdict(float)
    for row in frappe.get_all("Bin", filters=filters, fields=["item_code", "actual_qty"]):
        totals[row["item_code"]] += domain.qty(row.get("actual_qty"))
    return dict(totals)


@frappe.whitelist()
def effective_on_hire(rental_project: str, gear_list: str | None = None):
    """Computed on-hire rows for a project, optionally one gear-list subtree."""
    gear_lists, lines, events = _snapshot(rental_project)
    if gear_list:
        allowed = set(domain.subtree_names(gear_lists, gear_list))
        lines = [line for line in lines if line["gear_list"] in allowed]
    rows = []
    for row in domain.effective_rows(gear_lists, lines, events):
        public = dict(row)
        for key in ("planned_out", "planned_in", "effective_expected_in"):
            public[key] = _stamp_public(public.get(key))
        rows.append(public)
    return {"columns": REPORT_COLUMNS, "rows": rows}


@frappe.whitelist()
def warehouse_pull_sheet(rental_project: str, gear_list: str | None = None, outstanding_only: int = 0):
    """Warehouse pick list with stock levels, serial numbers, weight, and power."""
    gear_lists, lines, events = _snapshot(rental_project)
    if gear_list:
        allowed = set(domain.subtree_names(gear_lists, gear_list))
        lines = [line for line in lines if line["gear_list"] in allowed]
    item_codes = [line["item_code"] for line in lines if line.get("item_code")]
    stock_map = _stock_by_item(item_codes)
    rows = []
    for row in domain.pull_sheet_rows(
        gear_lists,
        lines,
        events,
        stock_by_item=stock_map,
        outstanding_only=bool(int(outstanding_only or 0)),
    ):
        public = dict(row)
        public["planned_out"] = _stamp_public(public.get("planned_out"))
        rows.append(public)
    return {"columns": PULL_SHEET_COLUMNS, "rows": rows}


@frappe.whitelist()
def equipment_availability(
    from_date: str,
    to_date: str,
    item_code: str | None = None,
    warehouse: str | None = None,
    include_drafts: int = 0,
    shortages_only: int = 0,
):
    """Sweep-line fleet availability and shortage report across overlapping hires."""
    statuses = ["Confirmed", "In Progress"]
    if int(include_drafts or 0):
        statuses.append("Draft")
    projects = frappe.get_all(
        "Rental Project",
        filters={"project_status": ["in", statuses]},
        fields=["name", "project_title", "prep_buffer_hours", "turnaround_hours"],
    )
    proj_map = {p["name"]: p for p in projects}
    project_names = list(proj_map.keys())

    line_filters: dict = {}
    if project_names:
        line_filters["rental_project"] = ["in", project_names]
    if item_code:
        line_filters["item_code"] = item_code
    if warehouse:
        line_filters["warehouse"] = warehouse

    lines = (
        frappe.get_all("Rental Line", filters=line_filters, fields=LINE_COLUMNS)
        if project_names
        else []
    )
    events_by_line: dict[str, list] = defaultdict(list)
    if lines:
        line_names = [line["name"] for line in lines]
        for ev in frappe.get_all(
            "Rental Event",
            filters={"rental_line": ["in", line_names]},
            fields=EVENT_COLUMNS,
        ):
            events_by_line[ev["rental_line"]].append(ev)

    bookings = []
    for line in lines:
        line_events = events_by_line.get(line["name"], [])
        qty = availability.booking_qty(line, line_events)
        if qty <= 0:
            continue
        proj = proj_map.get(line["rental_project"], {})
        window = availability.effective_booking_window(
            line,
            line_events,
            prep_hours=proj.get("prep_buffer_hours") or 0,
            turnaround_hours=proj.get("turnaround_hours") or 0,
        )
        if not window:
            continue
        bookings.append(
            {
                "item_code": line["item_code"],
                "qty": qty,
                "start": window[0],
                "end": window[1],
                "project": proj.get("project_title") or line["rental_project"],
            }
        )

    subhire_filters: dict = {"status": ["in", ["Confirmed", "Received"]]}
    if item_code:
        subhire_filters["item_code"] = item_code
    subhires = (
        frappe.get_all(
            "Sub Hire Order",
            filters=subhire_filters,
            fields=["item_code", "qty", "status", "needed_from", "needed_until"],
        )
        if frappe.db.exists("DocType", "Sub Hire Order")
        else []
    )

    quarantined_by_item: dict[str, float] = defaultdict(float)
    if frappe.db.exists("DocType", "Gear Maintenance Ticket"):
        ticket_filters: dict = {
            "quarantined": 1,
            "status": ["!=", "Resolved"],
        }
        if item_code:
            ticket_filters["item_code"] = item_code
        if warehouse:
            ticket_filters["warehouse"] = warehouse
        for t in frappe.get_all("Gear Maintenance Ticket", filters=ticket_filters, fields=["item_code", "qty"]):
            quarantined_by_item[t["item_code"]] += domain.qty(t.get("qty"))

    item_codes = set()
    if item_code:
        item_codes.add(item_code)
    else:
        item_codes.update(b["item_code"] for b in bookings if b.get("item_code"))
        item_codes.update(s["item_code"] for s in subhires if s.get("item_code"))
        item_codes.update(quarantined_by_item.keys())
        if frappe.db.exists("DocType", "Bin"):
            bin_filters = {"warehouse": warehouse} if warehouse else {}
            for row in frappe.get_all("Bin", filters=bin_filters, fields=["item_code", "actual_qty"]):
                if domain.qty(row.get("actual_qty")) > 0:
                    item_codes.add(row["item_code"])

    item_list = []
    if item_codes:
        item_list = frappe.get_all(
            "Item",
            filters={"name": ["in", sorted(item_codes)]},
            fields=["name as item_code", "item_name"],
        )
    owned = _stock_by_item(sorted(item_codes), warehouse=warehouse)

    try:
        rows = availability.availability_rows(
            item_list,
            owned,
            bookings,
            subhires,
            dict(quarantined_by_item),
            from_date,
            to_date,
            shortages_only=bool(int(shortages_only or 0)),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    for row in rows:
        row["peak_at"] = _stamp_public(row.get("peak_at"))
    return {"columns": AVAILABILITY_COLUMNS, "rows": rows}


@frappe.whitelist()
def project_availability(rental_project: str, include_drafts: int = 0):
    """Check fleet shortages specifically for one Rental Project's window."""
    proj = frappe.db.get_value(
        "Rental Project",
        rental_project,
        ["planned_start", "planned_end", "warehouse"],
        as_dict=True,
    )
    if not proj:
        frappe.throw(f"Rental Project {rental_project} was not found")
    return equipment_availability(
        proj.planned_start,
        proj.planned_end,
        warehouse=proj.warehouse,
        include_drafts=include_drafts,
    )


def refresh_statuses(project: str, roots: list[str]) -> dict[str, str]:
    """Recompute list_status for each root subtree. Does not save any other list."""
    gear_lists, lines, events = _snapshot(project)
    current = {row["name"]: row.get("list_status") for row in gear_lists}
    merged: dict[str, str] = {}
    for root in roots:
        if not root:
            continue
        merged.update(domain.status_updates(gear_lists, lines, events, root))
    changed = {}
    for name, status in merged.items():
        if current.get(name) != status:
            frappe.db.set_value("Gear List", name, "list_status", status)
            changed[name] = status
    return changed


@frappe.whitelist()
def refresh_logistics(rental_project: str, gear_lists_filter: list[str] | None = None):
    """Update read-only weight, power, and hire total rollups without altering modified timestamps."""
    gear_lists, lines, events = _snapshot(rental_project)
    profile = (
        frappe.db.get_value("Rental Project", rental_project, "pricing_profile")
        or pricing.PROFILE_3_DAY_WEEK
    )
    tickets = (
        frappe.get_all(
            "Gear Maintenance Ticket",
            filters={"rental_project": rental_project},
            fields=["name", "item_code", "qty", "repair_cost", "billable_to_customer", "issue_description"],
        )
        if frappe.db.exists("DocType", "Gear Maintenance Ticket")
        else []
    )
    proj_rollup = domain.rollup_logistics(gear_lists, lines)
    financials = pricing.project_financials(lines, events, tickets, profile=profile)
    frappe.db.set_value(
        "Rental Project",
        rental_project,
        {
            "total_weight_kg": proj_rollup["total_weight_kg"],
            "total_power_watts": proj_rollup["total_power_watts"],
            "estimated_hire_total": financials["grand_total"],
        },
        update_modified=False,
    )
    targets = gear_lists_filter or [gl["name"] for gl in gear_lists]
    list_rollups = {}
    for gl_name in targets:
        rollup = domain.rollup_logistics(gear_lists, lines, root=gl_name)
        frappe.db.set_value(
            "Gear List",
            gl_name,
            {
                "total_weight_kg": rollup["total_weight_kg"],
                "total_power_watts": rollup["total_power_watts"],
            },
            update_modified=False,
        )
        list_rollups[gl_name] = rollup
    return {"project": proj_rollup, "financials": financials, "lists": list_rollups}


@frappe.whitelist()
def project_financial_summary(rental_project: str):
    """Compute baseline hire, extensions, billable repairs, and missing replacement charges."""
    _gear_lists, lines, events = _snapshot(rental_project)
    profile = (
        frappe.db.get_value("Rental Project", rental_project, "pricing_profile")
        or pricing.PROFILE_3_DAY_WEEK
    )
    tickets = (
        frappe.get_all(
            "Gear Maintenance Ticket",
            filters={"rental_project": rental_project},
            fields=["name", "item_code", "qty", "repair_cost", "billable_to_customer", "issue_description"],
        )
        if frappe.db.exists("DocType", "Gear Maintenance Ticket")
        else []
    )
    return pricing.project_financials(lines, events, tickets, profile=profile)


def _insert_events(planned: list[dict]) -> list[str]:
    names = []
    for event in planned:
        payload = {
            "doctype": "Rental Event",
            "rental_project": event["rental_project"],
            "gear_list": event["gear_list"],
            "rental_line": event["rental_line"],
            "event_type": event["event_type"],
            "scope": event.get("scope") or "Line",
            "qty": event["qty"],
            "event_timestamp": event["event_timestamp"],
            "reason": event["reason"],
            "actor": event["actor"],
            "batch_id": event.get("batch_id"),
        }
        if event.get("extended_until"):
            payload["extended_until"] = event["extended_until"]
        if event.get("serial_numbers"):
            payload["serial_numbers"] = event["serial_numbers"]
        doc = frappe.get_doc(payload)
        doc.insert()
        names.append(doc.name)
    return names


def _apply(
    project: str,
    specs: list[dict],
    event_type: str,
    reason: str,
    scope: str,
    roots: list[str],
    extended_until=None,
    serial_numbers: str | None = None,
):
    _require_event_create()
    if not (reason or "").strip():
        frappe.throw("Reason is required")
    gear_lists, lines, events = _snapshot(project)
    lines_by_name = {line["name"]: line for line in lines}
    memory = list(events)
    batch_id = frappe.generate_hash(length=16)
    actor = frappe.session.user
    timestamp = now_datetime()
    planned = []
    allowed_lists = None
    if roots and scope == "Gear List" and len(roots) == 1:
        allowed_lists = set(domain.subtree_names(gear_lists, roots[0]))
    for spec in specs:
        line_name = spec.get("rental_line")
        line = lines_by_name.get(line_name)
        if not line:
            frappe.throw(f"Rental Line {line_name} is not on this project")
        if allowed_lists is not None and line["gear_list"] not in allowed_lists:
            frappe.throw(f"Rental Line {line_name} is outside gear list {roots[0]}")
        try:
            normalised = domain.validate_event(
                line,
                memory,
                {
                    "event_type": event_type,
                    "qty": spec.get("qty"),
                    "reason": reason,
                    "actor": actor,
                    "event_timestamp": timestamp,
                    "extended_until": extended_until,
                    "batch_id": batch_id,
                    "scope": scope,
                    "serial_numbers": spec.get("serial_numbers") or serial_numbers,
                },
            )
        except domain.DomainError as exc:
            _raise_domain(exc)
        memory.append(normalised)
        planned.append(normalised)
    if not planned:
        frappe.throw("Nothing to record. Check issued and on-hire quantities.")
    names = _insert_events(planned)
    if not roots:
        roots = sorted({event["gear_list"] for event in planned})
    changed = refresh_statuses(project, roots)
    return {"batch_id": batch_id, "events": names, "statuses": changed}


def _specs_from_lines(lines):
    specs = []
    for row in _as_list(lines):
        if isinstance(row, str):
            row = frappe.parse_json(row)
        specs.append(
            {
                "rental_line": row.get("rental_line"),
                "qty": row.get("qty"),
                "serial_numbers": row.get("serial_numbers"),
            }
        )
    return specs


def _outstanding_specs(gear_lists, lines, events, root: str):
    allowed = set(domain.subtree_names(gear_lists, root))
    by_line = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            by_line[event["rental_line"]].append(event)
    specs = []
    for line in lines:
        if line["gear_list"] not in allowed:
            continue
        outstanding = domain.qty(domain.qty(line["qty"]) - domain.issued_qty(by_line.get(line["name"], [])))
        if outstanding > 0:
            specs.append({"rental_line": line["name"], "qty": outstanding})
    return specs


def _on_hire_specs(gear_lists, lines, events, root: str):
    allowed = set(domain.subtree_names(gear_lists, root))
    by_line = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            by_line[event["rental_line"]].append(event)
    specs = []
    for line in lines:
        if line["gear_list"] not in allowed or line.get("is_consumable"):
            continue
        returnable = domain.returnable_qty(by_line.get(line["name"], []))
        if returnable > 0:
            specs.append({"rental_line": line["name"], "qty": returnable})
    return specs


@frappe.whitelist()
def issue_gear_list(gear_list: str, reason: str):
    """Issue every still-unissued quantity on this list and its child lists."""
    project = _project_of_list(gear_list)
    gear_lists, lines, events = _snapshot(project)
    try:
        specs = _outstanding_specs(gear_lists, lines, events, gear_list)
    except domain.DomainError as exc:
        _raise_domain(exc)
    return _apply(project, specs, domain.EVENT_ISSUE, reason, "Gear List", [gear_list])


@frappe.whitelist()
def return_gear_list(gear_list: str, reason: str):
    """Return all remaining returnable non-consumable items in this list subtree."""
    project = _project_of_list(gear_list)
    gear_lists, lines, events = _snapshot(project)
    try:
        specs = _on_hire_specs(gear_lists, lines, events, gear_list)
    except domain.DomainError as exc:
        _raise_domain(exc)
    return _apply(project, specs, domain.EVENT_RETURN, reason, "Gear List", [gear_list])


@frappe.whitelist()
def issue_lines(lines, reason: str, gear_list: str | None = None, serial_numbers: str | None = None):
    """Issue explicit quantities. Pass gear_list to keep the action inside that subtree."""
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    return _apply(project, specs, domain.EVENT_ISSUE, reason, scope, roots, serial_numbers=serial_numbers)


@frappe.whitelist()
def partial_return(lines, reason: str, gear_list: str | None = None, serial_numbers: str | None = None):
    """Return part of what is on hire. Sibling lists are not candidates when gear_list is set."""
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    return _apply(project, specs, domain.EVENT_RETURN, reason, scope, roots, serial_numbers=serial_numbers)


@frappe.whitelist()
def record_damage(
    lines,
    reason: str,
    gear_list: str | None = None,
    serial_numbers: str | None = None,
    create_maintenance_ticket: int = 0,
    severity: str = "Major",
    repair_cost: float = 0.0,
    billable_to_customer: int = 0,
):
    """Record a damage incident against explicit lines and optionally open a quarantine ticket."""
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    result = _apply(project, specs, domain.EVENT_DAMAGE, reason, scope, roots, serial_numbers=serial_numbers)
    tickets = []
    if int(create_maintenance_ticket or 0) and frappe.db.exists("DocType", "Gear Maintenance Ticket"):
        for event_name, spec in zip(result["events"], specs):
            line = frappe.db.get_value(
                "Rental Line",
                spec["rental_line"],
                ["item_code", "warehouse", "rental_project"],
                as_dict=True,
            )
            if not line:
                continue
            ticket = frappe.get_doc(
                {
                    "doctype": "Gear Maintenance Ticket",
                    "item_code": line.item_code,
                    "qty": domain.qty(spec.get("qty")),
                    "serial_no": spec.get("serial_numbers") or serial_numbers,
                    "warehouse": line.warehouse,
                    "rental_project": line.rental_project,
                    "rental_event": event_name,
                    "severity": severity or "Major",
                    "quarantined": 1,
                    "status": "Open",
                    "repair_cost": float(repair_cost or 0),
                    "billable_to_customer": int(bool(int(billable_to_customer or 0))),
                    "issue_description": reason,
                }
            )
            ticket.insert(ignore_permissions=True)
            frappe.db.set_value("Rental Event", event_name, "maintenance_ticket", ticket.name, update_modified=False)
            tickets.append(ticket.name)
    result["maintenance_tickets"] = tickets
    return result


@frappe.whitelist()
def record_missing(lines, reason: str, gear_list: str | None = None, serial_numbers: str | None = None):
    """Record missing units from an active hire without mutating the baseline."""
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    return _apply(project, specs, domain.EVENT_MISSING, reason, scope, roots, serial_numbers=serial_numbers)


@frappe.whitelist()
def record_found(lines, reason: str, gear_list: str | None = None, serial_numbers: str | None = None):
    """Record previously missing gear recovered later."""
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    return _apply(project, specs, domain.EVENT_FOUND, reason, scope, roots, serial_numbers=serial_numbers)


@frappe.whitelist()
def extend_gear_list(gear_list: str, extended_until: str, reason: str):
    """Extend every on-hire line in this list and its children. The planned window stays."""
    project = _project_of_list(gear_list)
    gear_lists, lines, events = _snapshot(project)
    try:
        specs = _on_hire_specs(gear_lists, lines, events, gear_list)
    except domain.DomainError as exc:
        _raise_domain(exc)
    return _apply(
        project,
        specs,
        domain.EVENT_EXTEND,
        reason,
        "Gear List",
        [gear_list],
        extended_until=extended_until,
    )


@frappe.whitelist()
def extend_lines(lines, extended_until: str, reason: str, gear_list: str | None = None):
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    return _apply(project, specs, domain.EVENT_EXTEND, reason, scope, roots, extended_until=extended_until)


@frappe.whitelist()
def set_prep_status(gear_list: str, prep_status: str):
    """Update warehouse prep status on one Gear List without touching siblings."""
    valid = {"Pending", "In Prep", "Prepped", "Loaded"}
    if prep_status not in valid:
        frappe.throw(f"Invalid prep status {prep_status!r}. Choose one of: {', '.join(sorted(valid))}")
    if not frappe.db.exists("Gear List", gear_list):
        frappe.throw(f"Gear List {gear_list} was not found")
    frappe.db.set_value("Gear List", gear_list, "prep_status", prep_status)
    return {"gear_list": gear_list, "prep_status": prep_status}


@frappe.whitelist()
def add_kit_to_gear_list(gear_list: str, gear_kit: str, multiplier: float = 1, include_optional: int = 0):
    """Expand a reusable Gear Kit template into Rental Line docs on one Gear List."""
    gl = frappe.db.get_value(
        "Gear List",
        gear_list,
        ["name", "rental_project", "warehouse", "planned_out", "planned_in"],
        as_dict=True,
    )
    if not gl:
        frappe.throw(f"Gear List {gear_list} was not found")
    kit = frappe.get_doc("Gear Kit", gear_kit)
    kit_items = [row.as_dict() for row in kit.items]
    try:
        payloads = domain.expand_kit(
            kit_items,
            multiplier,
            gl,
            include_optional=bool(int(include_optional or 0)),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    primary_line_name = None
    created = []
    # Insert primary items first so accessories can link via parent_rental_line.
    ordered = sorted(payloads, key=lambda p: 0 if p["is_primary"] else 1)
    for item in ordered:
        doc_data = {
            "doctype": "Rental Line",
            "gear_list": item["gear_list"],
            "rental_project": item["rental_project"],
            "kit_source": gear_kit,
            "item_code": item["item_code"],
            "qty": item["qty"],
            "warehouse": item["warehouse"],
            "planned_out": item["planned_out"],
            "planned_in": item["planned_in"],
            "is_consumable": int(item["is_consumable"]),
            "daily_rate": item["daily_rate"],
            "unit_weight_kg": item["unit_weight_kg"],
            "unit_power_watts": item["unit_power_watts"],
            "description": item["description"],
        }
        if not item["is_primary"] and primary_line_name:
            doc_data["parent_rental_line"] = primary_line_name
        line_doc = frappe.get_doc(doc_data)
        line_doc.insert()
        created.append(line_doc.name)
        if item["is_primary"] and primary_line_name is None:
            primary_line_name = line_doc.name

    refresh_logistics(gl.rental_project, [gl.name])
    return {"gear_kit": gear_kit, "created_lines": created}


@frappe.whitelist()
def create_quotation_from_project(rental_project: str):
    """Create a draft ERPNext Quotation grouped from the project's Rental Lines."""
    proj = frappe.get_doc("Rental Project", rental_project)
    gear_lists, lines, _events = _snapshot(rental_project)
    if not lines:
        frappe.throw("Add at least one Rental Line before creating a Quotation")
    lists_by_name = {gl["name"]: gl for gl in gear_lists}
    items = []
    for line in sorted(lines, key=lambda l: (domain.list_path(l["gear_list"], lists_by_name), l.get("item_code") or "")):
        path = domain.list_path(line["gear_list"], lists_by_name)
        charge_days = float(line.get("charge_days") or 1)
        rate = round(float(line.get("daily_rate") or 0) * charge_days, 2)
        items.append(
            {
                "item_code": line["item_code"],
                "item_name": line.get("item_name"),
                "description": f"[{path}] {line.get('item_name') or line['item_code']} ({charge_days:g} charge days)",
                "qty": domain.qty(line["qty"]),
                "rate": rate,
                "discount_percentage": float(line.get("discount_pct") or 0),
                "warehouse": line.get("warehouse") or proj.warehouse,
            }
        )
    quotation = frappe.get_doc(
        {
            "doctype": "Quotation",
            "quotation_to": "Customer",
            "party_name": proj.customer,
            "company": proj.company,
            "currency": proj.currency,
            "transaction_date": nowdate(),
            "items": items,
        }
    )
    quotation.insert()
    frappe.db.set_value("Rental Project", rental_project, "quotation", quotation.name, update_modified=False)
    return {"quotation": quotation.name}


@frappe.whitelist()
def create_sales_invoice_from_project(
    rental_project: str,
    include_extensions: int = 1,
    include_damage_charges: int = 1,
):
    """Create a draft ERPNext Sales Invoice covering hire, extensions, and billable repairs."""
    proj = frappe.get_doc("Rental Project", rental_project)
    summary = project_financial_summary(rental_project)
    items = []
    for row in summary["baseline_rows"]:
        rate = round(row["daily_rate"] * row["charge_days"], 2)
        items.append(
            {
                "item_code": row["item_code"],
                "description": f"Hire: {row['item_name'] or row['item_code']} ({row['charge_days']:g} charge days)",
                "qty": row["qty"],
                "rate": rate,
                "discount_percentage": row["discount_pct"],
            }
        )
    if int(include_extensions or 0):
        for row in summary["extension_rows"]:
            items.append(
                {
                    "item_code": row["item_code"],
                    "description": f"Extension surcharge ({row['extra_charge_days']:g} extra charge days)",
                    "qty": row["extended_qty"],
                    "rate": round(row["daily_rate"] * row["extra_charge_days"], 2),
                }
            )
    if int(include_damage_charges or 0):
        for row in summary["damage_rows"]:
            items.append(
                {
                    "item_code": row["item_code"],
                    "description": f"Damage / repair ({row['ticket']}): {row['description']}",
                    "qty": 1,
                    "rate": row["amount"],
                }
            )
    if not items:
        frappe.throw("No billable lines found on this Rental Project")
    invoice = frappe.get_doc(
        {
            "doctype": "Sales Invoice",
            "customer": proj.customer,
            "company": proj.company,
            "currency": proj.currency,
            "posting_date": nowdate(),
            "items": items,
        }
    )
    invoice.insert()
    frappe.db.set_value("Rental Project", rental_project, "sales_invoice", invoice.name, update_modified=False)
    return {"sales_invoice": invoice.name, "summary": summary}


@frappe.whitelist()
def create_purchase_order_from_sub_hire(sub_hire_order: str):
    """Create a draft ERPNext Purchase Order for a partner sub-hire supplier."""
    sh = frappe.get_doc("Sub Hire Order", sub_hire_order)
    if sh.purchase_order:
        return {"purchase_order": sh.purchase_order, "existing": True}
    days = pricing.hire_days(sh.needed_from, sh.needed_until)
    factor = pricing.charge_factor(days, pricing.PROFILE_3_DAY_WEEK)
    schedule_date = (domain.parse_dt(sh.needed_from).strftime("%Y-%m-%d") if sh.needed_from else nowdate())
    po = frappe.get_doc(
        {
            "doctype": "Purchase Order",
            "supplier": sh.supplier,
            "company": sh.company,
            "transaction_date": nowdate(),
            "schedule_date": schedule_date,
            "items": [
                {
                    "item_code": sh.item_code,
                    "qty": domain.qty(sh.qty),
                    "rate": round(float(sh.supplier_rate or 0) * factor, 2),
                    "schedule_date": schedule_date,
                    "description": f"Sub-hire {sh.name} ({sh.needed_from} to {sh.needed_until})",
                }
            ],
        }
    )
    po.insert()
    frappe.db.set_value("Sub Hire Order", sub_hire_order, "purchase_order", po.name, update_modified=False)
    return {"purchase_order": po.name, "existing": False}


@frappe.whitelist()
def create_stock_transfer_for_gear_list(gear_list: str, target_warehouse: str):
    """Create a draft ERPNext Stock Entry (Material Transfer) for issued non-consumable lines."""
    if not target_warehouse or not frappe.db.exists("Warehouse", target_warehouse):
        frappe.throw("Choose a valid target warehouse (e.g. On-Hire / Transit)")
    project = _project_of_list(gear_list)
    proj_company = frappe.db.get_value("Rental Project", project, "company")
    gear_lists, lines, events = _snapshot(project)
    allowed = set(domain.subtree_names(gear_lists, gear_list))
    by_line = defaultdict(list)
    for ev in events:
        if ev.get("rental_line"):
            by_line[ev["rental_line"]].append(ev)
    items = []
    for line in lines:
        if line["gear_list"] not in allowed or line.get("is_consumable"):
            continue
        on_hire = domain.on_hire_qty(by_line.get(line["name"], []))
        if on_hire <= 0 or not line.get("warehouse") or line["warehouse"] == target_warehouse:
            continue
        items.append(
            {
                "item_code": line["item_code"],
                "qty": on_hire,
                "s_warehouse": line["warehouse"],
                "t_warehouse": target_warehouse,
                "serial_no": line.get("serial_no") or None,
            }
        )
    if not items:
        frappe.throw("No issued non-consumable gear to transfer from this list")
    entry = frappe.get_doc(
        {
            "doctype": "Stock Entry",
            "stock_entry_type": "Material Transfer",
            "company": proj_company,
            "items": items,
        }
    )
    entry.insert()
    return {"stock_entry": entry.name}


def _project_for_specs(specs, gear_list: str | None) -> str:
    if gear_list:
        return _project_of_list(gear_list)
    first = specs[0]["rental_line"]
    project = frappe.db.get_value("Rental Line", first, "rental_project")
    if not project:
        frappe.throw(f"Rental Line {first} was not found")
    return project


@frappe.whitelist()
@frappe.validate_and_sanitize_search_inputs
def rental_line_link_query(doctype, txt, searchfield, start, page_len, filters):
    """Link search limited to a gear list subtree, so a truck dialog cannot pick its sibling."""
    filters = filters or {}
    gear_list = filters.get("gear_list")
    if not gear_list:
        return []
    project = _project_of_list(gear_list)
    gear_lists, _lines, _events = _snapshot(project)
    try:
        names = domain.subtree_names(gear_lists, gear_list)
    except domain.DomainError:
        return []
    return frappe.db.sql(
        """
        select name, item_code, item_name
        from `tabRental Line`
        where gear_list in %(names)s
          and (
            name like %(txt)s
            or item_code like %(txt)s
            or ifnull(item_name, '') like %(txt)s
          )
        order by item_code asc
        limit %(page_len)s offset %(start)s
        """,
        {
            "names": tuple(names),
            "txt": f"%{txt}%",
            "page_len": page_len,
            "start": start,
        },
    )
