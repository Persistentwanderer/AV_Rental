"""Install desk actions, gear-house roles, and role permissions."""

from __future__ import annotations

import os

import frappe

SCRIPTS = (
    ("Gear List", "gear_list.js", "AV Rental Gear List"),
    ("Rental Line", "rental_line.js", "AV Rental Rental Line"),
    ("Rental Project", "rental_project.js", "AV Rental Rental Project"),
    ("Sub Hire Order", "sub_hire_order.js", "AV Rental Sub Hire Order"),
    ("Gear Maintenance Ticket", "gear_maintenance_ticket.js", "AV Rental Gear Maintenance Ticket"),
)

CUSTOM_ROLES = (
    "Rental Manager",
    "Warehouse Technician",
    "Service Technician",
)

# Never grant write or delete on Rental Event to any role (append-only trail).
ROLE_MATRIX = {
    "Rental Manager": {
        "Rental Project": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "write", "create", "delete", "report", "export", "print"),
        "Sub Hire Order": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Maintenance Ticket": ("read", "write", "create", "delete", "report", "export", "print"),
    },
    "Warehouse Technician": {
        "Rental Project": ("read", "report", "print"),
        "Gear List": ("read", "write", "report", "export", "print"),
        "Rental Line": ("read", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "report", "print"),
        "Sub Hire Order": ("read", "write", "report"),
        "Gear Maintenance Ticket": ("read", "create", "report"),
    },
    "Service Technician": {
        "Rental Project": ("read",),
        "Gear List": ("read",),
        "Rental Line": ("read",),
        "Rental Event": ("read", "report"),
        "Gear Kit": ("read",),
        "Sub Hire Order": ("read",),
        "Gear Maintenance Ticket": ("read", "write", "create", "report", "export", "print"),
    },
    "Stock User": {
        "Rental Project": ("read", "write", "create", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "write", "create", "report", "export", "print"),
        "Sub Hire Order": ("read", "write", "create", "report", "export", "print"),
        "Gear Maintenance Ticket": ("read", "write", "create", "report", "export", "print"),
    },
    "Sales User": {
        "Rental Project": ("read", "write", "create", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "report", "print"),
        "Sub Hire Order": ("read", "create", "report"),
        "Gear Maintenance Ticket": ("read", "report"),
    },
}


def after_install():
    ensure_roles()
    ensure_client_scripts()
    ensure_permissions()


def after_migrate():
    ensure_roles()
    ensure_client_scripts()
    ensure_permissions()


def ensure_roles():
    for role_name in CUSTOM_ROLES:
        if frappe.db.exists("Role", role_name):
            continue
        frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1}).insert(
            ignore_permissions=True
        )


def ensure_client_scripts():
    base = os.path.join(os.path.dirname(__file__), "public", "js")
    for dt, filename, name in SCRIPTS:
        with open(os.path.join(base, filename), encoding="utf-8") as handle:
            script = handle.read()
        payload = {
            "doctype": "Client Script",
            "dt": dt,
            "view": "Form",
            "enabled": 1,
            "script": script,
        }
        if frappe.db.exists("Module Def", "AV Rental"):
            payload["module"] = "AV Rental"
        if frappe.db.exists("Client Script", name):
            doc = frappe.get_doc("Client Script", name)
            if doc.script != script or not doc.enabled:
                doc.script = script
                doc.enabled = 1
                doc.save(ignore_permissions=True)
            continue
        payload["name"] = name
        frappe.get_doc(payload).insert(ignore_permissions=True)


def ensure_permissions():
    for role, doctypes in ROLE_MATRIX.items():
        if not frappe.db.exists("Role", role):
            continue
        for doctype, ptypes in doctypes.items():
            if not frappe.db.exists("DocType", doctype):
                continue
            if not _has_perm(doctype, role):
                frappe.permissions.add_permission(doctype, role, 0)
            for ptype in ptypes:
                frappe.permissions.update_permission_property(doctype, role, 0, ptype, 1)


def _has_perm(doctype, role) -> bool:
    if frappe.db.exists("Custom DocPerm", {"parent": doctype, "role": role, "permlevel": 0}):
        return True
    return bool(
        frappe.db.exists(
            "DocPerm",
            {"parent": doctype, "role": role, "permlevel": 0},
        )
    )
