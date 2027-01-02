"""Native Frappe row-level permission query conditions for AV Rental."""

from __future__ import annotations

import frappe


OPTIONAL_PROJECT = {"Rental Shipment", "Sub Hire Order", "Supplier Lease Agreement", "Gear Maintenance Ticket", "Bench QC Record"}
PROJECT_RECORDS = OPTIONAL_PROJECT | {
    "Gear List", "Rental Line", "Rental Event", "Rental Call Sheet", "Rental Dropoff Receipt",
    "Rental Deposit Hold", "Rental Crew Assignment", "Rental Pickup Pass", "Rental Insurance Submission", "Sub Hire RFQ",
}


def _is_privileged(user: str | None = None) -> bool:
    u = user or frappe.session.user
    if u == "Administrator":
        return True
    roles = set(frappe.get_roles(u))
    return bool(roles & {"System Manager", "Rental Manager"})


def gear_product_reference_query(user: str | None = None) -> str:
    """Restrict the full Master SKU Library to Rental House Admins & Rental Managers."""
    if _is_privileged(user):
        return ""
    return "`tabGear Product Reference`.stocked_in_workshop = 1"


def _assignment_fields(user):
    """None allows all projects. An empty tuple denies all projects."""
    if _is_privileged(user):
        return None
    roles = set(frappe.get_roles(user))
    if roles & {"Warehouse Technician", "Service Technician", "Stock User"}:
        return None
    if "Availability Viewer" in roles:
        return ()
    return ("account_manager", "warehouse_lead", "workshop_technician", "owner")


def rental_project_query(user: str | None = None) -> str:
    """Restrict assigned-only / viewer accounts to their assigned projects."""
    user = user or frappe.session.user
    fields = _assignment_fields(user)
    if fields is None:
        return ""
    if not fields:
        return "1=0"
    escaped = frappe.db.escape(user)
    return "(" + " OR ".join(f"`tabRental Project`.{field} = {escaped}" for field in fields) + ")"


def rental_hold_query(user=None):
    """Holds predate the project. Limit details to their owner or account manager."""
    user = user or frappe.session.user
    fields = _assignment_fields(user)
    if fields is None:
        return ""
    if not fields:
        return "1=0"
    escaped = frappe.db.escape(user)
    return f"(`tabRental Hold`.owner = {escaped} OR `tabRental Hold`.account_manager = {escaped})"


def project_record_query(user=None, doctype=None):
    """Apply the same assignment rule to list views and exports of custody records."""
    condition = rental_project_query(user)
    if not condition:
        return ""
    if doctype not in PROJECT_RECORDS or condition == "1=0":
        return "1=0"
    field = f"`tab{doctype}`.rental_project"
    linked = f"{field} in (select name from `tabRental Project` where {condition})"
    if doctype in OPTIONAL_PROJECT:
        return f"({field} is null OR {field} = '' OR {linked})"
    return linked


def project_record_permission(doc, user=None, ptype=None):
    """List filters alone do not restrict access by document name."""
    user = user or frappe.session.user
    fields = _assignment_fields(user)
    if fields is None:
        return True
    if not fields:
        return False
    if doc.doctype == "Rental Hold":
        if doc.is_new():
            return True
        assigned = frappe.db.get_value("Rental Hold", doc.name, ["owner", "account_manager"])
        return bool(assigned and user in assigned)
    if doc.doctype == "Rental Project":
        if doc.is_new():
            return True
        project = doc.name
    else:
        project = doc.rental_project
        if not project and doc.is_new() and doc.doctype == "Rental Line" and doc.gear_list:
            project = frappe.db.get_value("Gear List", doc.gear_list, "rental_project")
    if not project:
        return doc.doctype in OPTIONAL_PROJECT
    assigned = frappe.db.get_value("Rental Project", project, list(fields))
    return bool(assigned and user in assigned)
