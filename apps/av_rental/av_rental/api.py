"""Desk and HTTP actions for AV Rental.

Each hire action appends immutable Rental Event rows and refreshes only the
affected gear-list subtree. Also provides fleet availability, warehouse pull
sheets, gear kit expansion, maintenance/quarantine integration, and native
ERPNext bridges (Quotation, Sales Invoice, Purchase Order, Stock Entry).
"""

from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta
import json
from uuid import UUID

import frappe
from av_rental.guards import VALIDATED_INSERT
from frappe.utils import now_datetime, nowdate

from av_rental import (
    assemblies,
    availability,
    barcodes,
    catalog,
    catalog_products,
    compliance,
    custody,
    domain,
    holds,
    operations,
    leases,
    planning,
    pricing,
    quotes,
    utilization,
    warehouse,
)

UNIT_FIELDS = [
    "name", "unit_code", "item_code", "serial_no", "status", "seal_status", "seal_number",
    "inspection_type", "last_inspection_date", "inspection_interval_days", "next_inspection_due",
    "inspection_status", "warehouse",
]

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
    "kit_component",
    "is_locked",
    "show_on_customer_documents",
    "returnable",
    "allow_removal",
    "shortage_severity",
    "line_type",
    "kit_source",
    "external_remarks",
    "item_code",
    "item_name",
    "gear_item_type",
    "qty",
    "uom",
    "warehouse",
    "serial_no",
    "assigned_frankenstein_note",
    "is_consumable",
    "is_subrented",
    "sub_hire_order",
    "added_in_warehouse",
    "unit_weight_kg",
    "unit_power_watts",
    "daily_rate",
    "charge_days",
    "discount_pct",
    "line_total",
    "replacement_value",
    "schedule_name",
    "planned_out",
    "planned_in",
    "usage_start",
    "usage_end",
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
    "fleet_vehicle",
    "max_payload_kg",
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
    {"label": "Shortage incl. Holds", "fieldname": "shortage_incl_holds_qty", "fieldtype": "Float", "width": 165},
    {"label": "Held (1st Hold)", "fieldname": "held_qty", "fieldtype": "Float", "width": 115},
    {"label": "Avail After Holds", "fieldname": "available_after_holds_qty", "fieldtype": "Float", "width": 125},
    {"label": "Shortage Reasons", "fieldname": "shortage_reasons", "fieldtype": "Data", "width": 190},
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
    return bool(frappe.has_permission("Rental Project", "read") or "Availability Viewer" in frappe.get_roles())


def _require_perm(doctype: str, ptype: str = "read", doc: str | None = None):
    if doctype == "Rental Project" and doc and ptype in ("read", "write"):
        if not frappe.get_list("Rental Project", filters={"name": doc}, pluck="name", limit_page_length=1):
            frappe.throw("Project is outside your assignments", frappe.PermissionError)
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
    _require_perm("Rental Project", "read", project)
    return _load_project_rows(project)


def _load_project_rows(project):
    """Call only after a project or designated quote-reader check."""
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
def warehouse_pull_sheet(
    rental_project: str,
    gear_list: str | None = None,
    outstanding_only: int = 0,
    source_filter: str = "All",
):
    """Warehouse pick list with stock levels, serial numbers, weight, power, and subrent filter."""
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
        source_filter=source_filter or "All",
    ):
        public = dict(row)
        public["planned_out"] = _stamp_public(public.get("planned_out"))
        public["usage_start"] = _stamp_public(public.get("usage_start"))
        public["usage_end"] = _stamp_public(public.get("usage_end"))
        line_match = next((l for l in lines if l["name"] == row.get("rental_line")), None)
        public["assigned_frankenstein_note"] = (
            (line_match.get("assigned_frankenstein_note") or "") if line_match else ""
        )
        severity = (line_match or {}).get("shortage_severity") or ""
        stock = float(public.get("warehouse_stock_qty") or 0)
        planned = float(public.get("planned_qty") or 0)
        if severity == "Warning" and planned > stock:
            public["staff_warning"] = "Source, buy, or sub-hire before prep"
        rows.append(public)
    from av_rental.catalog_kit_visibility import source_before_prep_list

    warnings = [
        {
            "item_code": row["item_code"],
            "qty_short": max(float(row.get("planned_qty") or 0) - float(row.get("warehouse_stock_qty") or 0), 0),
            "planned_out": row.get("planned_out") or "",
            "action": row.get("staff_warning"),
        }
        for row in rows
        if row.get("staff_warning")
    ]
    return {
        "columns": _t_cols(PULL_SHEET_COLUMNS + [{"label": "Staff Warning", "fieldname": "staff_warning", "fieldtype": "Data", "width": 220}]),
        "rows": rows,
        "source_before_prep": source_before_prep_list(warnings),
        "pickup_load": project_pickup_load(rental_project, gear_list),
    }


@frappe.whitelist()
def customer_handover_sheet(rental_project: str, gear_list: str | None = None):
    """Customer pickup and return list: every returnable component, including locked kit parts."""
    from av_rental.catalog_kit_visibility import handover_lines

    gear_lists, lines, events = _snapshot(rental_project)
    if gear_list:
        allowed = set(domain.subtree_names(gear_lists, gear_list))
        lines = [line for line in lines if line["gear_list"] in allowed]
    rows = []
    for row in domain.pull_sheet_rows(gear_lists, handover_lines(lines), events):
        public = dict(row)
        public["planned_out"] = _stamp_public(public.get("planned_out"))
        rows.append(public)
    return {"columns": _t_cols(PULL_SHEET_COLUMNS), "rows": rows}


def _vehicle_classes() -> list[dict]:
    from av_rental.catalog_packing import VEHICLE_CLASSES

    if frappe.db.exists("DocType", "Vehicle Class"):
        rows = frappe.get_all(
            "Vehicle Class",
            filters={"disabled": 0},
            fields=[
                "class_code",
                "class_name",
                "internal_length_cm",
                "internal_width_cm",
                "internal_height_cm",
                "payload_kg",
                "length_reduction_cm",
                "source_url",
                "specs_unverified",
                "notes",
            ],
        )
        if rows:
            return rows
    return [dict(row) for row in VEHICLE_CLASSES]


def _load_margins() -> dict:
    from av_rental.catalog_packing import DEFAULT_MARGINS

    margins = dict(DEFAULT_MARGINS)
    if not frappe.db.exists("DocType", "AV Rental Settings"):
        return margins
    settings = frappe.get_single("AV Rental Settings")
    mapping = {
        "floor_margin_pct": "load_floor_margin_pct",
        "load_metre_margin_pct": "load_metre_margin_pct",
        "weight_margin_pct": "load_weight_margin_pct",
        "usable_payload_pct": "load_usable_payload_pct",
        "height_clearance_cm": "load_height_clearance_cm",
        "near_limit_pct": "load_near_limit_pct",
    }
    for key, field in mapping.items():
        if settings.get(field) not in (None, ""):
            margins[key] = float(settings.get(field))
    return margins


def _fleet_suggestion(proj, estimate: dict) -> dict:
    from av_rental.catalog_packing import suggest_fleet_vehicles

    if not frappe.db.exists("DocType", "Rental Vehicle"):
        return suggest_fleet_vehicles(estimate, [], [], proj.planned_start, proj.planned_end, proj.name)
    fleet = frappe.get_all(
        "Rental Vehicle",
        fields=[
            "name",
            "plate",
            "vehicle_name",
            "max_payload_kg",
            "vehicle_class",
            "internal_length_cm",
            "internal_width_cm",
            "internal_height_cm",
            "disabled",
        ],
    )
    for row in fleet:
        row["plate"] = row.get("plate") or row.get("name")
    bookings = []
    if frappe.db.exists("DocType", "Gear List"):
        for row in frappe.get_all(
            "Gear List",
            filters={"fleet_vehicle": ["is", "set"]},
            fields=["fleet_vehicle", "planned_out", "planned_in", "rental_project"],
        ):
            bookings.append(
                {
                    "fleet_vehicle": row.get("fleet_vehicle"),
                    "start": row.get("planned_out"),
                    "end": row.get("planned_in"),
                    "rental_project": row.get("rental_project"),
                }
            )
    if frappe.db.exists("DocType", "Sub Hire Order"):
        for row in frappe.get_all(
            "Sub Hire Order",
            filters={"fleet_vehicle": ["is", "set"], "status": ["not in", ["Cancelled", "Returned to Supplier"]]},
            fields=["fleet_vehicle", "pickup_window_start", "pickup_window_end", "needed_from", "needed_until", "rental_project"],
        ):
            bookings.append(
                {
                    "fleet_vehicle": row.get("fleet_vehicle"),
                    "start": row.get("pickup_window_start") or row.get("needed_from"),
                    "end": row.get("pickup_window_end") or row.get("needed_until"),
                    "rental_project": row.get("rental_project"),
                }
            )
    return suggest_fleet_vehicles(
        estimate,
        fleet,
        bookings,
        proj.planned_start,
        proj.planned_end,
        proj.name,
    )


def _pickup_load_payload(proj, gear_list: str | None = None, *, customer_view=False) -> dict:
    from av_rental.catalog_kit_visibility import handover_lines
    from av_rental.catalog_packing import estimate_load, item_load_row
    from av_rental.catalog_products import product_map

    gear_lists, lines, events = _load_project_rows(proj.name)
    if gear_list:
        allowed = set(domain.subtree_names(gear_lists, gear_list))
        lines = [line for line in lines if line["gear_list"] in allowed]
    returnables = handover_lines(lines)
    products = product_map(codes={line.get("item_code") for line in returnables})
    items = []
    for line in returnables:
        if domain.is_comment_line(line) or not line.get("item_code"):
            continue
        product = products.get(line["item_code"]) or {}
        if frappe.db.exists("Gear Product Reference", line["item_code"]):
            stored = frappe.db.get_value(
                "Gear Product Reference",
                line["item_code"],
                [
                    "packed_length_cm",
                    "packed_width_cm",
                    "packed_height_cm",
                    "packed_weight_kg",
                    "packed_dims_source_url",
                    "packed_dims_unverified",
                    "stackable",
                    "max_stack_height_cm",
                    "max_stack_weight_kg",
                    "can_lie_horizontal",
                    "must_stay_upright",
                    "fragile",
                    "nests_with_same_item",
                    "nesting_factor",
                    "long_item_length_cm",
                    "two_person_lift",
                    "handling_notes",
                    "packed_data_tier",
                    "estimated_packed_length_cm",
                    "estimated_packed_width_cm",
                    "estimated_packed_height_cm",
                    "estimated_packed_weight_kg",
                    "estimated_source_type",
                    "estimated_basis",
                    "estimated_source_url",
                    "image",
                    "photo_status",
                    "weight_kg",
                    "product_name",
                    "item_type",
                ],
                as_dict=True,
            ) or {}
            product = {**product, **{k: v for k, v in stored.items() if v not in (None, "")}}
        items.append(item_load_row(line, product))
    estimate = estimate_load(
        items,
        _vehicle_classes(),
        override_class=proj.get("pickup_vehicle_override") or "",
        margins=_load_margins(),
    )
    estimate["project"] = proj.name
    estimate["project_title"] = proj.project_title
    estimate["override_notes"] = proj.get("pickup_load_notes") or ""
    if not customer_view:
        estimate["customer"] = proj.customer
        estimate["fleet_suggestion"] = _fleet_suggestion(proj, estimate)
        estimate["handover_rows"] = domain.pull_sheet_rows(gear_lists, returnables, events)
    return estimate


@frappe.whitelist()
def project_pickup_load(rental_project: str, gear_list: str | None = None):
    """Staff pickup load estimate: weight, packed volume, floor space, and vehicle class."""
    _require_perm("Rental Project", "read", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    return _pickup_load_payload(proj, gear_list)


@frappe.whitelist()
def override_pickup_vehicle(rental_project: str, vehicle_class: str = "", notes: str = ""):
    """Staff override of the recommended pickup vehicle."""
    _require_perm("Rental Project", "write", rental_project)
    frappe.db.set_value(
        "Rental Project",
        rental_project,
        {"pickup_vehicle_override": vehicle_class or None, "pickup_load_notes": notes or ""},
    )
    return project_pickup_load(rental_project)


@frappe.whitelist()
def prepare_online_pickup(rental_project: str):
    """Create or refresh the tokenised customer pickup page."""
    _require_perm("Rental Project", "write", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    if not proj.get("pickup_token"):
        proj.pickup_token = quotes.generate_quote_token()
        proj.save()
    return {
        "rental_project": proj.name,
        "pickup_token": proj.pickup_token,
        "portal_url": f"/online_pickup?project={proj.name}&token={proj.pickup_token}",
    }


def _require_pickup_recipient(proj, token):
    from av_rental.catalog_packing import pickup_access_allowed

    email = (frappe.db.get_value("User", frappe.session.user, "email") or "").strip().lower()
    staff = frappe.session.user == "Administrator" or bool(
        set(frappe.get_roles()) & {"System Manager", "Rental Manager", "Warehouse Technician", "Sales User"}
    )
    if staff and not token:
        _require_perm("Rental Project", "read", proj.name)
        return email
    if not pickup_access_allowed(
        session_user=frappe.session.user,
        session_email=email,
        token=token or "",
        project_token=proj.get("pickup_token") or "",
        customer_email=proj.primary_client_email or "",
        staff=False,
    ):
        frappe.throw("Pickup unavailable for this account", frappe.PermissionError)
    return email


@frappe.whitelist()
def get_online_pickup(rental_project: str | None = None, pickup_token: str | None = None):
    """Customer pickup view: returnable items, photos, packed sizes, and vehicle recommendation."""
    target = rental_project or (
        pickup_token and frappe.db.get_value("Rental Project", {"pickup_token": pickup_token}, "name")
    )
    if not target:
        frappe.throw("Pickup unavailable", frappe.PermissionError)
    proj = frappe.get_doc("Rental Project", target)
    if pickup_token:
        _require_pickup_recipient(proj, pickup_token)
    else:
        _require_perm("Rental Project", "read", target)
    return _pickup_load_payload(proj, customer_view=True)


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
    confirming_items=None,
    line_intervals=None,
):
    statuses = ["Confirmed", "In Progress", "Closed", "Cancelled"]
    if int(include_drafts or 0):
        statuses.append("Draft")
    line_filters = {}
    if item_code:
        line_filters["item_code"] = item_code
    if warehouse:
        line_filters["warehouse"] = warehouse
    if confirming_items:
        # The item lock serializes conversions. Current reads also see bookings
        # committed while we waited, even with a pre-existing database snapshot.
        line_filters["item_code"] = ["in", confirming_items]
    lines = frappe.db.get_values("Rental Line", line_filters, LINE_COLUMNS, as_dict=True,
                                 for_update=bool(confirming_items))
    project_filters = {"project_status": ["in", statuses]}
    if confirming_items:
        project_filters["name"] = ["in", sorted({line.rental_project for line in lines})]
    fields = ["name", "project_title", "project_status", "warehouse", "prep_buffer_hours", "turnaround_hours", "non_working_days"]
    projects = frappe.db.get_values("Rental Project", project_filters, fields, as_dict=True,
                                    for_update=bool(confirming_items)) if lines else []
    holidays = {name: operations.holiday_dates(name) for name in {p.non_working_days for p in projects}}
    for project in projects:
        project.holidays = holidays[project.non_working_days]
    proj_map = {p["name"]: p for p in projects}
    lines = [line for line in lines if line.rental_project in proj_map]
    events_by_line: dict[str, list] = defaultdict(list)
    if lines:
        line_names = [line["name"] for line in lines]
        for ev in frappe.db.get_values(
            "Rental Event", {"rental_line": ["in", line_names]}, EVENT_COLUMNS,
            as_dict=True, for_update=bool(confirming_items),
        ):
            events_by_line[ev["rental_line"]].append(ev)

    subhire_filters: dict = {"status": ["in", ["Confirmed", "Received"]]}
    if item_code:
        subhire_filters["item_code"] = item_code
    subhires = (
        frappe.get_all(
            "Sub Hire Order",
            filters=subhire_filters,
            fields=["item_code", "qty", "status", "needed_from", "needed_until", "rental_project",
                    "gear_list", "effective_available_from", "effective_available_until", "logistics_blocked"],
        )
        if frappe.db.exists("DocType", "Sub Hire Order")
        else []
    )

    if warehouse and subhires:
        # The receiving list takes precedence over the default depot on the project.
        list_names = {sh["gear_list"] for sh in subhires if sh.get("gear_list")}
        depots = {gl["name"]: gl["warehouse"] for gl in frappe.get_all(
            "Gear List", filters={"name": ["in", sorted(list_names)]}, fields=["name", "warehouse"]
        )} if list_names else {}
        project_ids = sorted({sh["rental_project"] for sh in subhires if sh.get("rental_project")})
        project_depots = {p.name: p.warehouse for p in frappe.get_all(
            "Rental Project", filters={"name": ["in", project_ids]}, fields=["name", "warehouse"]
        )} if project_ids else {}
        subhires = [
            sh for sh in subhires
            if (depots.get(sh.get("gear_list")) or project_depots.get(sh.get("rental_project"))) == warehouse
        ]

    if frappe.db.exists("DocType", "Supplier Lease Agreement"):
        lease_filters = {"status": ["in", ["Confirmed", "Received"]]}
        if warehouse:
            lease_filters["warehouse"] = warehouse
        agreements = frappe.get_all(
            "Supplier Lease Agreement",
            filters=lease_filters,
            fields=["name", "status", "start_date", "end_date", "returned_at", "warehouse"],
        )
        if item_code and agreements:
            linked = {
                row.parent
                for row in frappe.get_all(
                    "Supplier Lease Item",
                    filters={"parent": ["in", [row.name for row in agreements]], "item_code": item_code},
                    fields=["parent"],
                )
            }
            agreements = [row for row in agreements if row.name in linked]
        lease_payload = []
        for agreement in agreements:
            items = frappe.get_all(
                "Supplier Lease Item",
                filters={"parent": agreement.name},
                fields=["item_code", "qty", "serial_numbers"],
            )
            if item_code:
                items = [row for row in items if row.item_code == item_code]
            lease_payload.append({**agreement, "items": items})
        subhires = list(subhires) + leases.supply_rows(lease_payload)

    asset_filters = {}
    if item_code:
        asset_filters["item_code"] = item_code
    if warehouse:
        asset_filters["warehouse"] = warehouse
    tickets = frappe.get_all(
        "Gear Maintenance Ticket", filters={**asset_filters, "status": ["!=", "Resolved"]},
        fields=["item_code", *custody.REPAIR_FIELDS],
    )
    units = frappe.get_all("Rental Unit", filters=asset_filters, fields=UNIT_FIELDS)
    quarantined_by_item, blocked = custody.quarantine_inventory(
        units, [t for t in tickets if custody.repair_blocks(t)], nowdate(),
    )
    bookings = []
    at = now_datetime()
    from av_rental.catalog_kit_visibility import expand_kit_demand
    from av_rental.catalog_set_contents import set_contents_for

    kit_codes = {(line.get("item_code") or "").strip().upper() for line in lines}
    contents_by_kit = {code: set_contents_for(code) for code in kit_codes if code}
    demand_lines = expand_kit_demand(lines, contents_by_kit)
    for line in demand_lines:
        proj = proj_map[line["rental_project"]]
        line_events = events_by_line.get(line["name"], [])
        intervals = availability.reservation_intervals(
            line, line_events, proj, at, blocked.get(line.get("item_code"), ()),
        )
        bookings.extend(intervals)
        if line_intervals is not None and intervals:
            line_intervals.append((line, intervals))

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
    roles = set(frappe.get_roles())
    if "Availability Viewer" not in roles:
        _require_perm("Rental Project", "read")
    line_intervals = []
    bookings, subhires, quarantined_by_item, active_holds = _availability_context(
        item_code=item_code,
        warehouse=warehouse,
        include_drafts=include_drafts,
        include_holds=include_holds,
        line_intervals=line_intervals,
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
            # Keep parents until component shortages have been applied.
            shortages_only=False,
            holds=active_holds if int(include_holds or 0) else None,
            as_of=as_of,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    from av_rental.catalog_kit_visibility import (
        kit_demand_in_window,
        kit_shortage_warnings,
        roll_up_kit_shortages,
        source_before_prep_list,
    )
    from av_rental.catalog_set_contents import set_contents_for

    demand = kit_demand_in_window(line_intervals, from_date, to_date)
    kit_codes = {(line.get("item_code") or "").strip().upper() for line in demand}
    contents_by_kit = {code: set_contents_for(code) for code in kit_codes if code}
    # All demand counts against stock. Only share line and list references
    # for projects the caller can see, including for mixed viewer/sales roles.
    can_view = frappe.session.user == "Administrator" or bool(roles & {"System Manager", "Rental Manager"})
    staff = can_view or bool(roles & {"Warehouse Technician", "Service Technician", "Sales User"})
    warnings = []
    if staff and demand:
        projects = sorted({line["rental_project"] for line in demand})
        visible = set(frappe.get_list(
            "Rental Project", filters={"name": ["in", projects]}, pluck="name", limit_page_length=0,
        ))
        permitted = [line for line in demand if line["rental_project"] in visible]
        warnings = kit_shortage_warnings(rows, permitted, contents_by_kit)
    rows = roll_up_kit_shortages(rows, demand, contents_by_kit)
    if int(shortages_only or 0):
        rows = [row for row in rows if float(row.get("shortage_incl_holds_qty") or row.get("shortage_qty") or 0) > 0]
    if not can_view:
        # Keep all competing demand, even when the viewer cannot see the bookings.
        rows = availability.redact_availability_rows(rows)
    for row in rows:
        row["peak_at"] = _stamp_public(row.get("peak_at"))
        row["category"] = category_by_item.get(row["item_code"], "")
    payload = {"columns": _t_cols(AVAILABILITY_COLUMNS), "rows": rows}
    if staff:
        payload["component_warnings"] = warnings
        payload["source_before_prep"] = source_before_prep_list(warnings)
    return payload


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
    proj_rollup = domain.rollup_logistics(gear_lists, lines)
    financials = _financials(rental_project, lines, events)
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
    return _financials(rental_project, lines, events)


def _financials(rental_project, lines, events):
    proj = frappe.get_doc("Rental Project", rental_project)
    profile = proj.get("pricing_profile") or pricing.PROFILE_3_DAY_WEEK
    day_curve = None
    extra_inc = 0.5
    fg_name = proj.get("factor_group")
    if fg_name and frappe.db.exists("DocType", "Rental Factor Group") and frappe.db.exists("Rental Factor Group", fg_name):
        extra_val = frappe.db.get_value("Rental Factor Group", fg_name, "extra_day_increment")
        extra_inc = float(extra_val if extra_val is not None else 0.5)
        rows = frappe.get_all(
            "Rental Factor Day",
            filters={"parent": fg_name, "parenttype": "Rental Factor Group"},
            fields=["day_number", "multiplier"],
            order_by="day_number asc",
        )
        day_curve = rows or None
    tickets = (
        frappe.get_all(
            "Gear Maintenance Ticket",
            filters={"rental_project": rental_project},
            fields=["name", "item_code", "qty", "repair_cost", "billable_to_customer", "issue_description"],
        )
        if frappe.db.exists("DocType", "Gear Maintenance Ticket")
        else []
    )
    from av_rental.catalog_kit_visibility import commercial_billing_lines

    summary = pricing.project_financials(
        commercial_billing_lines(lines),
        events,
        tickets,
        profile=profile,
        day_curve=day_curve,
        extra_day_increment=extra_inc,
        holidays=operations.holiday_dates(proj.non_working_days),
    )
    summary.update(planning.project_charges(proj.services, proj.additional_costs))
    summary["grand_total"] = round(summary["grand_total"] + summary["charge_total"], 2)
    return pricing.with_waiver(summary, proj.get("damage_waiver_pct"))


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
        for key in ("seal_number", "request_key", "request_payload"):
            if event.get(key):
                payload[key] = event[key]
        doc = frappe.get_doc(payload)
        doc.flags.rental_validation = VALIDATED_INSERT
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
    request_key=None,
):
    _require_event_create()
    if not (reason or "").strip():
        frappe.throw("Reason is required")
    _require_perm("Rental Project", "read", project)
    gate = frappe.db.get_value("Rental Project", project, "block_dispatch_on_compliance_fail", for_update=True)
    if request_key:
        actor_id = frappe.session.user
        request_payload = json.dumps([actor_id, roots, event_type, specs, reason], sort_keys=True)
        existing = frappe.db.get_value(
            "Rental Event", {"request_key": request_key}, ["rental_project", "actor", "request_payload", "batch_id"],
            as_dict=True, for_update=True,
        )
        if existing:
            if existing.rental_project != project or existing.actor != actor_id or existing.request_payload != request_payload:
                frappe.throw("Scan request ID already used for a different action")
            names = frappe.db.get_values("Rental Event", {"batch_id": existing.batch_id}, "name",
                                         order_by="creation asc", for_update=True)
            return {"batch_id": existing.batch_id, "events": [r[0] for r in names], "existing": True}
    if gate and event_type in (domain.EVENT_ISSUE, domain.EVENT_EXTEND):
        comp = _project_compliance(project, extended_until=extended_until, dispatch=True)
        issues = comp["blocking_issues"] if event_type == domain.EVENT_ISSUE else (
            [comp["coi"]["message"]] if comp["coi"]["blocking"] else []
        )
        if issues:
            frappe.throw("Dispatch or extension blocked: " + "; ".join(issues), frappe.ValidationError)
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
        normalised["seal_number"] = spec.get("seal_number")
        memory.append(normalised)
        planned.append(normalised)
    if not planned:
        frappe.throw("Nothing to record. Check issued and on-hire quantities.")
    if request_key:
        planned[0].update(request_key=request_key, request_payload=request_payload)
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
                "seal_number": row.get("seal_number"),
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
    return move_gear_list_status(gear_list, prep_status)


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
            "kit_component": 0 if item["is_primary"] else 1,
            "show_on_customer_documents": item.get("show_on_customer_documents", 1),
            "returnable": item.get("returnable", 1),
            "is_locked": item.get("is_locked", 0 if item["is_primary"] else 1),
            "allow_removal": item.get("allow_removal", 0),
            "shortage_severity": item.get("shortage_severity") or "Blocking",
        }
        if not item["is_primary"] and primary_line_name:
            doc_data["parent_rental_line"] = primary_line_name
            # A catalogue combination may have already reserved this accessory.
            existing = frappe.db.get_value("Rental Line", {
                "parent_rental_line": primary_line_name, "item_code": item["item_code"], "kit_component": 1,
            }, ["name", "qty"], as_dict=True)
            if existing:
                if domain.qty(existing.qty) != domain.qty(item["qty"]):
                    frappe.throw("Kit template and catalogue quantities differ for " + item["item_code"])
                created.append(existing.name)
                continue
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
    summary = _financials(rental_project, lines, _events)
    prices = {r["rental_line"]: r for r in summary["baseline_rows"]}
    lists_by_name = {gl["name"]: gl for gl in gear_lists}
    items = []
    for line in sorted(lines, key=lambda l: (domain.list_path(l["gear_list"], lists_by_name), l.get("item_code") or "")):
        if domain.is_comment_line(line) or not line.get("item_code"):
            continue
        if line.get("kit_component") and not int(line.get("show_on_customer_documents") or 0):
            continue
        path = domain.list_path(line["gear_list"], lists_by_name)
        charge_days = prices[line["name"]]["charge_days"]
        rate = round(float(line.get("daily_rate") or 0) * charge_days, 2)
        items.append(
            {
                "item_code": line["item_code"],
                "item_name": line.get("item_name"),
                "description": quotes.quotation_description(path, line, charge_days),
                "qty": domain.qty(line["qty"]),
                "rate": rate,
                "discount_percentage": float(line.get("discount_pct") or 0),
                "warehouse": line.get("warehouse") or proj.warehouse,
            }
        )
    items.extend(_charge_items(summary))
    if not items:
        frappe.throw("Add billable equipment or services before creating a Quotation")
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


def _project_invoices(proj, lock=False):
    """Include older header/milestone links and every newer draft. Never count a link twice."""
    legacy = {row.sales_invoice for row in proj.invoice_moments if row.sales_invoice}
    if proj.sales_invoice:
        legacy.add(proj.sales_invoice)
    filters = [{"av_rental_project": proj.name}]
    if legacy:
        filters.append({"name": ["in", sorted(legacy)]})
    found = {}
    for where in filters:
        rows = frappe.db.get_values(
            "Sales Invoice", {**where, "docstatus": ["<", 2]},
            ["name", "docstatus", "net_total", "grand_total", "outstanding_amount",
             "customer", "company", "currency", "av_rental_project"],
            as_dict=True, for_update=lock,
        )
        for inv in rows:
            if (inv.customer != proj.customer or inv.company != proj.company or inv.currency != proj.currency
                    or (inv.av_rental_project and inv.av_rental_project != proj.name)):
                frappe.throw("Reconcile inconsistent project invoice links before billing")
            found[inv.name] = inv
    return found


def _charge_items(summary):
    return [{"item_code": r["item_code"], "description": r["description"], "qty": r["qty"], "rate": r["rate"]}
            for r in summary["charge_rows"]]


def _check_invoice_items(summary):
    for group in ("baseline_rows", "extension_rows", "damage_rows", "missing_rows"):
        if any(row["amount"] and not row.get("item_code") for row in summary[group]):
            frappe.throw("Map every billable line to an ERPNext Item before invoicing")


def _draft_invoice(proj, items, expected_net):
    invoice = frappe.get_doc({
        "doctype": "Sales Invoice", "av_rental_project": proj.name, "customer": proj.customer,
        "company": proj.company, "currency": proj.currency, "posting_date": nowdate(),
        "items": items,
    })
    invoice.insert()
    if round(float(invoice.net_total), 2) != round(expected_net, 2):
        frappe.throw("ERPNext draft net total differs from the intended rental charge. Review pricing and taxes.")
    return invoice


@frappe.whitelist()
def create_sales_invoice_from_project(
    rental_project: str,
    include_extensions: int = 1,
    include_damage_charges: int = 1,
):
    """Create a draft ERPNext Sales Invoice covering hire, extensions, and billable repairs."""
    _require_perm("Rental Project", "write", rental_project)
    _require_perm("Sales Invoice", "create")
    proj = frappe.get_doc("Rental Project", rental_project, for_update=True)
    if _project_invoices(proj, lock=True):
        frappe.throw("Project already has invoices. Use final billing to deduct prior amounts.")
    summary = project_financial_summary(rental_project)
    _check_invoice_items(summary)
    items = []
    for row in summary["baseline_rows"]:
        if not row.get("item_code"):
            continue
        rate = row["amount"] / row["qty"]
        items.append(
            {
                "item_code": row["item_code"],
                "description": f"Hire: {row['item_name'] or row['item_code']} ({row['charge_days']:g} charge days)",
                "qty": row["qty"],
                "rate": rate,
            }
        )
    if int(include_extensions or 0):
        for row in summary["extension_rows"]:
            items.append(
                {
                    "item_code": row["item_code"],
                    "description": f"Extension surcharge ({row['extra_charge_days']:g} extra charge days)",
                    "qty": row["extended_qty"],
                    "rate": row["amount"] / row["extended_qty"],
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
    for row in summary["missing_rows"]:
        items.append({"item_code": row["item_code"], "description": "Unrecovered equipment",
                      "av_loss_event": row["loss_event"],
                      "qty": row["qty"], "rate": row["unit_replacement_value"]})
    items.extend(_charge_items(summary))
    if not items:
        frappe.throw("No billable lines found on this Rental Project")
    if summary["waiver_total"]:
        items.append({"item_code": items[0]["item_code"], "description": "Loss & Damage Waiver",
                      "qty": 1, "rate": summary["waiver_total"]})
    expected = summary["grand_total"]
    if not int(include_extensions or 0):
        expected -= summary["extension_total"]
    if not int(include_damage_charges or 0):
        expected -= summary["damage_total"]
    invoice = _draft_invoice(proj, items, expected)
    frappe.db.set_value("Rental Project", rental_project, "sales_invoice", invoice.name, update_modified=False)
    return {"sales_invoice": invoice.name, "summary": summary}


@frappe.whitelist(methods=["POST"])
def create_purchase_order_from_sub_hire(sub_hire_order: str):
    """Create a draft ERPNext Purchase Order for a partner sub-hire supplier."""
    _require_perm("Sub Hire Order", "write", sub_hire_order)
    _require_perm("Purchase Order", "create")
    sh = frappe.get_doc("Sub Hire Order", sub_hire_order, for_update=True)
    if sh.purchase_order:
        _require_perm("Purchase Order", "read", sh.purchase_order)
        return {"purchase_order": sh.purchase_order, "existing": True}
    if sh.status in ("Cancelled", "Returned to Supplier"):
        frappe.throw("Cannot order against a closed sub-hire")
    if sh.partner_rental_house:
        linked = frappe.db.get_value("Partner Rental House", sh.partner_rental_house, "supplier")
        if linked and linked != sh.supplier:
            frappe.throw("The pickup branch belongs to a different supplier")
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
    frappe.db.set_value("Sub Hire Order", sub_hire_order, "purchase_order", po.name)
    return {"purchase_order": po.name, "existing": False}


@frappe.whitelist(methods=["POST"])
def create_purchase_order_from_lease(lease_agreement: str, period_start: str | None = None):
    """Create a draft Purchase Order for the requested or current lease period.

    ERPNext Subscription is customer billing. This lease is a supplier cost, so
    each started period becomes a draft Purchase Order for accounts to review.
    """
    _require_perm("Supplier Lease Agreement", "write", lease_agreement)
    _require_perm("Purchase Order", "create")
    doc = frappe.get_doc("Supplier Lease Agreement", lease_agreement, for_update=True)
    if doc.status not in ("Confirmed", "Received"):
        frappe.throw("Confirm or receive the lease before posting a period cost")
    as_of = now_datetime()
    periods = leases.billing_periods(
        doc.start_date,
        doc.end_date,
        doc.billing_period,
        doc.rate_per_period,
        as_of=as_of,
    )
    # Closed-term forecasts include future periods. Only bill started periods.
    periods = [p for p in periods if p["period_start"] <= as_of]
    if not periods:
        frappe.throw("No billing period has started")
    chosen = periods[-1]
    if period_start:
        wanted = domain.parse_dt(period_start)
        match = [row for row in periods if row["period_start"] == wanted]
        if not match:
            frappe.throw("That billing period has not started")
        chosen = match[0]
    schedule_date = chosen["period_start"].strftime("%Y-%m-%d")
    # The agreement lock serializes writers. Use a current read even if permission
    # checks established a database snapshot before we acquired the lock.
    prior = frappe.db.get_value(
        "Purchase Order",
        {"av_supplier_lease": doc.name, "av_lease_period_start": schedule_date, "docstatus": ["!=", 2]},
        "name", for_update=True,
    )
    if prior:
        _require_perm("Purchase Order", "read", prior)
        return {"purchase_order": prior, "period_start": schedule_date, "existing": True}
    total_qty = sum(domain.qty(row.qty) for row in doc.items) or 1
    unit_rate = round(float(doc.rate_per_period or 0) / total_qty, 2)
    items = []
    for row in doc.items:
        items.append(
            {
                "item_code": row.item_code,
                "qty": domain.qty(row.qty),
                "rate": unit_rate,
                "schedule_date": schedule_date,
                "description": (
                    f"Lease {doc.name} {doc.billing_period} "
                    f"{chosen['period_start']} to {chosen['period_end']}"
                ),
            }
        )
    po = frappe.get_doc(
        {
            "doctype": "Purchase Order",
            "supplier": doc.supplier,
            "av_supplier_lease": doc.name,
            "av_lease_period_start": schedule_date,
            "company": doc.company,
            "transaction_date": nowdate(),
            "schedule_date": schedule_date,
            "items": items,
        }
    )
    po.insert()
    frappe.db.set_value("Supplier Lease Agreement", lease_agreement, "purchase_order", po.name)
    return {"purchase_order": po.name, "period_start": schedule_date, "amount": chosen["amount"]}


def remind_supplier_leases():
    """Daily: flag leases whose renewal reminder or return due date has arrived."""
    if not frappe.db.exists("DocType", "Supplier Lease Agreement"):
        return
    today = nowdate()
    rows = frappe.get_all(
        "Supplier Lease Agreement",
        filters={"status": ["in", ["Confirmed", "Received"]]},
        fields=["name", "renewal_reminder_on", "return_due_on", "last_reminder_on", "supplier"],
    )
    for row in rows:
        due = False
        for field in ("renewal_reminder_on", "return_due_on"):
            stamp = row.get(field)
            if stamp and str(stamp)[:10] <= today:
                due = True
        if not due or str(row.get("last_reminder_on") or "") == today:
            continue
        frappe.get_doc(
            {
                "doctype": "ToDo",
                "description": f"Supplier lease {row.name} ({row.supplier}) needs renewal or return follow-up",
                "reference_type": "Supplier Lease Agreement",
                "reference_name": row.name,
                "status": "Open",
            }
        ).insert()
        frappe.db.set_value("Supplier Lease Agreement", row.name, "last_reminder_on", today, update_modified=False)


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
        "Power & Distribution",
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
        products_by_code = catalog_products.product_map(manifest=photo_manifest)
        prod_meta = frappe.get_meta("Gear Product Reference")
        has_photo_fields = prod_meta.has_field("photo_status")
        for product in catalog_products.GEAR_PRODUCTS:
            code = product["product_code"]
            photo = products_by_code[code]
            if not frappe.db.exists("Gear Product Reference", code):
                group_name = product.get("default_item_group")
                doc_data = {
                    "doctype": "Gear Product Reference",
                    **{
                        k: v
                        for k, v in product.items()
                        if k not in {"companions", "set_contents", "spare_parts", "assembly_components"}
                    },
                    "default_item_group": (
                        group_name
                        if group_name and frappe.db.exists("Item Group", group_name)
                        else None
                    ),
                    # Companion product links are written after every product exists.
                    "companions": [],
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
                if prod_meta.has_field("rental_reference_url"):
                    doc_data["rental_reference_url"] = (
                        product.get("rental_reference_url")
                        or products_by_code.get(code, {}).get("rental_reference_url")
                        or ""
                    )
                if prod_meta.has_field("set_contents"):
                    # Child links are written after every product exists.
                    doc_data["is_combination"] = 0
                    doc_data["set_contents"] = []
                if prod_meta.has_field("default_shortage_severity"):
                    doc_data["default_shortage_severity"] = (
                        products_by_code.get(code, {}).get("default_shortage_severity") or "Blocking"
                    )
                if prod_meta.has_field("spare_parts"):
                    category = catalog.item_type_map().get(product.get("item_type"), {}).get("category") or ""
                    doc_data["spare_parts"] = catalog_products.spare_parts_for(product, category)
                frappe.get_doc(doc_data).insert(ignore_permissions=True)
                counts["product_references_created"] += 1
            else:
                if prod_meta.has_field("default_shortage_severity"):
                    current = frappe.db.get_value("Gear Product Reference", code, "default_shortage_severity")
                    wanted = products_by_code.get(code, {}).get("default_shortage_severity") or "Blocking"
                    if current != wanted:
                        frappe.db.set_value(
                            "Gear Product Reference",
                            code,
                            "default_shortage_severity",
                            wanted,
                            update_modified=False,
                        )
            if frappe.db.exists("Gear Product Reference", code) and prod_meta.has_field("packed_dims_unverified"):
                packed = products_by_code.get(code) or {}
                updates = {}
                for field in (
                    "packed_length_cm",
                    "packed_width_cm",
                    "packed_height_cm",
                    "packed_weight_kg",
                    "packed_dims_source_url",
                    "packed_dims_unverified",
                    "stackable",
                    "can_lie_horizontal",
                    "must_stay_upright",
                    "fragile",
                    "nests_with_same_item",
                    "nesting_factor",
                    "long_item_length_cm",
                    "two_person_lift",
                    "handling_notes",
                    "packed_data_tier",
                    "estimated_packed_length_cm",
                    "estimated_packed_width_cm",
                    "estimated_packed_height_cm",
                    "estimated_packed_weight_kg",
                    "estimated_source_type",
                    "estimated_basis",
                    "estimated_source_url",
                    "datasheet_url",
                    "weight_data_tier",
                    "weight_source_url",
                    "dimensions_source_url",
                    "calculated_weight_kg",
                    "cable_kg_per_m",
                    "connector_end_a_kg",
                    "connector_end_b_kg",
                    "weight_formula",
                    "weight_formula_sources",
                    "ip_rating",
                    "weight_kg",
                    "dimensions_cm",
                    "manual_url",
                    "product_url",
                    "power_watts",
                    "voltage_input",
                    "mount_standard",
                    "color_temp_range",
                    "key_specs",
                ):
                    if prod_meta.has_field(field) and packed.get(field) not in (None, ""):
                        updates[field] = packed.get(field)
                if updates:
                    frappe.db.set_value("Gear Product Reference", code, updates, update_modified=False)
            if frappe.db.exists("Gear Product Reference", code) and has_photo_fields:
                existing_img = frappe.db.get_value("Gear Product Reference", code, "image")
                photo_updates = {}
                if photo["photo_source_url"]:
                    photo_updates["photo_source_url"] = photo["photo_source_url"]
                if photo["image"] and not existing_img:
                    photo_updates["image"] = photo["image"]
                    photo_updates["photo_status"] = photo["photo_status"]
                elif photo["image"] and str(photo["image"]).startswith("/assets/av_rental/product_images/"):
                    photo_updates["image"] = photo["image"]
                    photo_updates["photo_status"] = photo["photo_status"]
                if photo_updates:
                    frappe.db.set_value(
                        "Gear Product Reference",
                        code,
                        photo_updates,
                        update_modified=False,
                    )

            if int(create_items or 0):
                linked = frappe.db.get_value("Gear Product Reference", code, "linked_item")
                if not linked:
                    res = create_item_from_product_reference(code)
                    if not res.get("existing"):
                        counts["items_created"] += 1
                    linked = frappe.db.get_value("Gear Product Reference", code, "linked_item")
                if linked and frappe.db.exists("Item", linked):
                    item_meta = frappe.get_meta("Item")
                    item_updates = {}
                    if item_meta.has_field("av_product_url"):
                        item_updates["av_product_url"] = (products_by_code.get(code) or {}).get("product_url") or ""
                    if item_meta.has_field("av_image_source_url") and photo.get("photo_source_url"):
                        item_updates["av_image_source_url"] = photo["photo_source_url"]
                    if photo.get("image") and item_meta.has_field("image"):
                        current_image = frappe.db.get_value("Item", linked, "image") or ""
                        if (not current_image) or str(photo["image"]).startswith("/assets/av_rental/product_images/"):
                            item_updates["image"] = photo["image"]
                    if item_updates:
                        frappe.db.set_value("Item", linked, item_updates, update_modified=False)

        if prod_meta.has_field("companions"):
            addon_suggestions = __import__(
                "av_rental.catalog_kit_visibility", fromlist=["default_addon_suggestions"]
            ).default_addon_suggestions
            for product in catalog_products.GEAR_PRODUCTS:
                code = product["product_code"]
                if not frappe.db.exists("Gear Product Reference", code):
                    continue
                rows = [dict(c) for c in product.get("companions", ())] or [
                    dict(c) for c in addon_suggestions(products_by_code.get(code) or product)
                ]
                if not rows:
                    continue
                doc = frappe.get_doc("Gear Product Reference", code)
                if doc.get("companions"):
                    continue
                for row in rows:
                    ref = (row.get("companion_product") or "").strip()
                    if ref and not frappe.db.exists("Gear Product Reference", ref):
                        row["companion_product"] = None
                    doc.append("companions", row)
                doc.save(ignore_permissions=True)

        if prod_meta.has_field("set_contents"):
            for product in catalog_products.GEAR_PRODUCTS:
                code = product["product_code"]
                contents = catalog_products.set_contents_for(code)
                if not contents or not frappe.db.exists("Gear Product Reference", code):
                    continue
                doc = frappe.get_doc("Gear Product Reference", code)
                doc.is_combination = 1
                doc.set("set_contents", [])
                for row in contents:
                    doc.append("set_contents", dict(row))
                if prod_meta.has_field("default_shortage_severity"):
                    product = products_by_code.get(code) or {}
                    doc.default_shortage_severity = product.get("default_shortage_severity") or "Blocking"
                doc.save(ignore_permissions=True)

        if frappe.db.exists("DocType", "Gear Kit"):
            from av_rental.catalog_products_power import POWER_KITS, POWER_SET_CONTENTS

            counts["power_kits_created"] = 0
            for kit in POWER_KITS:
                if frappe.db.exists("Gear Kit", kit["kit_code"]):
                    continue
                kit_items = []
                missing_item = False
                from av_rental.catalog_set_contents import set_contents_for

                for row in set_contents_for(kit["package_product"]):
                    item_code = row["component_product"]
                    if not frappe.db.exists("Item", item_code):
                        missing_item = True
                        break
                    kit_items.append(
                        {
                            "item_code": item_code,
                            "qty": row["qty"],
                            "is_primary": row.get("is_primary") or 0,
                            "notes": row.get("notes") or "",
                            "show_on_customer_documents": int(row.get("show_on_customer_documents") or 0),
                            "returnable": int(row.get("returnable") or 0),
                            "is_locked": int(row.get("is_locked") or 0),
                            "allow_removal": int(row.get("allow_removal") or 0),
                            "shortage_severity": row.get("shortage_severity") or "Blocking",
                        }
                    )
                if missing_item or not kit_items:
                    continue
                frappe.get_doc(
                    {
                        "doctype": "Gear Kit",
                        "kit_code": kit["kit_code"],
                        "kit_name": kit["kit_name"],
                        "category": kit["category"],
                        "description": kit["description"],
                        "items": kit_items,
                    }
                ).insert(ignore_permissions=True)
                counts["power_kits_created"] += 1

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
            "av_image_source_url",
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
    _require_perm("Rental Hold", "read", ignore_hold_name or None)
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
    visible = set(frappe.get_list(
        "Rental Hold", filters={"status": ["in", list(holds.OPEN_STATUSES)]}, pluck="name", limit_page_length=0,
    ))
    for item in report["items"]:
        item["challengeable_holds"] = [ch for ch in item["challengeable_holds"] if ch["hold_name"] in visible]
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
    fulfilment_method: str = "",
    delivery_address: str = "",
):
    """Create a temporary Rental Hold (pencil) for requested gear items."""
    _require_perm("Rental Hold", "create")
    hours = float(expires_in_hours)
    if not 0 < hours <= 8760:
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
    expires_at = holds.default_expiry(now_datetime(), float(expires_in_hours))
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
            "fulfilment_method": fulfilment_method,
            "delivery_address": delivery_address,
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
    hours = float(challenge_hours)
    if not 0 < hours <= 720:
        frappe.throw("challenge_hours must be between 0 and 720", frappe.ValidationError)
    doc = frappe.get_doc("Rental Hold", rental_hold, for_update=True)
    try:
        plan = holds.challenge_plan(
            doc.as_dict(),
            challenger_customer,
            now_datetime(),
            challenge_hours=float(challenge_hours),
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
    doc = frappe.get_doc("Rental Hold", rental_hold, for_update=True)
    if doc.status not in holds.OPEN_STATUSES:
        frappe.throw(f"Cannot extend a hold with status {doc.status!r}")
    new_exp = domain.parse_dt(new_expires_at)
    now_dt = now_datetime()
    if holds.is_hold_expired(doc.as_dict(), now_dt):
        frappe.throw("Cannot extend an expired hold")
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
    doc = frappe.get_doc("Rental Hold", rental_hold, for_update=True)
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
    hold = frappe.get_doc("Rental Hold", rental_hold, for_update=True)
    if hold.converted_project:
        return {
            "rental_hold": hold.name,
            "rental_project": hold.converted_project,
            "existing": True,
        }
    if hold.status not in holds.OPEN_STATUSES:
        frappe.throw(f"Cannot convert a hold with status {hold.status!r}")

    # Serialize confirmation on inventory in a consistent order, including competing holds.
    for code in sorted({row.item_code for row in hold.items}):
        frappe.db.get_value("Item", code, "name", for_update=True)
    if holds.is_hold_expired(hold.as_dict(), now_datetime()):
        frappe.throw("Cannot convert an expired hold")
    codes = sorted({row.item_code for row in hold.items})
    bookings, supply, quarantine, active = _availability_context(warehouse=hold.warehouse, confirming_items=codes)
    conflicts = holds.assess_hold_request(
        [row.as_dict() for row in hold.items], _stock_by_item(codes, hold.warehouse), bookings, active,
        supply, quarantine, hold.hold_start, hold.hold_end, as_of=now_datetime(), ignore_hold_name=hold.name,
    )
    if conflicts["recommended_priority"] != holds.PRIORITY_FIRST:
        frappe.throw("Resolve inventory shortages and competing first holds before confirming")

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
            "fulfilment_method": hold.fulfilment_method,
            "delivery_address": hold.delivery_address,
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
    hold.flags.rental_validation = VALIDATED_INSERT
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
        current = frappe.db.get_value("Rental Hold", item["name"], ["status", "expires_at"], as_dict=True, for_update=True)
        if not current or not holds.is_hold_expired(current, ref):
            continue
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
                    {"barcode": barcodes.generate_item_barcode(code)},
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
                "sealed": bool(udoc.seal_number),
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
                "sealed": bool(udoc.seal_number),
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
        if len(candidates) != 1:
            return {"ok": False, "error": "Several lines match. Select the specific rental line instead."}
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
def commit_scan_batch(gear_list: str, mode: str, scans, reason: str = "", request_id: str | None = None):
    """Commit a worker scan checkout/check-in batch as immutable Rental Events."""
    _require_event_create()
    _require_perm("Gear List", "read", gear_list)
    entries = _as_list(scans)
    actions = {"issue": domain.EVENT_ISSUE, "return": domain.EVENT_RETURN,
               "found": domain.EVENT_FOUND, "missing": domain.EVENT_MISSING}
    if mode not in actions:
        frappe.throw("Unsupported scan mode")
    specs = []
    seen = set()
    bulk = {}
    for entry in entries:
        row = frappe.parse_json(entry) if isinstance(entry, str) else entry
        line = row.get("rental_line")
        amount = domain.qty(row.get("qty", 1))
        if not line or amount <= 0:
            frappe.throw("Each scan needs a line and a positive quantity")
        serial = (row.get("serial_no") or "").strip().upper()
        if serial:
            if serial in seen or amount != 1 or custody.serials(serial) != [serial]:
                frappe.throw("Scan each serial exactly once")
            seen.add(serial)
            specs.append({"rental_line": line, "qty": 1, "serial_numbers": serial,
                          "seal_number": (row.get("seal_number") or "").strip().upper()})
        else:
            bulk[line] = domain.qty(bulk.get(line, 0) + amount)
    specs.extend({"rental_line": line, "qty": q} for line, q in bulk.items())
    if not specs:
        frappe.throw("No scanned items to commit")
    if mode == "return":
        from av_rental.catalog_kit_visibility import missing_returnables

        scanned = {
            frappe.db.get_value("Rental Line", spec["rental_line"], "item_code")
            for spec in specs
        }
        expected = frappe.get_all(
            "Rental Line",
            filters={"gear_list": gear_list, "returnable": 1},
            fields=["item_code", "returnable"],
        )
        missing = missing_returnables(expected, {code for code in scanned if code})
        if missing:
            frappe.msgprint("Missing returnable kit components: " + ", ".join(missing), indicator="orange", alert=True)
    try:
        key = str(UUID(request_id)) if request_id else None
    except ValueError:
        frappe.throw("Invalid scan request ID")
    return _apply(_project_of_list(gear_list), specs, actions[mode], reason or f"Scanner batch ({mode})",
                  "Gear List", [gear_list], request_key=key)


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
        lines = frappe.get_all("Rental Line", filters={"gear_list": gl.name}, fields=["item_code", "item_name", "qty"])
        codes = [line.item_code for line in lines if line.item_code]
        registered = {}
        if codes:
            for row in frappe.get_all("Item Barcode", filters={"parenttype": "Item", "parent": ["in", codes]},
                                      fields=["parent", "barcode"], order_by="idx asc"):
                registered.setdefault(row.parent, row.barcode)
        for line in lines:
            if not line.item_code:
                continue
            ib = registered.get(line.item_code) or barcodes.generate_item_barcode(line.item_code)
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


def _can_read_crew_cost():
    return frappe.session.user == "Administrator" or bool({"Rental Manager", "System Manager"} & set(frappe.get_roles()))


def _profit(project, summary, include_crew):
    filters = {"rental_project": project}
    orders = frappe.get_all("Sub Hire Order", filters=filters,
                            fields=["status", "qty", "supplier_rate", "needed_from", "needed_until"])
    tickets = frappe.get_all("Gear Maintenance Ticket", filters=filters, fields=["repair_cost"])
    shifts = frappe.get_all("Rental Crew Assignment", filters=filters,
                            fields=["status", "start_at", "end_at", "day_rate"]) if include_crew else []
    result = pricing.projected_profit(summary, orders, tickets, shifts)
    if not include_crew:
        result.pop("crew_cost")
    return result


@frappe.whitelist()
def project_profit(rental_project: str):
    _require_roles({"Rental Manager", "System Manager"}, "Manager access required for crew costs")
    return _profit(rental_project, project_financial_summary(rental_project), include_crew=True)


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

    projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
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
    include_crew = _can_read_crew_cost()
    for proj in projects:
        summary = project_financial_summary(proj["name"])
        invoices = _project_invoices(frappe.get_doc("Rental Project", proj["name"]))
        posted = [inv for inv in invoices.values() if inv.docstatus == 1]
        invoiced = sum(float(inv.grand_total) for inv in posted)
        outstanding = sum(float(inv.outstanding_amount) for inv in posted)
        collected = max(0.0, round(invoiced - outstanding, 2))

        profit = _profit(proj["name"], summary, include_crew=include_crew)
        net_cashflow = round(collected - profit["total_cost"], 2)
        rows.append(
            {
                "rental_project": proj["name"],
                "project_title": proj["project_title"],
                "customer": proj["customer"],
                "project_status": proj["project_status"],
                "account_manager": proj.get("account_manager") or "",
                "client_po_number": proj.get("client_po_number") or "",
                **profit,
                "invoiced_amount": invoiced,
                "collected_cash": collected,
                "receivables_outstanding": outstanding,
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
    projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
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

    projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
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
    return _project_compliance(rental_project)


def _project_compliance(rental_project, extended_until=None, dispatch=False):
    proj = frappe.get_doc("Rental Project", rental_project)
    gear_lists, lines, events = _snapshot(rental_project)
    summary = project_financial_summary(rental_project)
    # Dispatch validates the actual event serials under lock. A project preview
    # only considers explicitly assigned units, never every unit of the same SKU.
    assigned = {s for line in lines for s in custody.serials(line.get("serial_no"))}
    units = frappe.get_all("Rental Unit", filters={"serial_no": ["in", sorted(assigned)]},
                           fields=UNIT_FIELDS) if assigned and not dispatch else []
    values = proj.as_dict()
    ends = [proj.planned_end, extended_until, *(e.get("extended_until") for e in events),
            *(line.get("planned_in") for line in lines if not domain.is_comment_line(line))]
    values["planned_end"] = max((domain.parse_dt(end) for end in ends if end), default=None)
    if values.get("security_deposit_required") and values.get("deposit_status") != compliance.DEPOSIT_REFUNDED:
        authorizations = frappe.db.get_values(
            "Rental Deposit Hold",
            {"rental_project": rental_project, "currency": proj.currency, "status": "Authorized",
             "provider": "stripe", "authorization_expires_at": [">", now_datetime()]},
            ["amount", "external_intent_id"], as_dict=True, for_update=dispatch,
        )
        # An ambiguous reference (even across projects or statuses) is not evidence of funds.
        ids = {row.external_intent_id for row in authorizations if (row.external_intent_id or "").strip()}
        counts = Counter(
            row[0] for row in frappe.db.get_values(
                "Rental Deposit Hold", {"provider": "stripe", "external_intent_id": ["in", sorted(ids)]},
                "external_intent_id", for_update=dispatch,
            )
        ) if ids else Counter()
        held = sum(float(row.amount) for row in authorizations if counts[row.external_intent_id] == 1)
        values["security_deposit_received"] = float(proj.security_deposit_received or 0) + held

    gl_rows = []
    gl_meta = frappe.get_meta("Gear List")
    has_payload = gl_meta.has_field("max_payload_kg")
    for gl in gear_lists:
        row = dict(gl)
        if has_payload:
            row["max_payload_kg"] = float(frappe.db.get_value("Gear List", gl["name"], "max_payload_kg") or 0)
        if gl.get("fleet_vehicle"):
            vehicle = frappe.get_doc("Rental Vehicle", gl.fleet_vehicle)
            row["max_payload_kg"] = 0 if vehicle.disabled else vehicle.max_payload_kg
        gl_rows.append(row)

    try:
        return compliance.assess_project_compliance(
            values,
            gl_rows,
            lines,
            units=units,
            as_of=nowdate(),
            baseline_hire=float(summary.get("baseline_total") or 0),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)


@frappe.whitelist()
def project_pat_pack(rental_project: str):
    """Return current PAT records for outstanding project issues, without unit notes or costs."""
    from av_rental.pat import inspection_rows

    _require_perm("Rental Project", "read", rental_project)
    _require_perm("Rental Unit", "read")
    lists, lines, events = _load_project_rows(rental_project)
    serials = sorted({code for event in events if event["event_type"] == domain.EVENT_ISSUE
                      for code in custody.serials(event.get("serial_numbers"))})
    units = frappe.get_list(
        "Rental Unit", filters={"serial_no": ["in", serials]},
        fields=["item_code", "serial_no", "inspection_type", "inspection_status",
                "last_inspection_date", "next_inspection_due"], limit_page_length=0,
    ) if serials else []
    today = nowdate()
    return {
        "project": rental_project,
        "title": frappe.db.get_value("Rental Project", rental_project, "project_title"),
        "as_of": str(today),
        "rows": inspection_rows(lists, lines, events, units, today),
    }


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
    projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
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
        frappe.get_list(
            "Sub Hire Order", limit_page_length=0,
            filters={"status": ["in", ["Confirmed", "Received"]]},
            fields=["item_code", "qty", "status", "supplier_rate", "needed_from", "needed_until"],
        )
        if frappe.has_permission("Sub Hire Order", "read")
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


# ---------------------------------------------------------------------------
# v2 Ported Features: Workshop Onboarding & Turnaround, Admin-Only Library,
# Department Grouping, Partner Sub-Rentals & Route Planning, QC, RFID & RMA
# ---------------------------------------------------------------------------

def _load_turnaround_settings() -> dict:
    if not frappe.db.exists("DocType", "AV Rental Settings"):
        return {"default_turnaround_hours": 0, "category_turnaround_hours": {}, "sku_turnaround_hours": {}}
    doc = frappe.get_single("AV Rental Settings")
    cat_map: dict[str, int] = {}
    sku_map: dict[str, int] = {}
    for row in doc.get("turnaround_rules") or []:
        hrs = max(0, int(row.turnaround_hours or 0))
        if row.scope_type == "Item" and row.item_code:
            sku_map[row.item_code] = hrs
        elif row.scope_type == "Category" and row.category:
            cat_map[row.category] = hrs
    return {
        "onboarding_completed": bool(doc.onboarding_completed),
        "company_display_name": doc.company_display_name or "",
        "primary_warehouse": doc.primary_warehouse or "",
        "default_turnaround_hours": max(0, int(doc.default_turnaround_hours or 0)),
        "category_turnaround_hours": cat_map,
        "sku_turnaround_hours": sku_map,
    }


@frappe.whitelist()
def get_workshop_settings():
    """Return workshop onboarding state and return-to-shelf turnaround rules."""
    _require_roles({"System Manager", "Rental Manager", "Warehouse Technician", "Service Technician", "Sales User"}, "Your role does not permit this operation")
    return _load_turnaround_settings()


@frappe.whitelist()
def apply_power_profile(profile: str, long_run_standard: str = "P17", domestic_max_watts: float = 2300, band_16_max_watts: float = 3680, band_32_max_watts: float = 7360):
    """Save the power-standard profile and load-band thresholds used for cable suggestions."""
    _require_roles({"System Manager", "Rental Manager"}, "Your role does not permit this operation")
    from av_rental.catalog_power_profiles import PROFILES

    if profile not in PROFILES:
        frappe.throw("Unknown power profile")
    if long_run_standard not in {"P17", "Marechal"}:
        frappe.throw("Long-run standard must be P17 or Marechal")
    doc = frappe.get_single("AV Rental Settings")
    doc.power_profile = profile
    doc.long_run_standard = long_run_standard
    doc.domestic_max_watts = float(domestic_max_watts)
    doc.band_16_max_watts = float(band_16_max_watts)
    doc.band_32_max_watts = float(band_32_max_watts)
    doc.power_profile_confirmed = 1
    doc.save()
    return {"power_profile": profile, "long_run_standard": long_run_standard}


@frappe.whitelist()
def suggest_fixture_feeder(product_code: str, long_run: int = 0):
    """Return the default inlet and feeder cable for a fixture under the active power profile."""
    _require_perm("Gear Product Reference", "read", product_code)
    from av_rental.catalog_power_profiles import connector_for_watts, feeder_for_watts
    from av_rental.catalog_connectors import connector_label

    product = frappe.get_doc("Gear Product Reference", product_code)
    settings = frappe.get_single("AV Rental Settings")
    bands = {
        "domestic_max_watts": settings.domestic_max_watts,
        "band_16_max_watts": settings.band_16_max_watts,
        "band_32_max_watts": settings.band_32_max_watts,
    }
    long_run_flag = bool(int(long_run or 0)) and (settings.long_run_standard == "Marechal")
    watts = float(product.power_watts or 0)
    override = (product.get("inlet_connector_override") or "").strip()
    inlet = override or connector_label(
        connector_for_watts(watts, settings.power_profile or "France/EU", long_run_flag, bands)
    )
    return {
        "product_code": product_code,
        "inlet_connector": inlet,
        "feeder_cable": feeder_for_watts(watts, settings.power_profile or "France/EU", long_run_flag, bands),
        "overridden": bool(override),
    }


@frappe.whitelist()
def apply_workshop_preset(preset: str):
    """Stock a curated starter set of Master Library SKUs into the workshop (Admin / Rental Manager only)."""
    _require_roles({"System Manager", "Rental Manager"}, "Your role does not permit this operation")
    presets = {
        "camera_house": (
            ("CAM-ARRI-ALEXA35", 2), ("CAM-SONY-VENICE2-8K", 2), ("CAM-SONY-FX6", 4),
            ("LNS-COOKE-S4I-SET6", 2), ("LNS-ZEISS-SUPREME-SET6", 1), ("SUP-OCON-2575D", 3),
            ("FIZ-ARRI-HI5", 2), ("VD-SHD-CINE13", 3), ("VD-TER-BOLT6-XT1500", 2),
        ),
        "lighting_grip": (
            ("LT-ARRI-S60C", 8), ("LT-ARRI-M40", 4), ("LT-APU-LS1200DPRO", 6),
            ("LT-AST-TITAN-FP1", 24), ("LT-OSR-HMI4000", 6), ("LT-OSR-HPL750", 20),
            ("LT-USH-HPL575", 20), ("GR-KPO-CSTAND40", 24), ("PW-IGD-ONEMAX", 4), ("PW-LEX-SOCA30M", 12),
        ),
        "full_production": (
            ("CAM-ARRI-ALEXA35", 2), ("CAM-SONY-FX6", 4), ("LNS-COOKE-S4I-SET6", 2),
            ("LT-ARRI-S60C", 8), ("LT-AST-TITAN-FP1", 24), ("LT-OSR-HMI4000", 6),
            ("PW-IGD-ONEMAX", 4), ("AU-SD-833", 2), ("AU-SHU-ULXD4Q", 2), ("DRN-DJI-MAVIC3PCINE", 2),
        ),
    }
    if preset not in presets:
        frappe.throw(f"Unknown preset: {preset}")
    count = 0
    for code, qty in presets[preset]:
        if frappe.db.exists("Gear Product Reference", code):
            frappe.db.set_value(
                "Gear Product Reference",
                code,
                {"stocked_in_workshop": 1, "owned_fleet_qty": qty},
            )
            count += 1
    return {"preset": preset, "stocked_count": count}


@frappe.whitelist()
def set_workshop_sku_stock(product_code: str, owned_qty: float, turnaround_hours: int | None = None):
    """Toggle a Master Library SKU in/out of the workshop fleet (Admin / Rental Manager only)."""
    _require_roles({"System Manager", "Rental Manager"}, "Your role does not permit this operation")
    qty = max(0.0, float(owned_qty or 0))
    updates = {"stocked_in_workshop": 1 if qty > 0 else 0, "owned_fleet_qty": qty}
    if turnaround_hours is not None:
        updates["turnaround_hours_override"] = max(0, int(turnaround_hours))
    frappe.db.set_value("Gear Product Reference", product_code, updates)
    return {"product_code": product_code, **updates}


@frappe.whitelist()
def department_catalog(scope: str = "workshop", department: str | None = None, query: str | None = None):
    """Return gear catalog grouped by Department. Master Library requires Admin/Rental Manager."""
    from av_rental import departments

    if scope == "library":
        _require_roles({"System Manager", "Rental Manager"}, "Your role does not permit this operation")
        filters = {}
    else:
        _require_perm("Item", "read")
        filters = {"stocked_in_workshop": 1}

    rows = frappe.get_all(
        "Gear Product Reference",
        filters=filters,
        fields=[
            "product_code", "product_name", "brand", "category", "daily_rate",
            "image", "photo_status", "is_composite_unit",
            "stocked_in_workshop", "owned_fleet_qty", "turnaround_hours_override",
        ],
    )
    settings = _load_turnaround_settings()
    q_low = (query or "").strip().lower()
    enriched = []
    for r in rows:
        if q_low and q_low not in f"{r.product_code} {r.product_name} {r.brand} {r.category}".lower():
            continue
        dept = departments.department_for_category(r.category)
        if department and dept["id"] != department:
            continue
        r["department"] = dept["label"]
        r["turnaround_hours"] = (
            int(r.turnaround_hours_override)
            if r.turnaround_hours_override
            else availability.turnaround_hours_for(settings, r.product_code, r.category or "")
        )
        enriched.append(r)
    return {
        "scope": scope,
        "total": len(enriched),
        "departments": departments.group_by_department(enriched, key_fn=lambda x: x.get("category")),
    }


def _primary_origin_warehouse(warehouse: str | None = None) -> dict:
    if warehouse and frappe.db.exists("Warehouse", warehouse):
        wh = frappe.db.get_value("Warehouse", warehouse, ["name", "av_address", "av_latitude", "av_longitude"], as_dict=True)
        if wh:
            return {
                "id": wh.name,
                "name": wh.name,
                "address": wh.av_address or "",
                "lat": float(wh.av_latitude or 48.9182),
                "lng": float(wh.av_longitude or 2.3578),
            }
    return {"id": "DEP-MAIN", "name": "Main Warehouse", "address": "Paris, FR", "lat": 48.9182, "lng": 2.3578}


@frappe.whitelist()
def list_partner_houses(warehouse: str | None = None):
    """List external partner rental houses with road distance, drive time, and Google Maps URLs."""
    from av_rental import routing

    _require_perm("Partner Rental House", "read")
    origin = _primary_origin_warehouse(warehouse)
    partners = frappe.get_all(
        "Partner Rental House",
        fields=[
            "name", "partner_name", "city", "address", "latitude", "longitude",
            "pickup_open_time", "pickup_close_time", "dock_load_minutes",
            "supports_courier", "courier_transit_hours", "courier_cutoff_hour", "specialties",
        ],
    )
    out = []
    tot_dist = 0.0
    for p in partners:
        d = routing.road_distance_km(origin["lat"], origin["lng"], float(p.latitude or 0), float(p.longitude or 0))
        drv = routing.estimate_drive_minutes(d)
        load = int(p.dock_load_minutes or 20)
        tot_dist += d
        out.append({
            **p,
            "distance_km": d,
            "drive_minutes": drv,
            "round_trip_minutes": drv * 2 + load,
            "maps_url": routing.google_maps_place_url(p.address or "", float(p.latitude or 0), float(p.longitude or 0)),
        })
    out.sort(key=lambda x: x["distance_km"])
    avg = round(tot_dist / len(out), 1) if out else 0.0
    return {"origin": origin, "average_distance_km": avg, "partner_houses": out}


@frappe.whitelist()
def plan_sub_hire_route(sub_hire_names=None, warehouse: str | None = None, departure_time: str | None = None, assigned_crew_ref: str | None = None):
    """Optimize a multi-stop van pickup loop for sub-rentals and check crew schedule conflicts."""
    from av_rental import routing

    _require_roles({"System Manager", "Rental Manager", "Warehouse Technician", "Sales User"}, "Your role does not permit this operation")
    if isinstance(sub_hire_names, str):
        sub_hire_names = frappe.parse_json(sub_hire_names)
    filters = {"status": ["in", ["Requested", "Confirmed", "Received"]]}
    if sub_hire_names:
        filters["name"] = ["in", list(sub_hire_names)]
    orders = frappe.get_list(
        "Sub Hire Order", limit_page_length=0,
        filters=filters,
        fields=["name", "item_code", "qty", "partner_rental_house", "fulfillment_mode"],
    )
    origin = _primary_origin_warehouse(warehouse)
    stops = []
    for sh in orders:
        if not sh.partner_rental_house:
            continue
        if not sub_hire_names and sh.fulfillment_mode == "Courier Shipping":
            continue
        ph = frappe.db.get_value(
            "Partner Rental House",
            sh.partner_rental_house,
            ["name", "partner_name", "address", "latitude", "longitude", "dock_load_minutes"],
            as_dict=True,
        )
        if ph:
            stops.append({
                "id": ph.name, "name": ph.partner_name, "address": ph.address,
                "lat": float(ph.latitude or 0), "lng": float(ph.longitude or 0),
                "dock_load_minutes": int(ph.dock_load_minutes or 20),
            })
    dep = domain.parse_dt(departure_time) if departure_time else None
    plan = routing.optimize_route(origin, stops, dep)
    busy = []
    if frappe.db.exists("DocType", "Rental Crew Assignment"):
        visible_projects = set(frappe.get_list("Rental Project", pluck="name", limit_page_length=0))
        for c in frappe.get_all(
            "Rental Crew Assignment",
            filters={"status": ["!=", "Declined"]},
            fields=["external_crew_ref", "role", "rental_project", "start_at", "end_at"],
        ):
            busy.append({
                "crew_ref": c.external_crew_ref,
                "start": domain.parse_dt(c.start_at),
                "end": domain.parse_dt(c.end_at),
                "label": f"{c.role} ({c.rental_project})" if c.rental_project in visible_projects else "Unavailable",
            })
    candidates = [assigned_crew_ref] if assigned_crew_ref else sorted({b["crew_ref"] for b in busy if b.get("crew_ref")}) or ["CREW-DRV-001"]
    crew_check = routing.find_crew_pickup_slot(
        candidates,
        [b for b in busy if b["start"] and b["end"]],
        int(plan["total_trip_minutes"]),
        domain.parse_dt(plan["return_to_depot_at"]),
        preferred_start=domain.parse_dt(plan["departure_time"]),
    )
    return {"route_plan": plan, "crew_check": crew_check}


@frappe.whitelist()
def analyze_rma_email_api(subject: str, body: str, sender_email: str = ""):
    """Zero-PII analysis of a supplier RMA email matching unit/component serial numbers."""
    from av_rental import rmamail

    _require_roles({"System Manager", "Rental Manager", "Service Technician", "Warehouse Technician"}, "Your role does not permit this operation")
    units = [u.name for u in frappe.get_all("Rental Unit", fields=["name"])]
    return rmamail.analyze_email(subject, body, sender_email, known_units=units)


@frappe.whitelist()
def rfid_gate_scan(tags, mode: str = "Audit", gear_list: str | None = None):
    """Deduplicate a UHF EPC RFID gate burst and resolve matching serialized Rental Units."""
    _require_roles({"System Manager", "Rental Manager", "Warehouse Technician", "Service Technician"}, "Your role does not permit this operation")
    if isinstance(tags, str):
        tags = frappe.parse_json(tags)
    try:
        unique_tags = barcodes.reader_tags(tags)
    except ValueError as exc:
        frappe.throw(str(exc))
    fields = ["name", "rfid_tag", "unit_barcode", "item_code", "status", "is_frankenstein", "frankenstein_summary"]
    candidates = defaultdict(list)
    if gear_list:
        _require_event_create()
        _require_perm("Gear List", "read", gear_list)
        lists, lines, _ = _snapshot(_project_of_list(gear_list))
        allowed = set(domain.subtree_names(lists, gear_list))
        for line in lines:
            if line.gear_list in allowed and not domain.is_comment_line(line):
                candidates[line.item_code].append(line.name)
        fields.extend(["serial_no", "seal_number"])
    units = frappe.get_list("Rental Unit", filters={"rfid_tag": ["in", unique_tags]},
                            fields=fields, limit_page_length=0)
    by_tag = {row.pop("rfid_tag").upper(): row for row in units}
    matched = [dict(tag=tag, **by_tag[tag]) for tag in unique_tags if tag in by_tag]
    unknown = [tag for tag in unique_tags if tag not in by_tag]
    if gear_list:
        for row in matched:
            matches = candidates[row["item_code"]]
            if len(matches) != 1:
                frappe.throw("Each RFID unit must match exactly one line on this list or its children")
            row["rental_line"] = matches[0]
            row["sealed"] = bool(row.pop("seal_number"))
            row["warning"] = row["status"] if row["status"] != assemblies.UNIT_STATUS_READY else ""
    return {"mode": mode, "total_unique": len(unique_tags), "matched": matched, "unknown": unknown}


@frappe.whitelist()
def submit_bench_qc(template: str, rental_unit: str, results, notes: str = "", open_ticket_on_fail: int = 1):
    """Submit a Bench QC checklist record and auto-quarantine unit on critical failure."""
    _require_roles({"System Manager", "Rental Manager", "Warehouse Technician", "Service Technician"}, "Your role does not permit this operation")
    if isinstance(results, str):
        results = frappe.parse_json(results)
    _require_perm("Rental Unit", "write", rental_unit)
    _require_perm("Bench QC Record", "create")
    _require_perm("Bench QC Template", "read", template)
    unit = frappe.get_doc("Rental Unit", rental_unit, for_update=True)
    tpl = frappe.get_doc("Bench QC Template", template, for_update=True)
    if tpl.item_type or tpl.category:
        item = frappe.db.get_value("Item", unit.item_code, ["av_gear_item_type", "av_gear_category"], as_dict=True)
        if (tpl.item_type and tpl.item_type != item.av_gear_item_type) or (tpl.category and tpl.category != item.av_gear_category):
            frappe.throw("QC template does not apply to this item")
    try:
        rows, failures = custody.evaluate_qc([r.as_dict() for r in tpl.items], results)
    except domain.DomainError as exc:
        _raise_domain(exc)
    if failures and int(open_ticket_on_fail):
        _require_perm("Gear Maintenance Ticket", "create")
    rec = frappe.get_doc({
        "doctype": "Bench QC Record", "template": tpl.name, "template_version": tpl.modified,
        "inspector": frappe.session.user, "stage": tpl.stage, "rental_unit": rental_unit,
        "item_code": unit.item_code, "passed": int(not failures), "auto_quarantined": int(bool(failures)),
        "notes": notes, "results": rows,
    })
    rec.flags.rental_validation = VALIDATED_INSERT
    rec.insert()
    unit.save()
    if failures and int(open_ticket_on_fail):
        ticket = _quarantine_ticket(unit, "Bench QC failed: " + ", ".join(failures))
        frappe.db.set_value("Bench QC Record", rec.name, "maintenance_ticket", ticket.name)
    return {"name": rec.name, "passed": not failures, "auto_quarantined": bool(failures)}


def _quarantine_ticket(unit, reason):
    return frappe.get_doc({
        "doctype": "Gear Maintenance Ticket", "item_code": unit.item_code, "qty": 1,
        "serial_no": unit.serial_no, "warehouse": unit.warehouse,
        "status": "Open", "quarantined": 1, "issue_description": reason,
    }).insert()


@frappe.whitelist()
def get_operational_alerts():
    """Return proactive operational alerts respecting the caller's role."""
    _require_roles({"System Manager", "Rental Manager", "Warehouse Technician", "Service Technician"}, "Your role does not permit this operation")
    alerts = []
    for u in frappe.get_all("Rental Unit", filters={"status": "Donor / Quarantined"}, fields=["name", "item_code", "inspection_status"]):
        alerts.append({
            "severity": "critical",
            "category": "quarantined_unit",
            "title": f"Unit {u.name} quarantined",
            "detail": f"{u.item_code} — inspection: {u.inspection_status or 'Check bench'}",
        })
    for dr in frappe.get_all("Rental Dropoff Receipt", filters={"status": "Pending Bench QC"}, fields=["name", "dock_bay", "cases_received"]):
        alerts.append({
            "severity": "info",
            "category": "pending_qc",
            "title": f"Pending Bench QC at {dr.dock_bay}",
            "detail": f"{dr.name} ({dr.cases_received} case(s))",
        })
    prep = source_before_prep()
    for group in prep.get("source_before_prep") or []:
        for item in group.get("items") or []:
            alerts.append({
                "severity": "warning",
                "category": "source_before_prep",
                "title": f"Source {item.get('item_code')} before prep",
                "detail": f"{group.get('date')}: {item.get('action') or 'Source, buy, or sub-hire before prep'}",
            })
    return {"count": len(alerts), "alerts": alerts}


def _load_warehouse_statuses() -> list[dict]:
    if not frappe.db.exists("DocType", "AV Rental Settings"):
        return warehouse.default_warehouse_statuses()
    rows = frappe.get_all(
        "Warehouse Prep Status",
        filters={"parent": "AV Rental Settings", "parenttype": "AV Rental Settings"},
        fields=["status_name", "display_order", "color", "is_locked", "allowed_next_statuses"],
        order_by="display_order asc",
    )
    return warehouse.validate_warehouse_statuses(rows or None)


@frappe.whitelist()
def get_subprojects(rental_project: str):
    """Return parent project link and all descendant subprojects."""
    _require_perm("Rental Project", "read", rental_project)
    all_projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
        fields=["name", "project_title", "parent_rental_project", "project_status", "planned_start", "planned_end", "estimated_hire_total"],
    )
    try:
        tree_names = domain.subproject_tree(all_projects, rental_project)
    except domain.DomainError as exc:
        _raise_domain(exc)
    by_name = {p["name"]: p for p in all_projects}
    current = by_name.get(rental_project, {})
    children = [by_name[n] for n in tree_names if n != rental_project]
    return {
        "project": rental_project,
        "parent_rental_project": current.get("parent_rental_project") or "",
        "subprojects": children,
        "combined_estimated_total": round(sum(float(by_name[n].get("estimated_hire_total") or 0) for n in tree_names), 2),
    }


@frappe.whitelist()
def get_smart_suggestions(gear_list: str):
    """Suggest missing companion items based on Gear Product Companion rules."""
    project = _project_of_list(gear_list)
    _require_perm("Rental Project", "read", project)
    lines = frappe.get_all(
        "Rental Line",
        filters={"gear_list": gear_list},
        fields=["name", "item_code", "item_name", "gear_item_type", "qty", "line_type"],
    )
    item_codes = sorted({l["item_code"] for l in lines if l.get("item_code") and not domain.is_comment_line(l)})
    if not item_codes:
        return {"gear_list": gear_list, "suggestions": []}

    item_meta = frappe.get_all(
        "Item",
        filters={"name": ["in", item_codes]},
        fields=["name", "av_product_reference"],
    )
    prod_by_item = {r["name"]: r.get("av_product_reference") for r in item_meta if r.get("av_product_reference")}
    prod_codes = sorted(set(prod_by_item.values()))
    if not prod_codes:
        return {"gear_list": gear_list, "suggestions": []}

    comp_rows = frappe.get_all(
        "Gear Product Companion",
        filters={"parent": ["in", prod_codes], "parenttype": "Gear Product Reference"},
        fields=["parent", "companion_type", "companion_product", "qty", "is_required", "notes"],
    )
    comp_prods = sorted({r["companion_product"] for r in comp_rows if r.get("companion_product")})
    item_by_prod = {}
    if comp_prods:
        linked_items = frappe.get_all(
            "Item",
            filters={"av_product_reference": ["in", comp_prods]},
            fields=["name", "item_name", "av_product_reference"],
        )
        for li in linked_items:
            item_by_prod[li["av_product_reference"]] = li

    by_prod: dict[str, list[dict]] = defaultdict(list)
    for r in comp_rows:
        cp = r.get("companion_product") or ""
        li = item_by_prod.get(cp) or {}
        by_prod[r["parent"]].append(
            {
                "companion_type": r.get("companion_type") or "",
                "companion_product": cp,
                "companion_item_code": li.get("name") or "",
                "companion_item_name": li.get("item_name") or cp or r.get("companion_type") or "",
                "qty": r.get("qty") or 1,
                "is_required": r.get("is_required") or 0,
                "notes": r.get("notes") or "",
            }
        )

    from av_rental.catalog_kit_visibility import default_addon_suggestions
    from av_rental.catalog_products import product_map

    products = product_map()
    for item_code, prod_code in prod_by_item.items():
        if by_prod.get(prod_code):
            continue
        product = products.get(prod_code) or {}
        extras = []
        for comp in default_addon_suggestions(product):
            extras.append(
                {
                    "companion_type": comp.get("companion_type") or "",
                    "companion_product": comp.get("companion_product") or "",
                    "companion_item_code": comp.get("companion_product") or "",
                    "companion_item_name": (products.get(comp.get("companion_product") or "") or {}).get("product_name")
                    or comp.get("companion_type")
                    or "",
                    "qty": comp.get("qty") or 1,
                    "is_required": comp.get("is_required") or 0,
                    "notes": comp.get("notes") or "",
                }
            )
        if extras:
            by_prod[prod_code] = extras
    companions_by_item = {ic: by_prod.get(pc, []) for ic, pc in prod_by_item.items()}
    return {
        "gear_list": gear_list,
        "suggestions": domain.suggest_companions(lines, companions_by_item),
    }


@frappe.whitelist()
def apply_smart_suggestions(gear_list: str, suggestions):
    """Add selected companion suggestions as Rental Lines on a Gear List."""
    project = _project_of_list(gear_list)
    _require_perm("Rental Project", "write", project)
    _require_perm("Rental Line", "create")
    gl = frappe.get_doc("Gear List", gear_list)
    items = _as_list(suggestions)
    created = []
    for entry in items:
        if isinstance(entry, str):
            entry = frappe.parse_json(entry)
        q = domain.qty(entry.get("suggested_qty") or entry.get("qty") or 0)
        if q <= 0:
            continue
        item_code = (entry.get("companion_item_code") or entry.get("item_code") or "").strip()
        line_doc = frappe.get_doc(
            {
                "doctype": "Rental Line",
                "gear_list": gl.name,
                "rental_project": gl.rental_project,
                "line_type": domain.LINE_TYPE_CATALOG if item_code else domain.LINE_TYPE_TEMP,
                "item_code": item_code or None,
                "item_name": entry.get("companion_item_name") or entry.get("companion_type") or item_code,
                "gear_item_type": entry.get("companion_type") or None,
                "qty": q,
                "warehouse": gl.warehouse,
                "planned_out": gl.planned_out,
                "planned_in": gl.planned_in,
                "description": entry.get("notes") or "Smart suggestion companion",
            }
        )
        line_doc.insert()
        created.append(line_doc.name)
    refresh_logistics(gl.rental_project, [gl.name])
    return {"gear_list": gear_list, "created_lines": created}


@frappe.whitelist()
def project_six_hour_timeline(rental_project: str, include_drafts: int = 0):
    """Sub-day (6-hour) availability strip for items planned on a Rental Project."""
    _require_perm("Rental Project", "read", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    _gls, lines, _evs = _snapshot(rental_project)
    item_codes = sorted({l["item_code"] for l in lines if l.get("item_code") and not domain.is_comment_line(l) and not domain.is_temporary_line(l) and not l.get("is_consumable")})
    if not item_codes:
        return {"slots": [], "rows": []}
    bookings, subhires, quarantine, active_holds = _availability_context(
        warehouse=proj.warehouse, include_drafts=include_drafts
    )
    items = frappe.get_all("Item", filters={"name": ["in", item_codes]}, fields=["name as item_code", "item_name"])
    return availability.six_hour_availability_timeline(
        items, _stock_by_item(item_codes, proj.warehouse), bookings, subhires, quarantine,
        proj.planned_start, proj.planned_end, holds=active_holds, as_of=now_datetime(),
    )


@frappe.whitelist()
def update_unit_seal(rental_unit: str, seal_number: str, action: str = "seal"):
    """Apply, break, or clear a tamper-evident seal on a Rental Unit."""
    _require_perm("Rental Unit", "write", rental_unit)
    unit = frappe.get_doc("Rental Unit", rental_unit)
    clean_seal = (seal_number or "").strip().upper()
    act = (action or "seal").strip().lower()
    if act == "clear":
        unit.seal_number = ""
        unit.seal_status = compliance.SEAL_UNSEALED
        unit.seal_verified_at = None
        unit.seal_verified_by = None
    elif act == "break":
        unit.seal_number = clean_seal or unit.seal_number
        unit.seal_status = compliance.SEAL_BROKEN
        unit.seal_verified_at = now_datetime()
        unit.seal_verified_by = frappe.session.user
    else:
        if not clean_seal:
            frappe.throw("Seal number is required")
        unit.seal_number = clean_seal
        unit.seal_status = compliance.SEAL_SEALED
        unit.seal_verified_at = now_datetime()
        unit.seal_verified_by = frappe.session.user
    unit.save()
    return {
        "rental_unit": unit.name,
        "seal_number": unit.seal_number,
        "seal_status": unit.seal_status,
    }


@frappe.whitelist()
def verify_unit_seal(rental_unit: str, presented_seal: str):
    """Verify tamper-evident seal on return/dispatch; marks unit Broken on mismatch."""
    _require_perm("Rental Unit", "write", rental_unit)
    unit = frappe.get_doc("Rental Unit", rental_unit)
    result = compliance.evaluate_seal(unit.as_dict(), presented_seal=presented_seal)
    unit.seal_status = result["status"]
    unit.seal_verified_at = now_datetime()
    unit.seal_verified_by = frappe.session.user
    unit.save()
    return result


@frappe.whitelist()
def get_warehouse_day_board(target_date: str | None = None, wh_filter: str | None = None):
    """Return daily Warehouse Day Board (Kanban columns, transports timeline, cross-docking)."""
    _require_perm("Gear List", "read")
    t_date = target_date or nowdate()
    gl_filters = {}
    if wh_filter:
        gl_filters["warehouse"] = wh_filter
    visible = frappe.get_list("Rental Project", pluck="name", limit_page_length=0)
    gl_filters["rental_project"] = ["in", visible]
    gear_lists = frappe.get_list("Gear List", filters=gl_filters, fields=LIST_COLUMNS, limit_page_length=0) if visible else []
    gl_names = [g["name"] for g in gear_lists]
    lines = (
        frappe.get_all("Rental Line", filters={"gear_list": ["in", gl_names]}, fields=LINE_COLUMNS)
        if gl_names
        else []
    )
    events = (
        frappe.get_all("Rental Event", filters={"gear_list": ["in", gl_names]}, fields=EVENT_COLUMNS)
        if gl_names
        else []
    )
    sub_hires = (
        frappe.get_list(
            "Sub Hire Order",
            filters={"rental_project": ["in", visible]}, limit_page_length=0,
            fields=["name", "gear_list", "item_code", "qty", "status", "supplier", "courier_eta", "modified",
                    "fulfillment_mode", "vehicle_ref", "fleet_vehicle", "pickup_window_start",
                    "pickup_window_end", "needed_from", "needed_until", "rental_project"],
        )
        if visible and frappe.has_permission("Sub Hire Order", "read")
        else []
    )
    shipments = (
        frappe.get_list(
            "Rental Shipment",
            filters={"rental_project": ["in", visible]}, limit_page_length=0,
            fields=["name", "carrier", "tracking_number", "status", "modified"],
        )
        if visible and frappe.has_permission("Rental Shipment", "read")
        else []
    )
    statuses_cfg = _load_warehouse_statuses()
    settings = _load_turnaround_settings()
    turn_map = {
        l["item_code"]: availability.turnaround_hours_for(settings, l["item_code"])
        for l in lines
        if l.get("item_code")
    }
    shift_filters = {"rental_project": ["in", visible], "status": ["!=", "Declined"]}
    if wh_filter:
        shift_filters["gear_list"] = ["in", gl_names]
        sub_hires = [s for s in sub_hires if s.gear_list in gl_names]
    shifts = frappe.get_list(
        "Rental Crew Assignment", filters=shift_filters, limit_page_length=0,
        fields=["name", "role", "external_crew_ref", "crew_label", "start_at", "end_at", "status"],
    ) if visible and (not wh_filter or gl_names) and frappe.has_permission("Rental Crew Assignment", "read") else []
    board = warehouse.build_day_board(
        t_date,
        gear_lists,
        lines,
        events,
        sub_hires=sub_hires,
        shipments=shipments,
        statuses_config=statuses_cfg,
        turnaround_hours_by_item=turn_map,
    )
    from av_rental import subhire
    board["supplier_movements"] = subhire.movements(sub_hires, t_date, now_datetime())
    board["allocations"] = planning.day_allocations(t_date, gear_lists, sub_hires, shifts)
    from av_rental.catalog_kit_visibility import source_before_prep_list

    # Only today's visible cards contribute to prep warnings and load ratings.
    cards = [card for column in board["columns"] for card in column["cards"]]
    active_lists = {card["gear_list"] for card in cards}
    day_lines = [line for line in lines if line.get("gear_list") in active_lists]
    stock_map = _stock_by_item([line["item_code"] for line in day_lines if line.get("item_code")], warehouse=wh_filter)
    warnings = []
    for line in day_lines:
        if (line.get("shortage_severity") or "") != "Warning":
            continue
        stock = float(stock_map.get(line.get("item_code")) or 0)
        planned = float(line.get("qty") or 0)
        if planned > stock:
            warnings.append(
                {
                    "item_code": line.get("item_code"),
                    "qty_short": planned - stock,
                    "gear_list": line.get("gear_list"),
                    "planned_out": line.get("planned_out") or t_date,
                    "action": "Source, buy, or sub-hire before prep",
                }
            )
    board["source_before_prep"] = source_before_prep_list(warnings)
    load_ratings = []
    projects = dict.fromkeys(card["rental_project"] for card in cards if card.get("rental_project"))
    for project_name in list(projects)[:12]:
        try:
            load = project_pickup_load(project_name)
        except Exception:
            continue
        rec = load.get("recommendation") or {}
        fleet = load.get("fleet_suggestion") or {}
        load_ratings.append(
            {
                "rental_project": project_name,
                "raw_m3": load.get("total_packed_volume_m3"),
                "adjusted_m3": load.get("adjusted_volume_m3"),
                "weight_kg": load.get("total_weight_kg"),
                "floor_m2": load.get("floor_m2"),
                "load_metres": load.get("load_metres"),
                "class_rating": rec.get("class_rating") or rec.get("bring_at_least") or "",
                "fleet_summary": fleet.get("summary") or "",
            }
        )
    board["load_ratings"] = load_ratings
    return board


@frappe.whitelist()
def source_before_prep(from_date: str | None = None, to_date: str | None = None, warehouse: str | None = None):
    """Staff list of Warning-severity shortages to buy or source before prep, grouped by date."""
    _require_roles(
        {"System Manager", "Rental Manager", "Warehouse Technician", "Service Technician", "Sales User"},
        "Your role does not permit this operation",
    )
    start = from_date or nowdate()
    try:
        end = to_date or _stamp_public(domain.parse_dt(start) + timedelta(days=1))
    except domain.DomainError as exc:
        _raise_domain(exc)
    payload = equipment_availability(start, end, warehouse=warehouse, shortages_only=0)
    return {
        "from_date": start,
        "to_date": end,
        "source_before_prep": payload.get("source_before_prep") or [],
        "component_warnings": payload.get("component_warnings") or [],
    }


@frappe.whitelist()
def move_gear_list_status(gear_list: str, next_status: str):
    """Move a Gear List card to a target warehouse prep status on the Day Board."""
    _require_perm("Gear List", "write", gear_list)
    gl = frappe.get_doc("Gear List", gear_list)
    statuses_cfg = _load_warehouse_statuses()
    try:
        warehouse.validate_prep_transition(gl.prep_status or "Pending", next_status, statuses_cfg)
    except domain.DomainError as exc:
        _raise_domain(exc)
    gl.prep_status = next_status
    gl.save()
    return {"gear_list": gl.name, "prep_status": gl.prep_status}


@frappe.whitelist()
def save_warehouse_statuses(statuses):
    """Save reordered/custom Warehouse Day Board statuses (locked statuses protected)."""
    _require_roles({"System Manager", "Rental Manager"}, "Only Rental Managers can configure warehouse statuses")
    parsed = _as_list(statuses)
    try:
        normalized = warehouse.validate_warehouse_statuses(parsed)
    except domain.DomainError as exc:
        _raise_domain(exc)
    doc = frappe.get_single("AV Rental Settings")
    doc.set("warehouse_statuses", [])
    for row in normalized:
        doc.append("warehouse_statuses", row)
    doc.save()
    return {"statuses": normalized}


@frappe.whitelist()
def scan_return_on_board(code: str, target_warehouse: str | None = None, condition: str = "Good",
                         notes: str = "", rental_line: str | None = None, seal_number: str = ""):
    """Instant scan-to-return flow with drop-off triage and optional alternate warehouse routing."""
    _require_event_create()
    resolved = resolve_scan(code)
    if not resolved.get("ok"):
        return resolved
    candidates = []
    serial = (resolved.get("serial_no") or "").upper()
    visible = frappe.get_list("Rental Project", pluck="name", limit_page_length=0)
    lines = frappe.get_list(
        "Rental Line", filters={"item_code": resolved["item_code"], "rental_project": ["in", visible]},
        fields=["name", "gear_list", "rental_project", "is_consumable"], limit_page_length=0,
    ) if visible else []
    by_line = defaultdict(list)
    if lines:
        for ev in frappe.get_all("Rental Event", filters={"rental_line": ["in", [r.name for r in lines]]},
                                 fields=EVENT_COLUMNS):
            by_line[ev.rental_line].append(ev)
    for line in lines:
        events = by_line[line.name]
        if line.is_consumable or domain.returnable_qty(events) < 1:
            continue
        out, missing = custody.outstanding(events)
        if (serial and serial not in out - missing) or (not serial and out):
            continue
        if not rental_line or rental_line == line.name:
            candidates.append(line)
    if len(candidates) != 1:
        if candidates:
            lists = frappe.get_list(
                "Gear List", filters={"name": ["in", sorted({row.gear_list for row in candidates})]},
                fields=["name", "list_name"], limit_page_length=0,
            )
            labels = {row.name: row.list_name for row in lists}
            for candidate in candidates:
                candidate["list_name"] = labels.get(candidate.gear_list) or candidate.gear_list
        return {"ok": False, "candidates": candidates, "error": (
            "Select the rental line for this return" if candidates else "No outstanding matching rental line"
        )}
    line_name, gear_list = candidates[0].name, candidates[0].gear_list
    if condition not in ("Good", "Needs Cleaning", "Damaged", "Faulty", "Broken"):
        frappe.throw("Unknown return condition")
    reason = f"Day board scan return ({condition})"
    if notes:
        reason = f"{reason}: {notes}"
    specs = [{"rental_line": line_name, "qty": 1, "seal_number": seal_number}]
    if target_warehouse:
        res = return_to_alternate_warehouse(
            gear_list,
            specs,
            target_warehouse,
            reason,
            serial_numbers=resolved.get("serial_no") or None,
        )
    else:
        res = partial_return(
            specs,
            reason,
            gear_list=gear_list,
            serial_numbers=resolved.get("serial_no") or None,
        )
    ticket_name = None
    if condition and condition.lower() in ("damaged", "faulty", "broken"):
        dmg = record_damage(
            specs,
            reason,
            gear_list=gear_list,
            serial_numbers=resolved.get("serial_no") or None,
            create_maintenance_ticket=1,
            severity="Major",
        )
        ticket_name = (dmg.get("maintenance_tickets") or [None])[0]
    return {
        "ok": True,
        "gear_list": gear_list,
        "rental_line": line_name,
        "item_code": resolved.get("item_code"),
        "serial_no": resolved.get("serial_no"),
        "condition": condition,
        "maintenance_ticket": ticket_name,
        "result": res,
    }


@frappe.whitelist()
def add_extra_warehouse_equipment(
    gear_list: str,
    item_code: str | None = None,
    qty: float = 1,
    reason: str = "",
    auto_issue: int = 1,
    is_temporary: int = 0,
    item_name: str | None = None,
    daily_rate: float = 0,
):
    """Allow warehouse tech to add unscheduled extra gear during packing."""
    _require_perm("Gear List", "write", gear_list)
    _require_perm("Rental Line", "create")
    gl = frappe.get_doc("Gear List", gear_list)
    amount = domain.qty(qty)
    if amount <= 0:
        frappe.throw("Qty must be positive")
    temp = bool(int(is_temporary or 0)) or not (item_code or "").strip()
    line_doc = frappe.get_doc(
        {
            "doctype": "Rental Line",
            "gear_list": gl.name,
            "rental_project": gl.rental_project,
            "line_type": domain.LINE_TYPE_TEMP if temp else domain.LINE_TYPE_CATALOG,
            "item_code": None if temp else item_code,
            "item_name": item_name or item_code or "Extra Warehouse Item",
            "qty": amount,
            "daily_rate": float(daily_rate or 0),
            "warehouse": gl.warehouse,
            "planned_out": gl.planned_out,
            "planned_in": gl.planned_in,
            "added_in_warehouse": 1,
            "description": reason or "Added in warehouse during packing",
        }
    )
    line_doc.insert()
    issued = None
    if int(auto_issue or 0):
        issued = issue_lines(
            [{"rental_line": line_doc.name, "qty": amount}],
            reason or "Extra gear added & issued in warehouse",
            gear_list=gl.name,
        )
    refresh_logistics(gl.rental_project, [gl.name])
    return {"rental_line": line_doc.name, "issued": issued}


@frappe.whitelist()
def return_to_alternate_warehouse(
    gear_list: str,
    lines,
    target_warehouse: str,
    reason: str,
    serial_numbers: str | None = None,
):
    """Record Partial Return and auto-create draft Stock Entry (Material Transfer) to alternate warehouse."""
    _require_event_create()
    _require_perm("Gear List", "read", gear_list)
    _require_perm("Stock Entry", "create")
    gl = frappe.get_doc("Gear List", gear_list)
    specs = _specs_from_lines(lines)
    gl_lines = frappe.get_all(
        "Rental Line",
        filters={"gear_list": ["in", domain.subtree_names(frappe.get_all("Gear List", filters={"rental_project": gl.rental_project}, fields=["name", "parent_gear_list"]), gl.name)]},
        fields=LINE_COLUMNS,
    )
    lines_by_name = {l["name"]: l for l in gl_lines}
    try:
        plan = warehouse.plan_alternate_warehouse_return(gl.as_dict(), lines_by_name, specs, target_warehouse)
    except domain.DomainError as exc:
        _raise_domain(exc)

    ret_res = partial_return(
        plan["return_specs"],
        reason,
        gear_list=gear_list,
        serial_numbers=serial_numbers,
    )
    stock_entry_name = None
    if plan["transfer_items"]:
        se_items = [
            {
                "item_code": t["item_code"],
                "qty": t["qty"],
                "s_warehouse": t["s_warehouse"],
                "t_warehouse": t["t_warehouse"],
            }
            for t in plan["transfer_items"]
        ]
        se = frappe.get_doc(
            {
                "doctype": "Stock Entry",
                "stock_entry_type": "Material Transfer",
                "company": frappe.db.get_value("Rental Project", gl.rental_project, "company"),
                "items": se_items,
            }
        )
        se.insert()
        stock_entry_name = se.name
    return {
        "return_result": ret_res,
        "target_warehouse": plan["target_warehouse"],
        "stock_entry": stock_entry_name,
    }


def _quote_config_for(proj) -> dict:
    s = frappe.get_single("AV Rental Settings") if frappe.db.exists("DocType", "AV Rental Settings") else None
    return {
        "expiry_days": int(getattr(s, "default_quote_expiry_days", 14) or 14) if s else 14,
        "require_signature": bool(getattr(s, "quote_require_signature", 1)) if s else True,
        "prompt_deposit": bool(proj.get("quote_require_deposit") if proj.get("quote_require_deposit") is not None else (getattr(s, "quote_prompt_deposit", 1) if s else 1)),
        "show_line_prices": bool(proj.get("quote_show_line_prices") if proj.get("quote_show_line_prices") is not None else 1),
        "default_contract_terms": (getattr(s, "default_contract_terms", "") or "") if s else "",
    }


@frappe.whitelist()
def prepare_online_quote(
    rental_project: str,
    expiry_days: int | None = None,
    require_deposit: int | None = None,
    show_line_prices: int | None = None,
):
    """Generate/refresh customer-facing online quote token, expiry, and configuration."""
    _require_perm("Rental Project", "write", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    cfg = _quote_config_for(proj)
    days = int(expiry_days) if expiry_days is not None else cfg["expiry_days"]
    if proj.contract_status == "Signed":
        frappe.throw("Signed quotes cannot be reissued")
    if not proj.primary_client_email:
        frappe.throw("Set the primary client email before issuing a quote")
    proj.quote_token = quotes.generate_quote_token()

    proj.quote_expires_at = now_datetime() + timedelta(days=max(1, days))
    if require_deposit is not None:
        proj.quote_require_deposit = 1 if int(require_deposit) else 0
    if show_line_prices is not None:
        proj.quote_show_line_prices = 1 if int(show_line_prices) else 0
    proj.contract_status = "Sent"
    if not proj.contract_terms and cfg.get("default_contract_terms"):
        proj.contract_terms = cfg["default_contract_terms"]
    proj.save()
    return {
        "rental_project": proj.name,
        "quote_token": proj.quote_token,
        "quote_expires_at": str(proj.quote_expires_at),
        "contract_status": proj.contract_status,
        "portal_url": f"/online_quote?project={proj.name}&token={proj.quote_token}",
    }


def _require_quote_recipient(proj, token):
    # A link alone never grants access. The authenticated account must match
    # the designated recipient, including when a staff member has write access.
    email = (frappe.db.get_value("User", frappe.session.user, "email") or "").strip().lower()
    recipient = proj.signed_by_email if proj.contract_status == "Signed" else proj.primary_client_email
    if (frappe.session.user == "Guest" or not email or email != (recipient or "").strip().lower()
            or not token or token != proj.quote_token or proj.contract_status not in ("Sent", "Signed")):
        frappe.throw("Quote unavailable for this account", frappe.PermissionError)
    if proj.contract_status == "Sent" and (not proj.quote_expires_at or now_datetime() >= domain.parse_dt(proj.quote_expires_at)):
        frappe.throw("This online quote has expired")
    return email


def _quote_payload(proj):
    if proj.contract_status == "Signed":
        if not proj.accepted_quote:
            frappe.throw("This legacy contract has no archived quote. Retrieve the original signed copy.")
        return json.loads(proj.accepted_quote)
    lists, lines, events = _load_project_rows(proj.name)
    return quotes.build_quote_payload(proj.as_dict(), lists, lines, _financials(proj.name, lines, events),
                                      config=_quote_config_for(proj))


@frappe.whitelist()
def get_online_quote(rental_project: str | None = None, quote_token: str | None = None):
    """Authenticated recipient review or staff preview."""
    target = rental_project or (quote_token and frappe.db.get_value("Rental Project", {"quote_token": quote_token}, "name"))
    if not target:
        frappe.throw("Quote unavailable", frappe.PermissionError)
    proj = frappe.get_doc("Rental Project", target)
    if quote_token:
        _require_quote_recipient(proj, quote_token)
    else:
        _require_perm("Rental Project", "read", target)
    payload = _quote_payload(proj)
    return {**payload, "revision": quotes.revision(payload), "can_sign": bool(quote_token and proj.contract_status == "Sent")}


@frappe.whitelist()
def sign_online_quote(
    rental_project: str,
    signer_name: str,
    signer_email: str,
    signature_strokes,
    accepted_terms: int = 0,
    quote_token: str = "",
    revision: str = "",
):
    """Sign only a previously displayed version as its designated recipient."""
    proj = frappe.get_doc("Rental Project", rental_project, for_update=True)
    email = _require_quote_recipient(proj, quote_token)
    if signer_email.strip().lower() != email or proj.contract_status != "Sent":
        frappe.throw("Quote cannot be signed by this account", frappe.PermissionError)
    payload = _quote_payload(proj)
    if revision != quotes.revision(payload):
        frappe.throw("Quote changed. Reload and review it before signing.")
    try:
        cert = quotes.evaluate_quote_acceptance(
            proj.as_dict(),
            payload,
            now_datetime(),
            signer_name=signer_name,
            signer_email=signer_email,
            signature_strokes=signature_strokes,
            accepted_terms=accepted_terms in (1, "1"),
        )
    except domain.DomainError as exc:
        _raise_domain(exc)
    snapshot = {**payload, **{k: v for k, v in cert.items() if k != "signature_svg"}}
    frappe.db.set_value("Rental Project", proj.name, {**cert, "accepted_quote": json.dumps(snapshot, default=str)})
    return cert


@frappe.whitelist()
def render_project_contract(rental_project: str):
    """Return HTML-escaped printable Rental Contract & E-Signature Certificate."""
    _require_perm("Rental Project", "read", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    payload = _quote_payload(proj)
    return {
        "rental_project": proj.name,
        "contract_status": proj.contract_status,
        "html": quotes.render_contract_html(proj.as_dict(), payload),
    }


@frappe.whitelist()
def apply_invoice_moment_template(rental_project: str, template_name: str):
    """Populate invoice moment milestones on a Rental Project from a reusable template."""
    _require_perm("Rental Project", "write", rental_project)
    proj = frappe.get_doc("Rental Project", rental_project)
    tpl = frappe.get_doc("Rental Invoice Moment Template", template_name)
    financials = project_financial_summary(rental_project)
    raw_moments = [
        {"milestone_label": s.milestone_label, "percentage": s.percentage, "status": "Pending"}
        for s in (tpl.steps or [])
    ]
    try:
        computed = pricing.compute_invoice_moments(financials.get("grand_total") or 0, raw_moments)
    except domain.DomainError as exc:
        _raise_domain(exc)
    proj.invoice_moment_template = tpl.name
    proj.set("invoice_moments", [])
    for m in computed:
        proj.append(
            "invoice_moments",
            {
                "milestone_label": m["milestone_label"],
                "percentage": m["percentage"],
                "amount": m["amount"],
                "status": "Pending",
            },
        )
    proj.save()
    return {"rental_project": proj.name, "moments": computed}


@frappe.whitelist()
def create_partial_sales_invoice(
    rental_project: str,
    moment_row_name: str | None = None,
    percentage: float | None = None,
    amount: float | None = None,
    deduct_previous: int = 1,
    is_final: int = 0,
):
    """Create a partial, milestone, or final Sales Invoice deducting prior invoices."""
    _require_perm("Rental Project", "write", rental_project)
    _require_perm("Sales Invoice", "create")
    proj = frappe.get_doc("Rental Project", rental_project, for_update=True)
    summary = project_financial_summary(rental_project)
    _check_invoice_items(summary)
    grand_total = summary["grand_total"]
    prior = _project_invoices(proj, lock=True)
    previous_total = round(sum(float(inv.net_total) for inv in prior.values()), 2)

    label = ""
    target_moment = None
    if moment_row_name:
        target_moment = next((m for m in (proj.get("invoice_moments") or []) if m.name == moment_row_name), None)
        if not target_moment:
            frappe.throw("Invoice moment row not found")
        if target_moment.sales_invoice in prior:
            return {"sales_invoice": target_moment.sales_invoice, "existing": True}
        amount = None
        percentage = float(target_moment.percentage)
        label = target_moment.milestone_label

    try:
        plan = pricing.build_partial_invoice_plan(
            grand_total=grand_total,
            previous_invoiced_total=previous_total,
            percentage=float(percentage) if percentage not in (None, "") else None,
            amount=float(amount) if amount not in (None, "") else None,
            deduct_previous=bool(int(deduct_previous or 0)),
            is_final=bool(int(is_final or 0)),
            label=label,
        )
    except domain.DomainError as exc:
        _raise_domain(exc)

    fallback_item = next(
        (r["item_code"] for r in summary.get("baseline_rows") or [] if r.get("item_code")),
        None,
    )
    if not fallback_item and summary["charge_rows"]:
        fallback_item = summary["charge_rows"][0]["item_code"]
    if not fallback_item:
        frappe.throw("Add at least one Catalog Item line before creating a partial invoice")

    description = f"{plan['label']} — {proj.project_title} ({proj.name})"
    if plan["deduction_amount"]:
        description += f" after deducting {plan['deduction_amount']:.2f} ({', '.join(sorted(prior))})"
    invoice = _draft_invoice(proj, [{
        "item_code": fallback_item, "description": description,
        "qty": 1, "rate": plan["net_billable"],
    }], plan["net_billable"])
    if target_moment:
        target_moment.sales_invoice = invoice.name
        target_moment.status = "Invoiced"
        target_moment.amount = plan["net_billable"]
        proj.save()
    elif not proj.sales_invoice:
        frappe.db.set_value("Rental Project", rental_project, "sales_invoice", invoice.name, update_modified=False)
    return {"sales_invoice": invoice.name, "plan": plan}


@frappe.whitelist()
def pending_invoice_queue(
    customer: str | None = None,
    account_manager: str | None = None,
    include_drafts: int = 0,
):
    """Return billable projects with uninvoiced balance or pending invoice moments."""
    _require_finance_read()
    filters = {}
    if customer:
        filters["customer"] = customer
    if account_manager:
        filters["account_manager"] = account_manager
    if not int(include_drafts or 0):
        filters["project_status"] = ["in", ["Confirmed", "In Progress", "Closed"]]
    projects = frappe.get_list(
        "Rental Project", limit_page_length=0,
        filters=filters,
        fields=[
            "name",
            "project_title",
            "customer",
            "project_status",
            "planned_end",
            "estimated_hire_total",
            "sales_invoice",
            "account_manager",
            "client_po_number",
        ],
    )
    if not projects:
        return {"rows": []}
    balances = {}
    moments = {}
    drafts = {}
    for p in projects:
        proj = frappe.get_doc("Rental Project", p.name)
        invoices = _project_invoices(proj)
        p.estimated_hire_total = project_financial_summary(p.name)["grand_total"]
        balances[p.name] = round(sum(float(i.net_total) for i in invoices.values()), 2)
        drafts[p.name] = round(sum(float(i.net_total) for i in invoices.values() if not i.docstatus), 2)
        moments[p.name] = []
        for moment in proj.invoice_moments:
            row = moment.as_dict()
            if moment.sales_invoice and moment.sales_invoice not in invoices:
                row["status"] = "Pending"
            moments[p.name].append(row)
    rows = pricing.pending_invoice_rows(projects, balances, moments_by_project=moments)
    for row in rows:
        row["draft_total"] = drafts[row["rental_project"]]
        row["invoiced_total"] = round(row["invoiced_total"] - row["draft_total"], 2)
    return {"rows": rows}
