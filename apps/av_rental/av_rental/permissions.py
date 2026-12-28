"""Native Frappe row-level permission query conditions for AV Rental."""

from __future__ import annotations

import frappe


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


def rental_project_query(user: str | None = None) -> str:
    """Restrict assigned-only / viewer accounts to their assigned projects."""
    u = user or frappe.session.user
    if _is_privileged(u):
        return ""
    roles = set(frappe.get_roles(u))
    if roles & {"Warehouse Technician", "Service Technician", "Stock User"}:
        return ""
    if "Availability Viewer" in roles:
        return "1=0"
    escaped = frappe.db.escape(u)
    return (
        f"(`tabRental Project`.account_manager = {escaped} "
        f"OR `tabRental Project`.warehouse_lead = {escaped} "
        f"OR `tabRental Project`.workshop_technician = {escaped} "
        f"OR `tabRental Project`.owner = {escaped})"
    )
