import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
    filters = filters or {}
    grouped = filters.get("group_by_item") in (1, "1")
    columns = [
        {"fieldname": "item_code", "label": _("Item"), "fieldtype": "Link", "options": "Item", "width": 175},
        {"fieldname": "repair_cost", "label": _("Repair Cost"), "fieldtype": "Currency", "width": 130},
    ]
    if grouped:
        columns.append({"fieldname": "tickets", "label": _("Tickets"), "fieldtype": "Int"})
    else:
        columns.extend([
            {"fieldname": "name", "label": _("Ticket"), "fieldtype": "Link", "options": "Gear Maintenance Ticket", "width": 165},
            {"fieldname": "serial_no", "label": _("Serial No"), "fieldtype": "Data", "width": 135},
            {"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 120},
            {"fieldname": "reported_on", "label": _("Reported On"), "fieldtype": "Datetime", "width": 165},
            {"fieldname": "resolved_on", "label": _("Resolved On"), "fieldtype": "Datetime", "width": 165},
        ])
    rows = frappe.get_list(
        "Gear Maintenance Ticket", fields=["name", "item_code", "repair_cost", "serial_no", "status", "reported_on", "resolved_on"],
        filters={k: filters[k] for k in ("item_code", "warehouse", "status") if filters.get(k)},
        order_by="reported_on desc", limit_page_length=0,
    )
    if grouped:
        totals = {}
        for row in rows:
            summary = totals.setdefault(row.item_code, dict(item_code=row.item_code, tickets=0, repair_cost=0))
            summary["tickets"] += 1
            summary["repair_cost"] += flt(row.repair_cost)
        rows = list(totals.values())
    return columns, rows
