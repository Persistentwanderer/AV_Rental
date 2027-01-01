from collections import defaultdict

import frappe
from frappe.utils import now_datetime

from av_rental import domain, holds

COLUMNS = [
    {"label": "Hold", "fieldname": "name", "fieldtype": "Link", "options": "Rental Hold", "width": 135},
    {"label": "Title", "fieldname": "hold_title", "fieldtype": "Data", "width": 190},
    {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 160},
    {"label": "Priority", "fieldname": "hold_priority", "fieldtype": "Data", "width": 95},
    {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100},
    {"label": "Hold Start", "fieldname": "hold_start", "fieldtype": "Datetime", "width": 155},
    {"label": "Hold End", "fieldname": "hold_end", "fieldtype": "Datetime", "width": 155},
    {"label": "Expires At", "fieldname": "expires_at", "fieldtype": "Datetime", "width": 155},
    {"label": "Hours Left", "fieldname": "hours_remaining", "fieldtype": "Float", "width": 95},
    {"label": "Line Count", "fieldname": "item_count", "fieldtype": "Int", "width": 90},
    {"label": "Challenged By", "fieldname": "challenged_by", "fieldtype": "Data", "width": 140},
    {"label": "Converted Project", "fieldname": "converted_project", "fieldtype": "Link", "options": "Rental Project", "width": 150},
]


def execute(filters=None):
    filters = filters or {}
    query_filters: dict = {}
    if filters.get("status"):
        query_filters["status"] = filters["status"]
    else:
        query_filters["status"] = ["in", list(holds.OPEN_STATUSES)]
    for key in ("hold_priority", "customer", "warehouse"):
        if filters.get(key):
            query_filters[key] = filters[key]

    rows = frappe.get_list(
        "Rental Hold", limit_page_length=0,
        filters=query_filters,
        fields=[
            "name",
            "hold_title",
            "customer",
            "hold_priority",
            "status",
            "hold_start",
            "hold_end",
            "expires_at",
            "challenged_by",
            "converted_project",
        ],
        order_by="expires_at asc",
    )
    if not rows:
        return [{**c, "label": frappe._(c["label"])} for c in COLUMNS], []

    names = [r["name"] for r in rows]
    counts: dict[str, int] = defaultdict(int)
    for child in frappe.get_all(
        "Rental Hold Item",
        filters={"parent": ["in", names], "parenttype": "Rental Hold"},
        fields=["parent"],
    ):
        counts[child["parent"]] += 1

    now_dt = domain.parse_dt(now_datetime())
    data = []
    for row in rows:
        exp_dt = domain.parse_dt(row.get("expires_at"))
        hours_left = (
            round((exp_dt - now_dt).total_seconds() / 3600.0, 1)
            if exp_dt is not None and now_dt is not None and row.get("status") in holds.OPEN_STATUSES
            else 0.0
        )
        data.append({**row, "hours_remaining": hours_left, "item_count": counts.get(row["name"], 0)})
    return [{**c, "label": frappe._(c["label"])} for c in COLUMNS], data
