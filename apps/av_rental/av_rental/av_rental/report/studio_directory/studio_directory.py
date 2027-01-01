import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    query = {}
    if filters.get("country"):
        query["country"] = filters["country"]
    if filters.get("city"):
        query["city"] = ["like", f"%{filters['city']}%"]
    if filters.get("directory_status"):
        query["directory_status"] = filters["directory_status"]
    rows = frappe.get_list(
        "Studio Venue",
        filters=query,
        fields=[
            "name",
            "studio_name",
            "operator",
            "country",
            "market",
            "city",
            "street",
            "postcode",
            "phone",
            "email",
            "studio_types",
            "largest_stage_sqm",
            "delivery_address",
            "directory_status",
            "verified_on",
            "notes",
        ],
        order_by="country asc, city asc, studio_name asc",
        limit_page_length=0,
    )
    studio_type = (filters.get("studio_type") or "").strip().lower()
    minimum = float(filters.get("min_stage_sqm") or 0)
    filtered = []
    for row in rows:
        if studio_type and studio_type not in (row.studio_types or "").lower():
            continue
        if minimum and float(row.largest_stage_sqm or 0) < minimum:
            continue
        filtered.append(row)
    columns = [
        {"label": _("Studio"), "fieldname": "name", "fieldtype": "Link", "options": "Studio Venue", "width": 220},
        {"label": _("Country"), "fieldname": "country", "fieldtype": "Data", "width": 130},
        {"label": _("City"), "fieldname": "city", "fieldtype": "Data", "width": 130},
        {"label": _("Studio Types"), "fieldname": "studio_types", "fieldtype": "Data", "width": 200},
        {"label": _("Largest Stage m2"), "fieldname": "largest_stage_sqm", "fieldtype": "Float", "width": 130},
        {"label": _("Phone"), "fieldname": "phone", "fieldtype": "Data", "width": 140},
        {"label": _("Bookings Email"), "fieldname": "email", "fieldtype": "Data", "width": 200},
        {"label": _("Delivery Address"), "fieldname": "delivery_address", "fieldtype": "Data", "width": 280},
        {"label": _("Directory Status"), "fieldname": "directory_status", "fieldtype": "Data", "width": 120},
        {"label": _("Notes"), "fieldname": "notes", "fieldtype": "Data", "width": 240},
    ]
    return columns, filtered
