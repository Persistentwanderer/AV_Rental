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

from av_rental import assemblies, availability, barcodes, catalog, catalog_products, compliance, domain, holds, pricing, utilization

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
    "assigned_frankenstein_note",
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
    {"label": "Department", "fieldname": "category", "fieldtype": "Data", "width": 155},
    {"label": "Owned Fleet", "fieldname": "owned_qty", "fieldtype": "Float", "width": 105},
    {"label": "Quarantined", "fieldname": "quarantined_qty", "fieldtype": "Float", "width": 105},
    {"label": "Net Fleet", "fieldname": "net_fleet_qty", "fieldtype": "Float", "width": 95},
    {"label": "Sub-Hire Supply", "fieldname": "subhire_qty", "fieldtype": "Float", "width": 115},
    {"label": "Peak Committed", "fieldname": "committed_qty", "fieldtype": "Float", "width": 120},
    {"label": "Available", "fieldname": "available_qty", "fieldtype": "Float", "width": 95},
    {"label": "Shortage", "fieldname": "shortage_qty", "fieldtype": "Float", "width": 95},
    {"label": "Held (1st Hold)", "fieldname": "held_qty", "fieldtype": "Float", "width": 115},
    {"label": "Avail After Holds", "fieldname": "available_after_holds_qty", "fieldtype": "Float", "width": 125},
    {"label": "Active Holds", "fieldname": "active_holds", "fieldtype": "Data", "width": 200},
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
    {"label": "Frankenstein Note", "fieldname": "assigned_frankenstein_note", "fieldtype": "Data", "width": 220},
    {"label": "Planned Out", "fieldname": "planned_out", "fieldtype": "Datetime", "width": 160},
]


def has_app_permission() -> bool:
    return bool(frappe.has_permission("Rental Project", "read"))


def _require_perm(doctype: str, ptype: str = "read", doc: str | None = None):
    if not frappe.has_permission(doctype, ptype, doc):
        frappe.throw(f"Not permitted to {ptype} {doctype}", frappe.PermissionError)


def _require_roles(allowed_roles: set[str], message: str):
    if frappe.session.user == "Administrator":
        return
    user_roles = set(frappe.get_roles(frappe.session.user))
    if not (allowed_roles & user_roles):
        frappe.throw(message, frappe.PermissionError)


def _require_finance_read():
    if frappe.session.user == "Administrator":
        return
    allowed = {"System Manager", "Rental Manager", "Accounts Manager", "Accounts User", "Sales Manager", "Sales User"}
    user_roles = set(frappe.get_roles(frappe.session.user))
    if not (allowed & user_roles) and not frappe.has_permission("Sales Invoice", "read"):
        frappe.throw("Not permitted to view project cashflow figures", frappe.PermissionError)


def _require_event_create():
    _require_perm("Rental Event", "create")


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


def _t_cols(cols: list[dict]) -> list[dict]:
    return [{**c, "label": frappe._(c["label"])} for c in cols]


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
    return {"columns": _t_cols(REPORT_COLUMNS), "rows": rows}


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
        line_match = next((l for l in lines if l["name"] == row.get("rental_line")), None)
        public["assigned_frankenstein_note"] = (
            (line_match.get("assigned_frankenstein_note") or "") if line_match else ""
        )
        rows.append(public)
    return {"columns": _t_cols(PULL_SHEET_COLUMNS), "rows": rows}


def _active_holds_snapshot(item_code: str | None = None, warehouse: str | None = None) -> list[dict]:
    """Load open 1st Holds with their child item rows for availability & conflict checks."""
    if not frappe.db.exists("DocType", "Rental Hold"):
        return []
    hold_filters: dict = {
        "status": ["in", list(holds.OPEN_STATUSES)],
        "hold_priority": holds.PRIORITY_FIRST,
    }
    if warehouse:
        hold_filters["warehouse"] = warehouse
    headers = frappe.get_all(
        "Rental Hold",
        filters=hold_filters,
        fields=["name", "hold_title", "customer", "hold_priority", "status", "hold_start", "hold_end", "expires_at", "warehouse"],
    )
    if not headers:
        return []
    header_names = [h["name"] for h in headers]
    item_filters: dict = {"parent": ["in", header_names], "parenttype": "Rental Hold"}
    if item_code:
        item_filters["item_code"] = item_code
    child_rows = frappe.get_all(
        "Rental Hold Item",
        filters=item_filters,
        fields=["parent", "item_code", "qty"],
    )
    items_by_hold: dict[str, list[dict]] = defaultdict(list)
    for row in child_rows:
        items_by_hold[row["parent"]].append({"item_code": row["item_code"], "qty": row["qty"]})
    results = []
    for header in headers:
        hold_items = items_by_hold.get(header["name"], [])
        if hold_items:
            results.append({**header, "items": hold_items})
    return results


def _availability_context(
    item_code: str | None = None,
    warehouse: str | None = None,
    include_drafts: int = 0,
    include_holds: int = 1,
):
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

    active_holds = (
        _active_holds_snapshot(item_code=item_code, warehouse=warehouse)
        if int(include_holds or 0)
        else []
    )
    return bookings, subhires, dict(quarantined_by_item), active_holds


@frappe.whitelist()
def equipment_availability(
    from_date: str,
    to_date: str,
    item_code: str | None = None,
    warehouse: str | None = None,
    include_drafts: int = 0,
    shortages_only: int = 0,
    include_holds: int = 1,
    category: str | None = None,
    gear_item_type: str | None = None,
    brand: str | None = None,
):
    """Sweep-line fleet availability and shortage report across overlapping hires and 1st Holds."""
    _require_perm("Rental Project", "read")
    bookings, subhires, quarantined_by_item, active_holds = _availability_context(
        item_code=item_code,
        warehouse=warehouse,
        include_drafts=include_drafts,
        include_holds=include_holds,
    )
    as_of = now_datetime()

    item_codes = set()
    if item_code:
        item_codes.add(item_code)
    else:
        item_codes.update(b["item_code"] for b in bookings if b.get("item_code"))
        item_codes.update(s["item_code"] for s in subhires if s.get("item_code"))
        item_codes.update(quarantined_by_item.keys())
        for h in active_holds:
            for row in h.get("items", ()):
                if row.get("item_code"):
                    item_codes.add(row["item_code"])
        if frappe.db.exists("DocType", "Bin"):
            bin_filters = {"warehouse": warehouse} if warehouse else {}
            for row in frappe.get_all("Bin", filters=bin_filters, fields=["item_code", "actual_qty"]):
                if domain.qty(row.get("actual_qty")) > 0:
                    item_codes.add(row["item_code"])

    item_list = []
    category_by_item: dict[str, str] = {}
    if item_codes:
        item_meta = frappe.get_meta("Item")
        item_fields = ["name as item_code", "item_name"]
        if item_meta.has_field("av_gear_category"):
            item_fields.append("av_gear_category")
        if item_meta.has_field("av_gear_item_type"):
            item_fields.append("av_gear_item_type")
        if item_meta.has_field("brand"):
            item_fields.append("brand")
        item_filters: dict = {"name": ["in", sorted(item_codes)]}
        if category and item_meta.has_field("av_gear_category"):
            item_filters["av_gear_category"] = category
        if gear_item_type and item_meta.has_field("av_gear_item_type"):
            item_filters["av_gear_item_type"] = gear_item_type
        if brand and item_meta.has_field("brand"):
            item_filters["brand"] = brand
        fetched = frappe.get_all("Item", filters=item_filters, fields=item_fields)
        for row in fetched:
            item_list.append({"item_code": row["item_code"], "item_name": row.get("item_name")})
            category_by_item[row["item_code"]] = row.get("av_gear_category") or ""
    owned = _stock_by_item([i["item_code"] for i in item_list], warehouse=warehouse)

    try:
        rows = availability.availability_rows(
            item_list,
            owned,
            bookings,
            subhires,
            quarantined_by_item,
            from_date,
            to_date,
            shortages_only=bool(int(shortages_only or 0)),
            holds=active_holds if int(include_holds or 0) else None,
            as_of=as_of,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    for row in rows:
        row["peak_at"] = _stamp_public(row.get("peak_at"))
        row["category"] = category_by_item.get(row["item_code"], "")
    return {"columns": _t_cols(AVAILABILITY_COLUMNS), "rows": rows}


@frappe.whitelist()
def project_availability(rental_project: str, include_drafts: int = 0):
    """Check fleet shortages specifically for one Rental Project's window."""
    _require_perm("Rental Project", "read", rental_project)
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
    if event_type == domain.EVENT_ISSUE and frappe.get_meta("Rental Project").has_field("block_dispatch_on_compliance_fail"):
        if int(frappe.db.get_value("Rental Project", project, "block_dispatch_on_compliance_fail") or 0):
            comp = check_project_compliance(project)
            if not comp["passed"]:
                frappe.throw(
                    "Dispatch blocked by compliance check: " + "; ".join(comp["blocking_issues"]),
                    frappe.ValidationError,
                )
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
    if float(repair_cost or 0) < 0:
        frappe.throw("Repair cost cannot be negative", frappe.ValidationError)
    want_ticket = bool(int(create_maintenance_ticket or 0) and frappe.db.exists("DocType", "Gear Maintenance Ticket"))
    if want_ticket:
        _require_perm("Gear Maintenance Ticket", "create")
    specs = _specs_from_lines(lines)
    project = _project_for_specs(specs, gear_list)
    scope = "Gear List" if gear_list else "Line"
    roots = [gear_list] if gear_list else []
    result = _apply(project, specs, domain.EVENT_DAMAGE, reason, scope, roots, serial_numbers=serial_numbers)
    tickets = []
    if want_ticket:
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
            ticket.insert()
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
    _require_perm("Gear List", "write", gear_list)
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
    _require_perm("Gear List", "read", gear_list)
    _require_perm("Rental Line", "create")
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
    _require_perm("Rental Project", "write", rental_project)
    _require_perm("Quotation", "create")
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
    _require_perm("Rental Project", "write", rental_project)
    _require_perm("Sales Invoice", "create")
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
    waiver_pct = float(proj.get("damage_waiver_pct") or 0)
    if waiver_pct > 0 and items:
        waiver_fee = round(float(summary.get("baseline_total") or 0) * (waiver_pct / 100.0), 2)
        if waiver_fee > 0:
            items.append(
                {
                    "item_code": items[0]["item_code"],
                    "description": f"Loss & Damage Waiver ({waiver_pct:g}%)",
                    "qty": 1,
                    "rate": waiver_fee,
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
    _require_perm("Sub Hire Order", "write", sub_hire_order)
    _require_perm("Purchase Order", "create")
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
    _require_perm("Gear List", "read", gear_list)
    _require_perm("Stock Entry", "create")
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


@frappe.whitelist()
def seed_reference_catalog(seed_products: int = 1, create_items: int = 0):
    """Idempotently seed Gear Item Type, Brand, Item Group, Brand Templates, and Product References."""
    user_roles = set(frappe.get_roles(frappe.session.user))
    if frappe.session.user != "Administrator" and not ({"System Manager", "Rental Manager"} & user_roles):
        frappe.throw("Only System Manager or Rental Manager can seed the reference catalog", frappe.PermissionError)

    counts = {
        "item_types_created": 0,
        "brands_created": 0,
        "brand_templates_created": 0,
        "item_groups_created": 0,
        "product_references_created": 0,
        "items_created": 0,
    }

    if frappe.db.exists("DocType", "Item Group") and not frappe.db.exists("Item Group", "All Item Groups"):
        frappe.get_doc(
            {"doctype": "Item Group", "item_group_name": "All Item Groups", "is_group": 1}
        ).insert(ignore_permissions=True)

    for group_name in (
        "Camera Bodies",
        "Cinema Lenses",
        "Camera Support",
        "Camera Accessories",
        "Drones & Aerial",
        "Video",
        "Audio",
        "Grip & Support",
        "AV Lighting",
        "Catering & Craft",
        "Location & Production",
    ):
        if frappe.db.exists("DocType", "Item Group") and not frappe.db.exists("Item Group", group_name):
            frappe.get_doc(
                {
                    "doctype": "Item Group",
                    "item_group_name": group_name,
                    "parent_item_group": "All Item Groups",
                    "is_group": 0,
                }
            ).insert(ignore_permissions=True)
            counts["item_groups_created"] += 1

    for entry in catalog.GEAR_ITEM_TYPES:
        if frappe.db.exists("Gear Item Type", entry["type_code"]):
            continue
        frappe.get_doc({"doctype": "Gear Item Type", **entry}).insert(ignore_permissions=True)
        counts["item_types_created"] += 1

    for tpl in catalog.GEAR_BRAND_TEMPLATES:
        brand_name = tpl["brand"]
        group_name = tpl.get("default_item_group")
        if group_name and frappe.db.exists("DocType", "Item Group") and not frappe.db.exists("Item Group", group_name):
            frappe.get_doc(
                {
                    "doctype": "Item Group",
                    "item_group_name": group_name,
                    "parent_item_group": "All Item Groups",
                    "is_group": 0,
                }
            ).insert(ignore_permissions=True)
            counts["item_groups_created"] += 1

        if frappe.db.exists("DocType", "Brand") and not frappe.db.exists("Brand", brand_name):
            frappe.get_doc({"doctype": "Brand", "brand": brand_name}).insert(ignore_permissions=True)
            counts["brands_created"] += 1

        if frappe.db.exists("Gear Brand Template", brand_name):
            continue

        frappe.get_doc(
            {
                "doctype": "Gear Brand Template",
                "brand": brand_name,
                "primary_category": tpl["primary_category"],
                "default_item_group": group_name if frappe.db.exists("Item Group", group_name) else None,
                "country": tpl.get("country"),
                "website": tpl.get("website"),
                "notes": tpl.get("notes"),
                "supported_types": [dict(row) for row in tpl["supported_types"]],
            }
        ).insert(ignore_permissions=True)
        counts["brand_templates_created"] += 1

    if int(seed_products or 0) and frappe.db.exists("DocType", "Gear Product Reference"):
        photo_manifest = catalog_products.load_photo_manifest()
        prod_meta = frappe.get_meta("Gear Product Reference")
        has_photo_fields = prod_meta.has_field("photo_status")
        for product in catalog_products.GEAR_PRODUCTS:
            code = product["product_code"]
            photo = catalog_products.photo_metadata(code, manifest=photo_manifest)
            if not frappe.db.exists("Gear Product Reference", code):
                group_name = product.get("default_item_group")
                doc_data = {
                    "doctype": "Gear Product Reference",
                    **{k: v for k, v in product.items() if k != "companions"},
                    "default_item_group": (
                        group_name
                        if group_name and frappe.db.exists("Item Group", group_name)
                        else None
                    ),
                    "companions": [dict(c) for c in product.get("companions", ())],
                }
                if has_photo_fields:
                    doc_data["image"] = photo["image"] or None
                    doc_data["photo_source_url"] = photo["photo_source_url"] or None
                    doc_data["photo_status"] = photo["photo_status"]
                if prod_meta.has_field("is_composite_unit"):
                    asm = catalog_products.assembly_template(code)
                    doc_data["is_composite_unit"] = 1 if asm else 0
                    if asm:
                        doc_data["assembly_components"] = [dict(a) for a in asm]
                frappe.get_doc(doc_data).insert(ignore_permissions=True)
                counts["product_references_created"] += 1
            elif has_photo_fields and photo["image"]:
                existing_img = frappe.db.get_value("Gear Product Reference", code, "image")
                if not existing_img:
                    frappe.db.set_value(
                        "Gear Product Reference",
                        code,
                        {
                            "image": photo["image"],
                            "photo_source_url": photo["photo_source_url"],
                            "photo_status": photo["photo_status"],
                        },
                        update_modified=False,
                    )

            if int(create_items or 0):
                linked = frappe.db.get_value("Gear Product Reference", code, "linked_item")
                if not linked:
                    res = create_item_from_product_reference(code)
                    if not res.get("existing"):
                        counts["items_created"] += 1

    return counts


@frappe.whitelist()
def create_item_from_product_reference(product_code: str, item_group: str | None = None):
    """Create (or link an existing) ERPNext Item from a Gear Product Reference."""
    _require_perm("Item", "create")
    _require_perm("Gear Product Reference", "write", product_code)
    prod = frappe.get_doc("Gear Product Reference", product_code)
    if prod.linked_item and frappe.db.exists("Item", prod.linked_item):
        return {"item_code": prod.linked_item, "item_name": prod.product_name, "existing": True}

    resolved_group = item_group or prod.default_item_group or "All Item Groups"
    if not frappe.db.exists("Item Group", resolved_group):
        resolved_group = "All Item Groups"

    payload = catalog_products.build_erpnext_item_from_product(prod.as_dict(), item_group=resolved_group)
    item_meta = frappe.get_meta("Item")

    if frappe.db.exists("Item", payload["item_code"]):
        item_name = frappe.db.get_value("Item", payload["item_code"], "item_name")
        for cf in (
            "av_gear_item_type",
            "av_product_reference",
            "av_manufacturer_part_no",
            "av_product_url",
            "av_power_watts",
            "av_mount_type",
        ):
            if item_meta.has_field(cf) and payload.get(cf) not in (None, ""):
                frappe.db.set_value("Item", payload["item_code"], cf, payload[cf], update_modified=False)
        if payload.get("image") and item_meta.has_field("image"):
            existing_item_img = frappe.db.get_value("Item", payload["item_code"], "image")
            if not existing_item_img:
                frappe.db.set_value("Item", payload["item_code"], "image", payload["image"], update_modified=False)
        frappe.db.set_value(
            "Gear Product Reference", prod.name, "linked_item", payload["item_code"], update_modified=False
        )
        return {"item_code": payload["item_code"], "item_name": item_name, "existing": True}

    clean_payload = {"doctype": "Item"}
    for key, value in payload.items():
        if key == "doctype":
            continue
        if item_meta.has_field(key):
            clean_payload[key] = value
    doc = frappe.get_doc(clean_payload)
    doc.insert()
    frappe.db.set_value("Gear Product Reference", prod.name, "linked_item", doc.name, update_modified=False)
    return {"item_code": doc.name, "item_name": doc.item_name, "existing": False}


@frappe.whitelist()
def sync_category_products_to_items(category: str):
    """Bulk-create or link ERPNext Items for all Gear Product References in a category."""
    _require_perm("Item", "create")
    if not category:
        frappe.throw("Category is required")
    products = frappe.get_all(
        "Gear Product Reference",
        filters={"category": category},
        fields=["name"],
    )
    created = []
    existing = []
    for row in products:
        res = create_item_from_product_reference(row["name"])
        if res.get("existing"):
            existing.append(res["item_code"])
        else:
            created.append(res["item_code"])
    return {"category": category, "created": created, "existing": existing}


@frappe.whitelist()
def create_kit_from_product_reference(product_code: str, kit_code: str | None = None):
    """Create a Gear Kit from a Gear Product Reference and any linked companion Items."""
    _require_perm("Gear Kit", "create")
    _require_perm("Item", "create")
    prod = frappe.get_doc("Gear Product Reference", product_code)
    primary_res = create_item_from_product_reference(product_code)
    primary_item = primary_res["item_code"]
    code = (kit_code or f"KIT-{prod.product_code}").strip().upper()
    if frappe.db.exists("Gear Kit", code):
        return {"gear_kit": code, "existing": True}

    kit_items = [
        {
            "item_code": primary_item,
            "qty": 1,
            "is_primary": 1,
            "is_consumable": int(bool(prod.is_consumable)),
            "daily_rate": float(prod.daily_rate or 0),
            "unit_weight_kg": float(prod.weight_kg or 0),
            "unit_power_watts": float(prod.power_watts or 0),
            "notes": prod.key_specs or "",
        }
    ]
    seen_items = {primary_item}
    has_type_cf = frappe.get_meta("Item").has_field("av_gear_item_type")
    for comp in prod.companions or []:
        comp_item = None
        if comp.companion_product:
            comp_item = frappe.db.get_value("Gear Product Reference", comp.companion_product, "linked_item")
        if not comp_item and has_type_cf and comp.companion_type:
            comp_item = frappe.db.get_value("Item", {"av_gear_item_type": comp.companion_type}, "name")
        if not comp_item or comp_item in seen_items:
            continue
        seen_items.add(comp_item)
        item_doc = frappe.db.get_value(
            "Item",
            comp_item,
            ["standard_rate", "weight_per_unit"],
            as_dict=True,
        ) or {}
        kit_items.append(
            {
                "item_code": comp_item,
                "qty": domain.qty(comp.qty or 1),
                "is_primary": 0,
                "is_optional": 0 if comp.is_required else 1,
                "daily_rate": float(item_doc.get("standard_rate") or 0),
                "unit_weight_kg": float(item_doc.get("weight_per_unit") or 0),
                "notes": comp.notes or "",
            }
        )

    kit_category = {
        "Camera Bodies": "Camera",
        "Cinema Lenses": "Camera",
        "Camera Rigging & Cages": "Camera",
        "Viewfinders & Eyepieces": "Camera",
        "Camera Support & Movement": "Camera",
        "Camera Control & FIZ": "Camera",
        "Matte Boxes & Filtration": "Camera",
        "Camera Media & Power": "Camera",
        "DIT, Timecode & Comms": "Comms",
        "Drones & Aerial Systems": "Drones",
        "Lighting": "Lighting",
        "Lighting Control & Modifiers": "Grip",
        "Audio": "Audio",
        "Video & Monitoring": "Video",
        "Power & Distribution": "Power & Distro",
        "Grip & Support": "Grip",
        "Catering & Craft Services": "Catering",
        "Location & Production Support": "Location",
    }.get(prod.category, "Lighting")

    kit_doc = frappe.get_doc(
        {
            "doctype": "Gear Kit",
            "kit_code": code,
            "kit_name": f"{prod.product_name} Kit",
            "category": kit_category,
            "default_daily_rate": float(prod.daily_rate or 0),
            "description": f"Generated from product reference {prod.product_code}.",
            "items": kit_items,
        }
    )
    kit_doc.insert()
    return {"gear_kit": kit_doc.name, "existing": False, "item_count": len(kit_items)}


@frappe.whitelist()
def create_item_from_brand_template(
    brand_template: str,
    item_type: str,
    model_name: str,
    item_code: str | None = None,
    item_group: str | None = None,
):
    """Create a real ERPNext Item pre-filled from a Gear Brand Template + Gear Item Type."""
    _require_perm("Item", "create")
    tpl_doc = frappe.get_doc("Gear Brand Template", brand_template)
    matched = None
    for row in tpl_doc.supported_types:
        if row.item_type == item_type:
            matched = row.as_dict()
            break
    if not matched:
        frappe.throw(f"Brand template {brand_template} does not list Gear Item Type {item_type}")

    type_meta = frappe.db.get_value(
        "Gear Item Type",
        item_type,
        [
            "type_code",
            "category",
            "mount_standard",
            "is_consumable",
            "typical_daily_rate",
            "typical_weight_kg",
            "typical_power_watts",
            "typical_replacement_value",
            "description",
        ],
        as_dict=True,
    ) or {}

    resolved_group = item_group or tpl_doc.default_item_group or "All Item Groups"
    if not frappe.db.exists("Item Group", resolved_group):
        resolved_group = "All Item Groups"

    payload = catalog.build_item_payload(
        brand_template={
            "brand": tpl_doc.brand,
            "default_item_group": resolved_group,
        },
        supported_row=matched,
        model_name=model_name,
        item_code=item_code,
        item_type_meta=type_meta,
        item_group=resolved_group,
    )
    if frappe.db.exists("Item", payload["item_code"]):
        frappe.throw(f"Item {payload['item_code']} already exists")

    item_meta = frappe.get_meta("Item")
    clean_payload = {"doctype": "Item"}
    for key, value in payload.items():
        if key == "doctype":
            continue
        if item_meta.has_field(key):
            clean_payload[key] = value
    doc = frappe.get_doc(clean_payload)
    doc.insert()
    return {"item_code": doc.name, "item_name": doc.item_name}


@frappe.whitelist()
def find_substitutes_for_line(rental_line: str):
    """Find alternative Items sharing the same Gear Item Type and check their availability."""
    _require_perm("Rental Line", "read", rental_line)
    line = frappe.db.get_value(
        "Rental Line",
        rental_line,
        ["name", "item_code", "gear_item_type", "qty", "warehouse", "planned_out", "planned_in"],
        as_dict=True,
    )
    if not line:
        frappe.throw(f"Rental Line {rental_line} was not found")

    item_type = line.gear_item_type
    if not item_type and frappe.get_meta("Item").has_field("av_gear_item_type"):
        item_type = frappe.db.get_value("Item", line.item_code, "av_gear_item_type")
    if not item_type:
        frappe.throw(f"Rental Line {rental_line} (and Item {line.item_code}) has no Gear Item Type assigned")

    if not frappe.get_meta("Item").has_field("av_gear_item_type"):
        return {"gear_item_type": item_type, "substitutes": []}

    candidates = frappe.get_all(
        "Item",
        filters={"av_gear_item_type": item_type, "name": ["!=", line.item_code]},
        fields=["name as item_code", "item_name", "brand", "standard_rate"],
    )
    if not candidates:
        return {"gear_item_type": item_type, "substitutes": []}

    events = frappe.get_all(
        "Rental Event",
        filters={"rental_line": line.name},
        fields=EVENT_COLUMNS,
    )
    effective_in = domain.effective_expected_in(line, events)
    avail = equipment_availability(
        _stamp_public(line.planned_out),
        _stamp_public(effective_in),
        warehouse=line.warehouse,
    )
    avail_by_item = {row["item_code"]: row for row in avail["rows"]}
    results = []
    for cand in candidates:
        stats = avail_by_item.get(cand["item_code"], {})
        results.append(
            {
                "item_code": cand["item_code"],
                "item_name": cand["item_name"],
                "brand": cand.get("brand") or "",
                "daily_rate": float(cand.get("standard_rate") or 0),
                "owned_qty": stats.get("owned_qty", 0.0),
                "available_qty": stats.get("available_qty", 0.0),
            }
        )
    results.sort(key=lambda r: (-r["available_qty"], r["item_code"]))
    return {"gear_item_type": item_type, "substitutes": results}


@frappe.whitelist()
def missing_product_photos(category: str | None = None):
    """List Gear Product Reference records still awaiting genuine manufacturer photos."""
    _require_perm("Gear Product Reference", "read")
    filters: dict = {"photo_status": catalog_products.PHOTO_STATUS_TODO}
    if category:
        filters["category"] = category
    rows = frappe.get_all(
        "Gear Product Reference",
        filters=filters,
        fields=["product_code", "product_name", "brand", "category", "manufacturer_part_no", "product_url"],
        order_by="category asc, product_code asc",
    )
    return {"count": len(rows), "items": rows}


@frappe.whitelist()
def check_hold_conflicts(
    hold_start: str,
    hold_end: str,
    items,
    warehouse: str | None = None,
    ignore_hold_name: str | None = None,
):
    """Check fleet availability & active 1st Holds before creating or confirming a Rental Hold."""
    _require_perm("Rental Hold", "read")
    specs = _as_list(items)
    parsed_items = []
    for row in specs:
        if isinstance(row, str):
            row = frappe.parse_json(row)
        parsed_items.append({"item_code": row.get("item_code"), "qty": row.get("qty")})

    bookings, subhires, quarantined_by_item, active_holds = _availability_context(
        warehouse=warehouse,
        include_drafts=0,
        include_holds=1,
    )
    item_codes = sorted({row["item_code"] for row in parsed_items if row.get("item_code")})
    owned = _stock_by_item(item_codes, warehouse=warehouse)

    try:
        report = holds.assess_hold_request(
            parsed_items,
            owned,
            bookings,
            active_holds,
            subhires,
            quarantined_by_item,
            hold_start,
            hold_end,
            as_of=now_datetime(),
            ignore_hold_name=ignore_hold_name,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    report["window_start"] = _stamp_public(report["window_start"])
    report["window_end"] = _stamp_public(report["window_end"])
    for item in report["items"]:
        for ch in item["challengeable_holds"]:
            ch["expires_at"] = _stamp_public(ch.get("expires_at"))
            ch["start"] = _stamp_public(ch.get("start"))
            ch["end"] = _stamp_public(ch.get("end"))
    return report


@frappe.whitelist()
def create_rental_hold(
    hold_title: str,
    customer: str,
    hold_start: str,
    hold_end: str,
    items,
    hold_priority: str = holds.PRIORITY_FIRST,
    expires_in_hours: float = holds.DEFAULT_HOLD_HOURS,
    warehouse: str | None = None,
    company: str | None = None,
    pricing_profile: str = pricing.PROFILE_3_DAY_WEEK,
    venue_name: str = "",
    site_contact: str = "",
    notes: str = "",
):
    """Create a temporary Rental Hold (pencil) for requested gear items."""
    _require_perm("Rental Hold", "create")
    hours = float(expires_in_hours or holds.DEFAULT_HOLD_HOURS)
    if hours <= 0 or hours > 8760:
        frappe.throw("expires_in_hours must be between 0 and 8760", frappe.ValidationError)
    if not company:
        company = frappe.defaults.get_user_default("Company") or frappe.db.get_value("Company", {}, "name")
    if not company:
        frappe.throw("Company is required to create a Rental Hold")
    specs = _as_list(items)
    hold_items = []
    for row in specs:
        if isinstance(row, str):
            row = frappe.parse_json(row)
        hold_items.append(
            {
                "item_code": row.get("item_code"),
                "qty": domain.qty(row.get("qty")),
                "gear_item_type": row.get("gear_item_type"),
                "daily_rate": float(row.get("daily_rate") or 0),
                "notes": row.get("notes") or "",
            }
        )
    expires_at = holds.default_expiry(now_datetime(), float(expires_in_hours or holds.DEFAULT_HOLD_HOURS))
    doc = frappe.get_doc(
        {
            "doctype": "Rental Hold",
            "hold_title": hold_title,
            "customer": customer,
            "company": company,
            "hold_priority": hold_priority or holds.PRIORITY_FIRST,
            "status": holds.STATUS_ACTIVE,
            "hold_start": hold_start,
            "hold_end": hold_end,
            "expires_at": expires_at,
            "warehouse": warehouse,
            "pricing_profile": pricing_profile,
            "venue_name": venue_name,
            "site_contact": site_contact,
            "notes": notes,
            "items": hold_items,
        }
    )
    doc.insert()
    return {
        "rental_hold": doc.name,
        "status": doc.status,
        "hold_priority": doc.hold_priority,
        "expires_at": _stamp_public(doc.expires_at),
    }


@frappe.whitelist()
def challenge_hold(
    rental_hold: str,
    challenger_customer: str,
    challenge_hours: float = holds.DEFAULT_CHALLENGE_HOURS,
    reason: str = "",
):
    """Challenge an active 1st Hold, tightening its expiry to the challenge window."""
    _require_perm("Rental Hold", "write", rental_hold)
    hours = float(challenge_hours or holds.DEFAULT_CHALLENGE_HOURS)
    if hours <= 0 or hours > 720:
        frappe.throw("challenge_hours must be between 0 and 720", frappe.ValidationError)
    doc = frappe.get_doc("Rental Hold", rental_hold)
    try:
        plan = holds.challenge_plan(
            doc.as_dict(),
            challenger_customer,
            now_datetime(),
            challenge_hours=float(challenge_hours or holds.DEFAULT_CHALLENGE_HOURS),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    doc.status = plan["status"]
    doc.challenged_by = plan["challenged_by"]
    doc.challenged_at = plan["challenged_at"]
    doc.challenge_hours = plan["challenge_hours"]
    doc.expires_at = plan["expires_at"]
    note_line = (
        f"[{_stamp_public(plan['challenged_at'])}] Challenged by {plan['challenged_by']} "
        f"({plan['challenge_hours']:g}h window, expires {_stamp_public(plan['expires_at'])})"
    )
    if (reason or "").strip():
        note_line += f": {reason.strip()}"
    doc.notes = f"{doc.notes}\n{note_line}".strip() if doc.notes else note_line
    doc.save()
    return {
        "rental_hold": doc.name,
        "status": doc.status,
        "challenged_by": doc.challenged_by,
        "expires_at": _stamp_public(doc.expires_at),
    }


@frappe.whitelist()
def extend_hold(rental_hold: str, new_expires_at: str, reason: str = ""):
    """Extend the expiry timestamp of an Active or Challenged Rental Hold."""
    _require_perm("Rental Hold", "write", rental_hold)
    doc = frappe.get_doc("Rental Hold", rental_hold)
    if doc.status not in holds.OPEN_STATUSES:
        frappe.throw(f"Cannot extend a hold with status {doc.status!r}")
    new_exp = domain.parse_dt(new_expires_at)
    now_dt = now_datetime()
    if new_exp is None or new_exp <= now_dt:
        frappe.throw("New expiry datetime must be in the future")
    doc.expires_at = new_exp
    note_line = f"[{_stamp_public(now_dt)}] Extended expiry to {_stamp_public(new_exp)}"
    if (reason or "").strip():
        note_line += f": {reason.strip()}"
    doc.notes = f"{doc.notes}\n{note_line}".strip() if doc.notes else note_line
    doc.save()
    return {"rental_hold": doc.name, "expires_at": _stamp_public(doc.expires_at)}


@frappe.whitelist()
def release_hold(rental_hold: str, reason: str = ""):
    """Release an Active or Challenged Rental Hold back into available fleet stock."""
    _require_perm("Rental Hold", "write", rental_hold)
    doc = frappe.get_doc("Rental Hold", rental_hold)
    if doc.status not in holds.OPEN_STATUSES:
        frappe.throw(f"Cannot release a hold with status {doc.status!r}")
    doc.status = holds.STATUS_RELEASED
    note_line = f"[{_stamp_public(now_datetime())}] Released"
    if (reason or "").strip():
        note_line += f": {reason.strip()}"
    doc.notes = f"{doc.notes}\n{note_line}".strip() if doc.notes else note_line
    doc.save()
    return {"rental_hold": doc.name, "status": doc.status}


@frappe.whitelist()
def convert_hold_to_project(rental_hold: str, list_name: str = "Main Package"):
    """Convert an Active/Challenged Rental Hold into a confirmed Rental Project, Gear List, and Lines."""
    _require_perm("Rental Hold", "write", rental_hold)
    _require_perm("Rental Project", "create")
    hold = frappe.get_doc("Rental Hold", rental_hold)
    if hold.converted_project:
        return {
            "rental_hold": hold.name,
            "rental_project": hold.converted_project,
            "existing": True,
        }
    if hold.status not in holds.OPEN_STATUSES:
        frappe.throw(f"Cannot convert a hold with status {hold.status!r}")

    project = frappe.get_doc(
        {
            "doctype": "Rental Project",
            "project_title": hold.hold_title,
            "customer": hold.customer,
            "company": hold.company,
            "project_status": "Confirmed",
            "planned_start": hold.hold_start,
            "planned_end": hold.hold_end,
            "warehouse": hold.warehouse,
            "pricing_profile": hold.pricing_profile or pricing.PROFILE_3_DAY_WEEK,
            "venue_name": hold.venue_name,
            "site_contact": hold.site_contact,
            "account_manager": hold.get("account_manager"),
            "client_po_number": hold.get("client_po_number"),
            "production_reference": hold.get("production_reference"),
            "primary_client_contact": hold.get("primary_client_contact"),
            "primary_client_phone": hold.get("primary_client_phone"),
            "notes": f"Converted from Rental Hold {hold.name}.\n{hold.notes or ''}".strip(),
        }
    )
    project.insert()

    gear_list = frappe.get_doc(
        {
            "doctype": "Gear List",
            "list_name": (list_name or "Main Package").strip(),
            "rental_project": project.name,
            "list_type": "Package",
            "is_group": 0,
            "planned_out": hold.hold_start,
            "planned_in": hold.hold_end,
            "warehouse": hold.warehouse,
        }
    )
    gear_list.insert()

    created_lines = []
    for row in hold.items:
        line_doc = frappe.get_doc(
            {
                "doctype": "Rental Line",
                "gear_list": gear_list.name,
                "rental_project": project.name,
                "item_code": row.item_code,
                "qty": domain.qty(row.qty),
                "gear_item_type": row.gear_item_type,
                "daily_rate": float(row.daily_rate or 0),
                "warehouse": hold.warehouse,
                "planned_out": hold.hold_start,
                "planned_in": hold.hold_end,
                "description": row.notes or "",
            }
        )
        line_doc.insert()
        created_lines.append(line_doc.name)

    refresh_logistics(project.name, [gear_list.name])
    hold.status = holds.STATUS_CONVERTED
    hold.converted_project = project.name
    note_line = f"[{_stamp_public(now_datetime())}] Converted to Rental Project {project.name}"
    hold.notes = f"{hold.notes}\n{note_line}".strip() if hold.notes else note_line
    hold.save()
    return {
        "rental_hold": hold.name,
        "rental_project": project.name,
        "gear_list": gear_list.name,
        "lines": created_lines,
        "existing": False,
    }


@frappe.whitelist()
def create_hold_from_product_reference(
    product_code: str,
    customer: str,
    hold_start: str,
    hold_end: str,
    qty: float = 1,
    hold_priority: str = holds.PRIORITY_FIRST,
    expires_in_hours: float = holds.DEFAULT_HOLD_HOURS,
    hold_title: str | None = None,
    warehouse: str | None = None,
    company: str | None = None,
    notes: str = "",
):
    """Ensure the product reference has a linked Item and place a temporary Rental Hold."""
    _require_perm("Rental Hold", "create")
    prod = frappe.get_doc("Gear Product Reference", product_code)
    item_res = create_item_from_product_reference(product_code)
    item_code = item_res["item_code"]
    title = (hold_title or f"{customer} — {prod.product_name}").strip()
    return create_rental_hold(
        hold_title=title,
        customer=customer,
        hold_start=hold_start,
        hold_end=hold_end,
        items=[
            {
                "item_code": item_code,
                "qty": domain.qty(qty),
                "gear_item_type": prod.item_type,
                "daily_rate": float(prod.daily_rate or 0),
                "notes": prod.key_specs or "",
            }
        ],
        hold_priority=hold_priority,
        expires_in_hours=expires_in_hours,
        warehouse=warehouse,
        company=company,
        notes=notes,
    )


@frappe.whitelist()
def expire_stale_holds(as_of: str | None = None):
    """Mark overdue Active/Challenged Rental Holds as Expired (scheduled hourly)."""
    if not getattr(frappe.flags, "in_scheduler", False):
        _require_roles({"System Manager", "Rental Manager"}, "Only System Manager or Rental Manager can expire stale holds")
    if not frappe.db.exists("DocType", "Rental Hold"):
        return {"expired": [], "count": 0}
    ref = domain.parse_dt(as_of) if as_of else now_datetime()
    open_holds = frappe.get_all(
        "Rental Hold",
        filters={"status": ["in", list(holds.OPEN_STATUSES)]},
        fields=["name", "status", "expires_at"],
    )
    stale = holds.find_expired_holds(open_holds, ref)
    expired_names = []
    for item in stale:
        frappe.db.set_value("Rental Hold", item["name"], "status", holds.STATUS_EXPIRED, update_modified=True)
        expired_names.append(item["name"])
    return {"expired": expired_names, "count": len(expired_names)}


def _unit_dict(unit_doc) -> dict:
    return {
        "unit_code": unit_doc.unit_code,
        "item_code": unit_doc.item_code,
        "serial_no": unit_doc.serial_no,
        "unit_barcode": unit_doc.unit_barcode,
        "status": unit_doc.status,
        "components": [row.as_dict() for row in (unit_doc.components or [])],
    }


def _required_roles_for_item(item_code: str) -> list[dict]:
    if not item_code:
        return []
    prod_ref = None
    if frappe.get_meta("Item").has_field("av_product_reference"):
        prod_ref = frappe.db.get_value("Item", item_code, "av_product_reference")
    code = prod_ref or item_code
    if code and frappe.db.exists("Gear Product Reference", code):
        rows = frappe.get_all(
            "Gear Product Assembly",
            filters={"parent": code, "parenttype": "Gear Product Reference"},
            fields=["role_code", "component_role", "qty", "is_critical", "is_serialized", "notes"],
            order_by="idx asc",
        )
        if rows:
            return rows
    return catalog_products.assembly_template(code)


@frappe.whitelist()
def create_rental_unit_from_item(
    item_code: str,
    serial_no: str,
    unit_code: str | None = None,
    warehouse: str | None = None,
):
    """Create a serialized Rental Unit with auto-populated hidden sub-components and barcodes."""
    _require_perm("Rental Unit", "create")
    clean_serial = (serial_no or "").strip().upper()
    if not clean_serial:
        frappe.throw("Serial No is required")
    code = (unit_code or clean_serial).strip().upper()
    if frappe.db.exists("Rental Unit", code):
        return {"unit_code": code, "existing": True}
    doc = frappe.get_doc(
        {
            "doctype": "Rental Unit",
            "unit_code": code,
            "item_code": item_code,
            "serial_no": clean_serial,
            "warehouse": warehouse,
        }
    )
    doc.insert()
    return {
        "unit_code": doc.name,
        "unit_barcode": doc.unit_barcode,
        "component_count": len(doc.components or []),
        "existing": False,
    }


@frappe.whitelist()
def frankenstein_candidates(item_code: str):
    """Detect whether broken Rental Units of item_code can be combined into working Frankenstein kits."""
    _require_perm("Rental Unit", "read")
    if not frappe.db.exists("DocType", "Rental Unit"):
        return {"can_assemble": False, "recoverable_units": 0, "plans": [], "leftover_faulty": []}
    names = frappe.get_all("Rental Unit", filters={"item_code": item_code}, pluck="name")
    units = [_unit_dict(frappe.get_doc("Rental Unit", name)) for name in names]
    roles = _required_roles_for_item(item_code)
    result = assemblies.find_frankenstein_candidates(units, required_roles=roles or None)
    result["total_units"] = len(units)
    result["quarantined_before"] = assemblies.effective_quarantined_units(units, required_roles=roles or None)
    return result


@frappe.whitelist()
def assemble_frankenstein_unit(host_unit: str, donor_units):
    """Combine working sub-components from broken units into one Ready Frankenstein kit."""
    _require_perm("Rental Unit", "write", host_unit)
    donors_list = [donor_units] if isinstance(donor_units, str) and not donor_units.startswith("[") else _as_list(donor_units)
    host_doc = frappe.get_doc("Rental Unit", host_unit)
    donor_docs = [frappe.get_doc("Rental Unit", name) for name in donors_list if name != host_doc.name]
    roles = _required_roles_for_item(host_doc.item_code)
    try:
        plan = assemblies.build_frankenstein_plan(
            _unit_dict(host_doc),
            [_unit_dict(d) for d in donor_docs],
            required_roles=roles or None,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    def _apply_components(doc, rows):
        doc.set("components", [])
        for r in rows:
            doc.append(
                "components",
                {
                    "role_code": r["role_code"],
                    "component_role": r["component_role"],
                    "component_serial_no": r["component_serial_no"],
                    "component_barcode": r.get("component_barcode") or "",
                    "home_unit": r.get("home_unit") or doc.unit_code,
                    "condition": r.get("condition") or assemblies.COMP_OPERATIONAL,
                    "is_critical": int(r.get("is_critical", 1)),
                    "maintenance_ticket": r.get("maintenance_ticket"),
                    "notes": r.get("notes") or "",
                },
            )

    _apply_components(host_doc, plan["host_unit"]["components"])
    host_doc.notes = (
        f"{host_doc.notes or ''}\n[{_stamp_public(now_datetime())}] {plan['provenance_summary']}".strip()
    )
    host_doc.save()

    updated_by_code = {u["unit_code"]: u for u in plan["donor_units"]}
    for ddoc in donor_docs:
        ud = updated_by_code.get(ddoc.unit_code)
        if not ud:
            continue
        _apply_components(ddoc, ud["components"])
        ddoc.status = ud["status"]
        ddoc.save()

    return {
        "host_unit": host_doc.name,
        "status": host_doc.status,
        "is_frankenstein": bool(host_doc.is_frankenstein),
        "provenance_summary": host_doc.frankenstein_summary,
        "transfers": plan["transfers"],
        "parked_faulty": plan["parked_faulty"],
    }


@frappe.whitelist()
def restore_frankenstein_unit(frankenstein_unit: str):
    """Return every borrowed sub-component back to its home_unit once replacements are repaired."""
    _require_perm("Rental Unit", "write", frankenstein_unit)
    host_doc = frappe.get_doc("Rental Unit", frankenstein_unit)
    home_names = sorted(
        {
            row.home_unit
            for row in (host_doc.components or [])
            if row.home_unit and row.home_unit != host_doc.unit_code and frappe.db.exists("Rental Unit", row.home_unit)
        }
    )
    home_docs = [frappe.get_doc("Rental Unit", name) for name in home_names]
    roles = _required_roles_for_item(host_doc.item_code)
    plan = assemblies.build_restore_plan(
        _unit_dict(host_doc),
        [_unit_dict(d) for d in home_docs],
        required_roles=roles or None,
    )

    all_docs = {host_doc.unit_code: host_doc, **{d.unit_code: d for d in home_docs}}
    for code, doc in all_docs.items():
        ud = plan["units"].get(code)
        if not ud:
            continue
        doc.set("components", [])
        for r in ud["components"]:
            doc.append(
                "components",
                {
                    "role_code": r["role_code"],
                    "component_role": r["component_role"],
                    "component_serial_no": r["component_serial_no"],
                    "component_barcode": r.get("component_barcode") or "",
                    "home_unit": r.get("home_unit") or code,
                    "condition": r.get("condition") or assemblies.COMP_OPERATIONAL,
                    "is_critical": int(r.get("is_critical", 1)),
                    "maintenance_ticket": r.get("maintenance_ticket"),
                    "notes": r.get("notes") or "",
                },
            )
        doc.save()
    return {
        "returned_components": plan["returned_components"],
        "statuses": {code: doc.status for code, doc in all_docs.items()},
    }


@frappe.whitelist()
def backfill_barcodes():
    """Populate deterministic Code128 barcodes for any Items, Serial Nos, Rental Units, or Gear Lists missing one."""
    _require_roles({"System Manager", "Rental Manager"}, "Only System Manager or Rental Manager can backfill barcodes")
    counts = {"items": 0, "serials": 0, "rental_units": 0, "gear_lists": 0}
    if frappe.db.exists("DocType", "Item"):
        for code in frappe.get_all("Item", pluck="name"):
            if not frappe.db.exists("Item Barcode", {"parent": code, "parenttype": "Item"}):
                doc = frappe.get_doc("Item", code)
                doc.append(
                    "barcodes",
                    {"barcode": barcodes.generate_item_barcode(code), "barcode_type": "Code128"},
                )
                doc.save(ignore_permissions=True)
                counts["items"] += 1
    if frappe.db.exists("DocType", "Serial No") and frappe.get_meta("Serial No").has_field("av_barcode"):
        for serial in frappe.get_all("Serial No", filters={"av_barcode": ["in", ["", None]]}, pluck="name"):
            frappe.db.set_value(
                "Serial No", serial, "av_barcode", barcodes.generate_serial_barcode(serial), update_modified=False
            )
            counts["serials"] += 1
    if frappe.db.exists("DocType", "Rental Unit"):
        for uname in frappe.get_all("Rental Unit", pluck="name"):
            doc = frappe.get_doc("Rental Unit", uname)
            dirty = False
            if not doc.unit_barcode:
                doc.unit_barcode = barcodes.generate_serial_barcode(doc.serial_no or doc.unit_code)
                dirty = True
            for idx, row in enumerate(doc.components or [], start=1):
                if not row.component_barcode:
                    row.component_barcode = barcodes.generate_component_barcode(
                        doc.serial_no or doc.unit_code, row.role_code, index=idx
                    )
                    dirty = True
            if dirty:
                doc.save(ignore_permissions=True)
                counts["rental_units"] += 1
    if frappe.db.exists("DocType", "Gear List"):
        for gl_name in frappe.get_all("Gear List", filters={"list_barcode": ["in", ["", None]]}, pluck="name"):
            frappe.db.set_value(
                "Gear List", gl_name, "list_barcode", barcodes.generate_list_barcode(gl_name), update_modified=False
            )
            counts["gear_lists"] += 1
    return counts


@frappe.whitelist()
def resolve_scan(code: str, gear_list: str | None = None):
    """Resolve a scanned QR/Barcode (unit, component, serial, item barcode, or SKU) against a Gear List."""
    if not (frappe.has_permission("Rental Event", "read") or frappe.has_permission("Gear List", "read")):
        frappe.throw("Not permitted to scan rental inventory", frappe.PermissionError)
    parsed = barcodes.parse_scan_code(code)
    raw = parsed["raw"]
    if not raw:
        frappe.throw("Scan value is empty")
    if parsed["checksum_valid"] is False:
        return {"ok": False, "error": f"Checksum failed for barcode {raw}", "parsed": parsed}

    resolved_item = None
    resolved_serial = None
    unit_info = None
    warning = None

    if frappe.db.exists("DocType", "Rental Unit"):
        unit_name = frappe.db.get_value("Rental Unit", {"unit_barcode": raw}, "name")
        if not unit_name and frappe.db.exists("Rental Unit", raw):
            unit_name = raw
        if not unit_name:
            unit_name = frappe.db.get_value("Rental Unit", {"serial_no": raw}, "name")
        if unit_name:
            udoc = frappe.get_doc("Rental Unit", unit_name)
            resolved_item = udoc.item_code
            resolved_serial = udoc.serial_no
            unit_info = {
                "unit_code": udoc.unit_code,
                "status": udoc.status,
                "is_frankenstein": bool(udoc.is_frankenstein),
                "frankenstein_summary": udoc.frankenstein_summary or "",
            }
            if udoc.status != assemblies.UNIT_STATUS_READY:
                warning = f"Unit {udoc.unit_code} is {udoc.status} — not Ready for hire!"
            elif udoc.is_frankenstein:
                warning = udoc.frankenstein_summary

    if not resolved_item and frappe.db.exists("DocType", "Rental Unit Component"):
        comp = frappe.db.get_value(
            "Rental Unit Component",
            {"component_barcode": raw},
            ["parent", "component_role", "component_serial_no", "condition", "home_unit"],
            as_dict=True,
        )
        if comp:
            udoc = frappe.get_doc("Rental Unit", comp["parent"])
            resolved_item = udoc.item_code
            resolved_serial = comp["component_serial_no"]
            unit_info = {
                "unit_code": udoc.unit_code,
                "status": udoc.status,
                "is_frankenstein": bool(udoc.is_frankenstein),
                "frankenstein_summary": udoc.frankenstein_summary or "",
                "scanned_component": comp,
            }
            if comp["condition"] != assemblies.COMP_OPERATIONAL:
                warning = f"Component {comp['component_serial_no']} ({comp['component_role']}) is {comp['condition']}!"
            elif udoc.is_frankenstein:
                warning = udoc.frankenstein_summary

    if not resolved_item and frappe.db.exists("DocType", "Serial No"):
        sn = None
        if frappe.get_meta("Serial No").has_field("av_barcode"):
            sn = frappe.db.get_value("Serial No", {"av_barcode": raw}, ["name", "item_code"], as_dict=True)
        if not sn and frappe.db.exists("Serial No", raw):
            sn = frappe.db.get_value("Serial No", raw, ["name", "item_code"], as_dict=True)
        if sn:
            resolved_item = sn["item_code"]
            resolved_serial = sn["name"]

    if not resolved_item and frappe.db.exists("DocType", "Item Barcode"):
        ib_item = frappe.db.get_value("Item Barcode", {"barcode": raw}, "parent")
        if ib_item:
            resolved_item = ib_item

    if not resolved_item and frappe.db.exists("Item", raw):
        resolved_item = raw

    if not resolved_item:
        return {"ok": False, "error": f"No Item, Serial, or Rental Unit matched {raw!r}", "parsed": parsed}

    item_name = frappe.db.get_value("Item", resolved_item, "item_name") or resolved_item
    line_match = None
    if gear_list:
        project = _project_of_list(gear_list)
        gear_lists, lines, events = _snapshot(project)
        allowed = set(domain.subtree_names(gear_lists, gear_list))
        by_line: dict[str, list] = defaultdict(list)
        for ev in events:
            if ev.get("rental_line"):
                by_line[ev["rental_line"]].append(ev)
        candidates = [l for l in lines if l["gear_list"] in allowed and l["item_code"] == resolved_item]
        if not candidates:
            return {
                "ok": False,
                "error": f"{resolved_item} is NOT on Gear List {gear_list} (wrong list/truck scan)",
                "item_code": resolved_item,
                "item_name": item_name,
                "serial_no": resolved_serial,
                "unit": unit_info,
            }
        line = candidates[0]
        levs = by_line.get(line["name"], [])
        planned = domain.qty(line["qty"])
        issued = domain.issued_qty(levs)
        on_hire = domain.on_hire_qty(levs)
        line_match = {
            "rental_line": line["name"],
            "gear_list": line["gear_list"],
            "planned_qty": planned,
            "issued_qty": issued,
            "on_hire_qty": on_hire,
            "remaining_to_issue": max(0.0, domain.qty(planned - issued)),
            "remaining_to_return": max(0.0, domain.qty(domain.returnable_qty(levs))),
        }

    return {
        "ok": True,
        "item_code": resolved_item,
        "item_name": item_name,
        "serial_no": resolved_serial,
        "unit": unit_info,
        "line": line_match,
        "warning": warning,
        "parsed": parsed,
    }


@frappe.whitelist()
def commit_scan_batch(gear_list: str, mode: str, scans, reason: str = ""):
    """Commit a worker scan checkout/check-in batch as immutable Rental Events."""
    _require_event_create()
    _require_perm("Gear List", "read", gear_list)
    entries = _as_list(scans)
    grouped_qty: dict[str, float] = defaultdict(float)
    grouped_serials: dict[str, list[str]] = defaultdict(list)
    frankenstein_notes: dict[str, list[str]] = defaultdict(list)

    for row in entries:
        if isinstance(row, str):
            row = frappe.parse_json(row)
        line_name = row.get("rental_line")
        qty = domain.qty(row.get("qty") or 1)
        if not line_name or qty <= 0:
            continue
        grouped_qty[line_name] += qty
        if row.get("serial_no"):
            grouped_serials[line_name].append(str(row["serial_no"]).strip())
        if row.get("frankenstein_summary"):
            frankenstein_notes[line_name].append(str(row["frankenstein_summary"]).strip())

    specs = [
        {
            "rental_line": line_name,
            "qty": qty,
            "serial_numbers": ", ".join(sorted(set(grouped_serials[line_name]))),
        }
        for line_name, qty in grouped_qty.items()
    ]
    if not specs:
        frappe.throw("No scanned items to commit")

    action_reason = (reason or f"Scanner batch ({mode})").strip()
    if mode == "issue":
        res = issue_lines(specs, action_reason, gear_list=gear_list)
    elif mode == "return":
        res = partial_return(specs, action_reason, gear_list=gear_list)
    elif mode == "found":
        res = record_found(specs, action_reason, gear_list=gear_list)
    elif mode == "missing":
        res = record_missing(specs, action_reason, gear_list=gear_list)
    else:
        frappe.throw(f"Unsupported scan mode: {mode!r}")

    for line_name, notes in frankenstein_notes.items():
        if notes and frappe.get_meta("Rental Line").has_field("assigned_frankenstein_note"):
            merged = " | ".join(sorted(set(notes)))
            frappe.db.set_value(
                "Rental Line", line_name, "assigned_frankenstein_note", merged, update_modified=False
            )
    return res


@frappe.whitelist()
def get_barcode_labels(doctype: str, name: str):
    """Return printable Code 128B SVG labels for a Gear List, Rental Unit, or Item."""
    if doctype not in {"Rental Unit", "Gear List", "Item"}:
        frappe.throw(f"Unsupported label doctype: {doctype!r}")
    _require_perm(doctype, "read", name)
    labels = []
    if doctype == "Rental Unit":
        doc = frappe.get_doc("Rental Unit", name)
        ub = doc.unit_barcode or barcodes.generate_serial_barcode(doc.serial_no or doc.unit_code)
        labels.append(
            {
                "label": f"{doc.unit_code} (UNIT)",
                "sublabel": doc.item_name or doc.item_code,
                "code": ub,
                "svg": barcodes.render_code128_svg(ub, caption=doc.unit_code, subcaption=doc.item_name or doc.item_code),
            }
        )
        for row in doc.components or []:
            cb = row.component_barcode or barcodes.generate_component_barcode(doc.serial_no, row.role_code)
            sub = f"{row.component_role} | Home: {row.home_unit or doc.unit_code}"
            labels.append(
                {
                    "label": row.component_serial_no,
                    "sublabel": sub,
                    "code": cb,
                    "svg": barcodes.render_code128_svg(cb, caption=row.component_serial_no, subcaption=sub),
                }
            )
    elif doctype == "Gear List":
        gl = frappe.get_doc("Gear List", name)
        lb = gl.list_barcode or barcodes.generate_list_barcode(gl.name)
        labels.append(
            {
                "label": gl.list_name,
                "sublabel": f"{gl.list_type} | {gl.rental_project}",
                "code": lb,
                "svg": barcodes.render_code128_svg(lb, caption=gl.list_name, subcaption=f"{gl.list_type} ({gl.name})"),
            }
        )
        for line in frappe.get_all(
            "Rental Line",
            filters={"gear_list": gl.name},
            fields=["item_code", "item_name", "qty"],
        ):
            ib = barcodes.generate_item_barcode(line["item_code"])
            sub = f"{line['item_name'] or line['item_code']} (x{domain.qty(line['qty']):g})"
            labels.append(
                {
                    "label": line["item_code"],
                    "sublabel": sub,
                    "code": ib,
                    "svg": barcodes.render_code128_svg(ib, caption=line["item_code"], subcaption=sub),
                }
            )
    elif doctype == "Item":
        item = frappe.get_doc("Item", name)
        ib = (
            item.barcodes[0].barcode
            if (getattr(item, "barcodes", None) or [])
            else barcodes.generate_item_barcode(item.item_code)
        )
        labels.append(
            {
                "label": item.item_code,
                "sublabel": item.item_name or item.item_code,
                "code": ib,
                "svg": barcodes.render_code128_svg(ib, caption=item.item_code, subcaption=item.item_name or ""),
            }
        )
    else:
        frappe.throw(f"Unsupported label doctype: {doctype!r}")
    return {"doctype": doctype, "name": name, "labels": labels}


@frappe.whitelist()
def project_cashflow_rows(
    customer: str | None = None,
    project_status: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None,
    account_manager: str | None = None,
):
    """Aggregate expected hire revenue, invoiced/collected cash, sub-hire cost, repairs, and net cashflow per project."""
    _require_perm("Rental Project", "read")
    _require_finance_read()
    filters: dict = {}
    if customer:
        filters["customer"] = customer
    if project_status:
        filters["project_status"] = project_status
    if account_manager:
        filters["account_manager"] = account_manager
    if from_date:
        filters["planned_start"] = [">=", from_date]
    if to_date:
        filters["planned_end"] = ["<=", to_date]

    projects = frappe.get_all(
        "Rental Project",
        filters=filters,
        fields=[
            "name",
            "project_title",
            "customer",
            "project_status",
            "pricing_profile",
            "sales_invoice",
            "quotation",
            "account_manager",
            "client_po_number",
            "planned_start",
            "planned_end",
        ],
        order_by="planned_start desc",
    )
    rows = []
    for proj in projects:
        summary = project_financial_summary(proj["name"])
        invoiced = 0.0
        outstanding = 0.0
        if proj.get("sales_invoice") and frappe.db.exists("Sales Invoice", proj["sales_invoice"]):
            inv = frappe.db.get_value(
                "Sales Invoice",
                proj["sales_invoice"],
                ["grand_total", "outstanding_amount", "docstatus"],
                as_dict=True,
            ) or {}
            invoiced = float(inv.get("grand_total") or 0)
            outstanding = float(inv.get("outstanding_amount") or 0)
        collected = max(0.0, round(invoiced - outstanding, 2))

        subhire_cost = 0.0
        if frappe.db.exists("DocType", "Sub Hire Order"):
            for sh in frappe.get_all(
                "Sub Hire Order",
                filters={"rental_project": proj["name"], "status": ["!=", "Cancelled"]},
                fields=["qty", "supplier_rate", "needed_from", "needed_until"],
            ):
                days = pricing.hire_days(sh["needed_from"], sh["needed_until"])
                factor = pricing.charge_factor(days, pricing.PROFILE_3_DAY_WEEK)
                subhire_cost += domain.qty(sh["qty"]) * float(sh["supplier_rate"] or 0) * factor
        subhire_cost = round(subhire_cost, 2)

        repair_cost = 0.0
        if frappe.db.exists("DocType", "Gear Maintenance Ticket"):
            for t in frappe.get_all(
                "Gear Maintenance Ticket",
                filters={"rental_project": proj["name"]},
                fields=["repair_cost"],
            ):
                repair_cost += float(t.get("repair_cost") or 0)
        repair_cost = round(repair_cost, 2)

        expected_rev = float(summary.get("grand_total") or 0)
        total_costs = round(subhire_cost + repair_cost, 2)
        projected_margin = round(expected_rev - total_costs, 2)
        net_cashflow = round(collected - total_costs, 2)
        rows.append(
            {
                "rental_project": proj["name"],
                "project_title": proj["project_title"],
                "customer": proj["customer"],
                "project_status": proj["project_status"],
                "account_manager": proj.get("account_manager") or "",
                "client_po_number": proj.get("client_po_number") or "",
                "expected_revenue": expected_rev,
                "invoiced_amount": invoiced,
                "collected_cash": collected,
                "receivables_outstanding": outstanding,
                "subhire_cost": subhire_cost,
                "repair_cost": repair_cost,
                "total_cost": total_costs,
                "projected_margin": projected_margin,
                "net_cashflow": net_cashflow,
            }
        )
    return rows


@frappe.whitelist()
def missing_and_overdue_rows(
    customer: str | None = None,
    rental_project: str | None = None,
    category: str | None = None,
    only_missing: int = 0,
    account_manager: str | None = None,
    warehouse_lead: str | None = None,
    issue_type: str | None = None,
    client_po_number: str | None = None,
):
    """Cross-project list of every unrecovered missing unit and overdue return with client contacts."""
    _require_perm("Rental Project", "read")
    proj_filters: dict = {}
    if customer:
        proj_filters["customer"] = customer
    if rental_project:
        proj_filters["name"] = rental_project
    if account_manager:
        proj_filters["account_manager"] = account_manager
    if warehouse_lead:
        proj_filters["warehouse_lead"] = warehouse_lead
    if client_po_number:
        proj_filters["client_po_number"] = ["like", f"%{client_po_number}%"]
    projects = frappe.get_all(
        "Rental Project",
        filters=proj_filters,
        fields=[
            "name",
            "project_title",
            "customer",
            "account_manager",
            "warehouse_lead",
            "client_po_number",
            "primary_client_contact",
            "primary_client_phone",
            "primary_client_email",
        ],
    )
    if not projects:
        return []

    now_dt = domain.parse_dt(now_datetime())
    item_meta = frappe.get_meta("Item")
    has_cat = item_meta.has_field("av_gear_category")
    cat_cache: dict[str, str] = {}
    results = []
    for proj in projects:
        gear_lists, lines, events = _snapshot(proj["name"])
        rep_by_line = {l["name"]: float(l.get("replacement_value") or 0) for l in lines}
        serial_by_line = {l["name"]: l.get("serial_no") or "" for l in lines}
        for row in domain.effective_rows(gear_lists, lines, events):
            missing = domain.qty(row.get("missing_qty"))
            on_hire = domain.qty(row.get("on_hire_qty"))
            eff_in = domain.parse_dt(row.get("effective_expected_in"))
            is_overdue = bool(on_hire > 0 and eff_in is not None and now_dt is not None and eff_in < now_dt)
            if int(only_missing or 0) and missing <= 0:
                continue
            if missing <= 0 and not is_overdue:
                continue
            row_issue = "Missing" if missing > 0 else "Overdue"
            if issue_type and row_issue != issue_type:
                continue
            code = row["item_code"]
            if code not in cat_cache:
                cat_cache[code] = (
                    (frappe.db.get_value("Item", code, "av_gear_category") or "") if has_cat else ""
                )
            if category and cat_cache[code] != category:
                continue
            days_overdue = (
                round((now_dt - eff_in).total_seconds() / 86400.0, 1) if is_overdue else 0.0
            )
            at_risk = round((missing if missing > 0 else on_hire) * rep_by_line.get(row["rental_line"], 0.0), 2)
            results.append(
                {
                    "issue_type": row_issue,
                    "rental_project": proj["name"],
                    "project_title": proj["project_title"],
                    "customer": proj["customer"],
                    "client_po_number": proj.get("client_po_number") or "",
                    "primary_client_contact": proj.get("primary_client_contact") or "",
                    "primary_client_phone": proj.get("primary_client_phone") or "",
                    "primary_client_email": proj.get("primary_client_email") or "",
                    "account_manager": proj.get("account_manager") or "",
                    "warehouse_lead": proj.get("warehouse_lead") or "",
                    "list_path": row["list_path"],
                    "rental_line": row["rental_line"],
                    "item_code": code,
                    "item_name": row.get("item_name") or code,
                    "category": cat_cache[code],
                    "missing_qty": missing,
                    "on_hire_qty": on_hire,
                    "effective_expected_in": _stamp_public(eff_in),
                    "days_overdue": days_overdue,
                    "serial_no": serial_by_line.get(row["rental_line"], ""),
                    "replacement_at_risk": at_risk,
                }
            )
    results.sort(key=lambda r: (0 if r["issue_type"] == "Missing" else 1, -r["replacement_at_risk"], -r["days_overdue"]))
    return results


@frappe.whitelist()
def atomize_product_reference(product_code: str):
    """Create non-sales internal ERPNext Items for every sub-component of a composite Product Reference."""
    _require_roles({"System Manager", "Rental Manager"}, "Only System Manager or Rental Manager can atomize product references")
    prod = frappe.get_doc("Gear Product Reference", product_code)
    components = [row.as_dict() for row in (prod.get("assembly_components") or [])]
    if not components:
        components = catalog_products.assembly_template(prod.product_code)
    if not components:
        return {"product_code": prod.product_code, "created": [], "existing": [], "message": "No assembly components defined"}

    group_name = "Internal Sub-Components"
    if frappe.db.exists("DocType", "Item Group") and not frappe.db.exists("Item Group", group_name):
        if not frappe.db.exists("Item Group", "All Item Groups"):
            frappe.get_doc({"doctype": "Item Group", "item_group_name": "All Item Groups", "is_group": 1}).insert(
                ignore_permissions=True
            )
        frappe.get_doc(
            {
                "doctype": "Item Group",
                "item_group_name": group_name,
                "parent_item_group": "All Item Groups",
                "is_group": 0,
            }
        ).insert(ignore_permissions=True)

    payloads = catalog_products.build_atomic_component_items(
        {**prod.as_dict(), "assembly_components": components},
        item_group=group_name,
    )
    item_meta = frappe.get_meta("Item")
    created = []
    existing = []
    code_by_role: dict[str, str] = {}
    for payload in payloads:
        item_code = payload["item_code"]
        code_by_role[payload["av_component_role"]] = item_code
        if frappe.db.exists("Item", item_code):
            existing.append(item_code)
            continue
        clean = {"doctype": "Item"}
        for k, v in payload.items():
            if k == "doctype":
                continue
            if item_meta.has_field(k):
                clean[k] = v
        doc = frappe.get_doc(clean)
        doc.insert(ignore_permissions=True)
        created.append(doc.name)

    dirty = False
    if not prod.get("assembly_components") and components:
        prod.is_composite_unit = 1
        for c in components:
            prod.append(
                "assembly_components",
                {
                    **c,
                    "component_item_code": code_by_role.get((c.get("role_code") or "").upper()),
                },
            )
        dirty = True
    else:
        for row in prod.get("assembly_components") or []:
            mapped = code_by_role.get((row.role_code or "").upper())
            if mapped and not row.get("component_item_code"):
                row.component_item_code = mapped
                dirty = True
    if dirty:
        prod.save(ignore_permissions=True)
    return {"product_code": prod.product_code, "created": created, "existing": existing}


@frappe.whitelist()
def atomize_all_composite_products():
    """Bulk-create hidden internal non-sales ERPNext Items for all composite SKUs."""
    _require_roles({"System Manager", "Rental Manager"}, "Only System Manager or Rental Manager can atomize composite products")
    total_created = 0
    total_existing = 0
    processed = []
    for code in sorted(catalog_products.COMPOSITE_ASSEMBLIES.keys()):
        if not frappe.db.exists("Gear Product Reference", code):
            continue
        res = atomize_product_reference(code)
        total_created += len(res["created"])
        total_existing += len(res["existing"])
        processed.append(code)
    return {
        "processed_count": len(processed),
        "components_created": total_created,
        "components_existing": total_existing,
    }


@frappe.whitelist()
def project_workload_rows(
    assigned_user: str | None = None,
    role_filter: str = "All Roles",
    project_status: str | None = None,
    customer: str | None = None,
):
    """Per-person project management view across Sales, Warehouse, and Workshop assignments."""
    _require_perm("Rental Project", "read")
    filters: dict = {}
    if project_status:
        filters["project_status"] = project_status
    if customer:
        filters["customer"] = customer

    projects = frappe.get_all(
        "Rental Project",
        filters=filters,
        fields=[
            "name",
            "project_title",
            "customer",
            "project_status",
            "planned_start",
            "planned_end",
            "account_manager",
            "warehouse_lead",
            "workshop_technician",
            "client_po_number",
            "production_reference",
            "primary_client_contact",
            "primary_client_phone",
            "estimated_hire_total",
        ],
        order_by="planned_start desc",
    )
    if not projects:
        return []

    role_map = {
        "Sales / Account Manager": ("account_manager",),
        "Warehouse / Prep Lead": ("warehouse_lead",),
        "Workshop / Service Tech": ("workshop_technician",),
    }
    check_fields = role_map.get(role_filter, ("account_manager", "warehouse_lead", "workshop_technician"))

    ticket_counts: dict[str, int] = defaultdict(int)
    if frappe.db.exists("DocType", "Gear Maintenance Ticket"):
        for t in frappe.get_all(
            "Gear Maintenance Ticket",
            filters={"status": ["!=", "Resolved"]},
            fields=["rental_project"],
        ):
            if t.get("rental_project"):
                ticket_counts[t["rental_project"]] += 1

    now_dt = domain.parse_dt(now_datetime())
    rows = []
    for proj in projects:
        if assigned_user:
            if not any(proj.get(f) == assigned_user for f in check_fields):
                continue
        gear_lists, lines, events = _snapshot(proj["name"])
        missing_qty = 0.0
        overdue_lines = 0
        for erow in domain.effective_rows(gear_lists, lines, events):
            missing_qty += domain.qty(erow.get("missing_qty"))
            eff_in = domain.parse_dt(erow.get("effective_expected_in"))
            if (
                domain.qty(erow.get("on_hire_qty")) > 0
                and eff_in is not None
                and now_dt is not None
                and eff_in < now_dt
            ):
                overdue_lines += 1

        rows.append(
            {
                "rental_project": proj["name"],
                "project_title": proj["project_title"],
                "customer": proj["customer"],
                "project_status": proj["project_status"],
                "client_po_number": proj.get("client_po_number") or "",
                "production_reference": proj.get("production_reference") or "",
                "primary_client_contact": proj.get("primary_client_contact") or "",
                "primary_client_phone": proj.get("primary_client_phone") or "",
                "account_manager": proj.get("account_manager") or "",
                "warehouse_lead": proj.get("warehouse_lead") or "",
                "workshop_technician": proj.get("workshop_technician") or "",
                "planned_start": _stamp_public(proj.get("planned_start")),
                "planned_end": _stamp_public(proj.get("planned_end")),
                "open_tickets": ticket_counts.get(proj["name"], 0),
                "missing_qty": domain.qty(missing_qty),
                "overdue_lines": overdue_lines,
                "expected_revenue": float(proj.get("estimated_hire_total") or 0),
            }
        )
    return rows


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


@frappe.whitelist()
def check_project_compliance(rental_project: str):
    """Evaluate COI, deposit, vehicle payload, and Rental Unit safety inspections for a project."""
    _require_perm("Rental Project", "read", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    gear_lists, lines, _events = _snapshot(rental_project)
    summary = project_financial_summary(rental_project)

    units = []
    if frappe.db.exists("DocType", "Rental Unit"):
        item_codes = sorted({line["item_code"] for line in lines if line.get("item_code")})
        if item_codes:
            unit_meta = frappe.get_meta("Rental Unit")
            ufields = ["unit_code", "item_code", "status"]
            for cf in ("inspection_type", "last_inspection_date", "inspection_interval_days", "next_inspection_due", "inspection_status"):
                if unit_meta.has_field(cf):
                    ufields.append(cf)
            units = frappe.get_all("Rental Unit", filters={"item_code": ["in", item_codes]}, fields=ufields)

    gl_rows = []
    gl_meta = frappe.get_meta("Gear List")
    has_payload = gl_meta.has_field("max_payload_kg")
    for gl in gear_lists:
        row = dict(gl)
        if has_payload:
            row["max_payload_kg"] = float(frappe.db.get_value("Gear List", gl["name"], "max_payload_kg") or 0)
        gl_rows.append(row)

    try:
        return compliance.assess_project_compliance(
            proj.as_dict(),
            gl_rows,
            lines,
            units=units,
            as_of=nowdate(),
            baseline_hire=float(summary.get("baseline_total") or 0),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)


@frappe.whitelist()
def generate_carnet_manifest(rental_project: str):
    """Generate an ATA Carnet / Customs Manifest for all non-consumable items on a project."""
    _require_perm("Rental Project", "read", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    gear_lists, lines, _events = _snapshot(rental_project)
    brand_countries = {tpl["brand"]: tpl.get("country") or "" for tpl in catalog.GEAR_BRAND_TEMPLATES}
    product_meta = catalog_products.product_map()
    try:
        return compliance.build_carnet_manifest(
            proj.as_dict(),
            gear_lists,
            lines,
            brand_countries=brand_countries,
            product_meta=product_meta,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)


@frappe.whitelist()
def record_unit_inspection(
    rental_unit: str,
    inspection_type: str,
    passed: int = 1,
    interval_days: int = 180,
    notes: str = "",
):
    """Record a PAT electrical / calibration / airworthiness inspection on a Rental Unit."""
    _require_perm("Rental Unit", "write", rental_unit)
    valid_types = {"PAT Electrical", "Lens Collimation", "Drone Airworthiness", "Pressure Vessel", "General QC"}
    if inspection_type not in valid_types:
        frappe.throw(f"Invalid inspection type {inspection_type!r}", frappe.ValidationError)
    days = int(interval_days or 0)
    if days <= 0 or days > 3650:
        frappe.throw("interval_days must be between 1 and 3650", frappe.ValidationError)
    doc = frappe.get_doc("Rental Unit", rental_unit)
    today = nowdate()
    doc.inspection_type = inspection_type
    doc.last_inspection_date = today
    doc.inspection_interval_days = days
    if int(passed or 0):
        due = compliance.compute_next_inspection_due(today, days)
        doc.next_inspection_due = due.isoformat() if due else None
        doc.inspection_status = compliance.INSPECTION_CURRENT
    else:
        doc.next_inspection_due = today
        doc.inspection_status = compliance.INSPECTION_FAILED
        doc.status = assemblies.UNIT_STATUS_QUARANTINED
    verdict = "PASSED" if int(passed or 0) else "FAILED (quarantined)"
    note_line = f"[{today}] {inspection_type}: {verdict}"
    if (notes or "").strip():
        note_line += f" — {notes.strip()}"
    doc.notes = f"{doc.notes}\n{note_line}".strip() if doc.notes else note_line
    doc.save()
    return {
        "rental_unit": doc.name,
        "status": doc.status,
        "inspection_status": doc.inspection_status,
        "next_inspection_due": str(doc.next_inspection_due or ""),
    }


@frappe.whitelist()
def record_handoff_signoff(gear_list: str, signed_by: str, notes: str = ""):
    """Record a warehouse / driver / client handoff sign-off on one Gear List."""
    _require_perm("Gear List", "write", gear_list)
    signer = (signed_by or "").strip()
    if not signer:
        frappe.throw("signed_by is required", frappe.ValidationError)
    if not frappe.db.exists("Gear List", gear_list):
        frappe.throw(f"Gear List {gear_list} was not found")
    ts = now_datetime()
    frappe.db.set_value(
        "Gear List",
        gear_list,
        {"handoff_signed_by": signer, "handoff_signed_at": ts},
    )
    if (notes or "").strip():
        prev = frappe.db.get_value("Gear List", gear_list, "notes") or ""
        entry = f"[{_stamp_public(ts)}] Handoff signed by {signer}: {notes.strip()}"
        frappe.db.set_value("Gear List", gear_list, "notes", f"{prev}\n{entry}".strip() if prev else entry)
    return {
        "gear_list": gear_list,
        "handoff_signed_by": signer,
        "handoff_signed_at": _stamp_public(ts),
    }


@frappe.whitelist()
def fleet_utilization_rows(
    from_date: str,
    to_date: str,
    category: str | None = None,
    brand: str | None = None,
    recommendation: str | None = None,
):
    """Fleet utilization %, prorated hire revenue, ROI %, and buy-vs-sub-hire recommendations."""
    _require_perm("Rental Project", "read")
    projects = frappe.get_all(
        "Rental Project",
        filters={"project_status": ["in", ["Confirmed", "In Progress", "Closed"]]},
        pluck="name",
    )
    lines = (
        frappe.get_all("Rental Line", filters={"rental_project": ["in", projects]}, fields=LINE_COLUMNS)
        if projects
        else []
    )
    events = (
        frappe.get_all("Rental Event", filters={"rental_project": ["in", projects]}, fields=EVENT_COLUMNS)
        if projects
        else []
    )
    subhires = (
        frappe.get_all(
            "Sub Hire Order",
            filters={"status": ["in", ["Confirmed", "Received"]]},
            fields=["item_code", "qty", "status", "supplier_rate", "needed_from", "needed_until"],
        )
        if frappe.db.exists("DocType", "Sub Hire Order")
        else []
    )
    item_codes = set(l["item_code"] for l in lines if l.get("item_code")) | set(
        s["item_code"] for s in subhires if s.get("item_code")
    )
    owned: dict[str, float] = {}
    if frappe.db.exists("DocType", "Bin"):
        for row in frappe.get_all("Bin", fields=["item_code", "actual_qty"]):
            code = row.get("item_code")
            if code:
                owned[code] = owned.get(code, 0.0) + domain.qty(row.get("actual_qty"))
                if owned[code] > 0:
                    item_codes.add(code)

    items = []
    if item_codes:
        item_meta = frappe.get_meta("Item")
        ifields = ["name as item_code", "item_name", "brand", "valuation_rate"]
        if item_meta.has_field("av_gear_category"):
            ifields.append("av_gear_category")
        ifilters: dict = {"name": ["in", sorted(item_codes)]}
        if category and item_meta.has_field("av_gear_category"):
            ifilters["av_gear_category"] = category
        if brand:
            ifilters["brand"] = brand
        items = frappe.get_all("Item", filters=ifilters, fields=ifields)
        allowed_codes = {i["item_code"] for i in items}
        lines = [l for l in lines if l["item_code"] in allowed_codes]
        subhires = [s for s in subhires if s["item_code"] in allowed_codes]
        owned = {k: v for k, v in owned.items() if k in allowed_codes}

    try:
        rows = utilization.compute_utilization_rows(
            items,
            owned,
            lines,
            events,
            subhires,
            from_date,
            to_date,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    if recommendation:
        rows = [r for r in rows if r["recommendation"] == recommendation]
    return rows
