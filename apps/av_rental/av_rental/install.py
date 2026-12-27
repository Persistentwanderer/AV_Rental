"""Install desk actions, gear-house roles, and role permissions."""

from __future__ import annotations

import os

import frappe

SCRIPTS = (
    ("Gear List", "gear_list.js", "AV Rental Gear List"),
    ("Rental Line", "rental_line.js", "AV Rental Rental Line"),
    ("Rental Project", "rental_project.js", "AV Rental Rental Project"),
    ("Rental Hold", "rental_hold.js", "AV Rental Rental Hold"),
    ("Rental Unit", "rental_unit.js", "AV Rental Rental Unit"),
    ("Sub Hire Order", "sub_hire_order.js", "AV Rental Sub Hire Order"),
    ("Gear Maintenance Ticket", "gear_maintenance_ticket.js", "AV Rental Gear Maintenance Ticket"),
    ("Gear Item Type", "gear_item_type.js", "AV Rental Gear Item Type"),
    ("Gear Brand Template", "gear_brand_template.js", "AV Rental Gear Brand Template"),
    ("Gear Product Reference", "gear_product_reference.js", "AV Rental Gear Product Reference"),
)

ITEM_CUSTOM_FIELDS = (
    {
        "fieldname": "av_rental_section",
        "fieldtype": "Section Break",
        "label": "AV Rental Classification",
        "insert_after": "description",
        "collapsible": 1,
    },
    {
        "fieldname": "av_gear_item_type",
        "fieldtype": "Link",
        "label": "Gear Item Type",
        "options": "Gear Item Type",
        "insert_after": "av_rental_section",
        "in_standard_filter": 1,
    },
    {
        "fieldname": "av_gear_category",
        "fieldtype": "Data",
        "label": "Gear Category",
        "fetch_from": "av_gear_item_type.category",
        "read_only": 1,
        "insert_after": "av_gear_item_type",
    },
    {
        "fieldname": "av_power_watts",
        "fieldtype": "Float",
        "label": "Power Draw (W)",
        "insert_after": "av_gear_category",
    },
    {
        "fieldname": "av_mount_type",
        "fieldtype": "Data",
        "label": "Mount / Spigot Standard",
        "insert_after": "av_power_watts",
    },
    {
        "fieldname": "av_product_reference",
        "fieldtype": "Link",
        "label": "Product Reference",
        "options": "Gear Product Reference",
        "insert_after": "av_mount_type",
        "in_standard_filter": 1,
    },
    {
        "fieldname": "av_manufacturer_part_no",
        "fieldtype": "Data",
        "label": "Manufacturer Part No (MPN)",
        "insert_after": "av_product_reference",
    },
    {
        "fieldname": "av_product_url",
        "fieldtype": "Data",
        "label": "Official Spec URL",
        "options": "URL",
        "insert_after": "av_manufacturer_part_no",
    },
    {
        "fieldname": "av_is_composite_unit",
        "fieldtype": "Check",
        "label": "Composite Sub-Assembly Unit",
        "insert_after": "av_product_url",
    },
    {
        "fieldname": "av_is_internal_component",
        "fieldtype": "Check",
        "label": "Internal Sub-Component (Hidden from Sales)",
        "insert_after": "av_is_composite_unit",
    },
    {
        "fieldname": "av_parent_product_reference",
        "fieldtype": "Link",
        "label": "Parent Product Reference",
        "options": "Gear Product Reference",
        "insert_after": "av_is_internal_component",
    },
    {
        "fieldname": "av_component_role",
        "fieldtype": "Data",
        "label": "Component Role Code",
        "insert_after": "av_parent_product_reference",
    },
)

SERIAL_CUSTOM_FIELDS = (
    {
        "fieldname": "av_barcode",
        "fieldtype": "Data",
        "label": "AV Rental Barcode",
        "insert_after": "item_code",
        "unique": 1,
        "in_standard_filter": 1,
    },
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
        "Rental Hold": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "write", "create", "delete", "report", "export", "print"),
        "Sub Hire Order": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Maintenance Ticket": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Item Type": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Brand Template": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Product Reference": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Unit": ("read", "write", "create", "delete", "report", "export", "print"),
    },
    "Warehouse Technician": {
        "Rental Project": ("read", "report", "print"),
        "Rental Hold": ("read", "report", "print"),
        "Gear List": ("read", "write", "report", "export", "print"),
        "Rental Line": ("read", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "report", "print"),
        "Sub Hire Order": ("read", "write", "report"),
        "Gear Maintenance Ticket": ("read", "create", "report"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "write", "report", "export", "print"),
    },
    "Service Technician": {
        "Rental Project": ("read",),
        "Rental Hold": ("read",),
        "Gear List": ("read",),
        "Rental Line": ("read",),
        "Rental Event": ("read", "report"),
        "Gear Kit": ("read",),
        "Sub Hire Order": ("read",),
        "Gear Maintenance Ticket": ("read", "write", "create", "report", "export", "print"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "write", "create", "report", "export", "print"),
    },
    "Stock User": {
        "Rental Project": ("read", "write", "create", "report", "export", "print"),
        "Rental Hold": ("read", "write", "create", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "write", "create", "report", "export", "print"),
        "Sub Hire Order": ("read", "write", "create", "report", "export", "print"),
        "Gear Maintenance Ticket": ("read", "write", "create", "report", "export", "print"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "write", "create", "report", "export", "print"),
    },
    "Sales User": {
        "Rental Project": ("read", "write", "create", "report", "export", "print"),
        "Rental Hold": ("read", "write", "create", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "report", "print"),
        "Sub Hire Order": ("read", "create", "report"),
        "Gear Maintenance Ticket": ("read", "report"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "report"),
    },
}


def after_install():
    ensure_roles()
    ensure_item_custom_fields()
    ensure_serial_custom_fields()
    ensure_client_scripts()
    ensure_permissions()


def after_migrate():
    ensure_roles()
    ensure_item_custom_fields()
    ensure_serial_custom_fields()
    ensure_client_scripts()
    ensure_permissions()


def ensure_item_custom_fields():
    """Add AV rental classification fields to ERPNext Item without forking ERPNext."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Item"):
        return
    for spec in ITEM_CUSTOM_FIELDS:
        name = f"Item-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            continue
        payload = {"doctype": "Custom Field", "dt": "Item", **spec}
        frappe.get_doc(payload).insert(ignore_permissions=True)


def ensure_serial_custom_fields():
    """Add automatic AV Rental barcode field to ERPNext Serial No without forking ERPNext."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Serial No"):
        return
    for spec in SERIAL_CUSTOM_FIELDS:
        name = f"Serial No-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            continue
        payload = {"doctype": "Custom Field", "dt": "Serial No", **spec}
        frappe.get_doc(payload).insert(ignore_permissions=True)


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
