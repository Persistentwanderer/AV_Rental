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
        "Partner Rental House",
        filters=query,
        fields=[
            "name",
            "partner_name",
            "supplier",
            "branch_name",
            "country",
            "market",
            "city",
            "address",
            "phone",
            "email",
            "website",
            "categories",
            "brands",
            "directory_status",
            "opening_hours",
            "currency",
            "verified_on",
            "unverified_fields",
            "notes",
        ],
        order_by="country asc, city asc, partner_name asc",
        limit_page_length=0,
    )
    category = (filters.get("category") or "").strip().lower()
    brand = (filters.get("brand") or "").strip().lower()
    filtered = []
    for row in rows:
        if category and category not in (row.categories or "").lower():
            continue
        if brand and brand not in (row.brands or "").lower():
            continue
        filtered.append(row)
    columns = [
        {"label": _("Partner Rental House"), "fieldname": "name", "fieldtype": "Link", "options": "Partner Rental House", "width": 240},
        {"label": _("Supplier"), "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": _("Country"), "fieldname": "country", "fieldtype": "Data", "width": 130},
        {"label": _("City"), "fieldname": "city", "fieldtype": "Data", "width": 130},
        {"label": _("Phone"), "fieldname": "phone", "fieldtype": "Data", "width": 150},
        {"label": _("Hire Desk Email"), "fieldname": "email", "fieldtype": "Data", "width": 200},
        {"label": _("Categories"), "fieldname": "categories", "fieldtype": "Data", "width": 220},
        {"label": _("Brands"), "fieldname": "brands", "fieldtype": "Data", "width": 160},
        {"label": _("Directory Status"), "fieldname": "directory_status", "fieldtype": "Data", "width": 120},
        {"label": _("Verified On"), "fieldname": "verified_on", "fieldtype": "Date", "width": 110},
        {"label": _("Notes"), "fieldname": "notes", "fieldtype": "Data", "width": 280},
    ]
    return columns, filtered
