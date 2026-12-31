import frappe
from frappe import _


def execute(filters=None):
    filters = filters or {}
    db_filters = {}
    status = filters.get("operating_status")
    if status:
        db_filters["operating_status"] = status
    kind = filters.get("record_kind") or "Directory"
    if kind:
        db_filters["record_kind"] = kind
    country = filters.get("country")
    if country == "Ireland":
        db_filters["country"] = "Ireland"
    elif country == "United Kingdom":
        db_filters["country"] = "United Kingdom"
        db_filters["county_region"] = ["!=", "Northern Ireland"]
    elif country == "Northern Ireland":
        db_filters["county_region"] = "Northern Ireland"

    houses = frappe.get_all(
        "Partner Rental House",
        filters=db_filters,
        fields=[
            "name",
            "partner_name",
            "operating_status",
            "country",
            "county_region",
            "city",
            "categories",
            "phone",
            "email",
            "website",
            "supplier",
            "unverified_fields",
        ],
        order_by="partner_name asc",
    )
    category = filters.get("category")
    rows = []
    for house in houses:
        if category:
            cats = [c.strip() for c in str(house.categories or "").split(",")]
            if category not in cats:
                continue
        rows.append(house)
    columns = [
        dict(fieldname="partner_name", label=_("Partner Rental House"), fieldtype="Link", options="Partner Rental House", width=240),
        dict(fieldname="operating_status", label=_("Operating Status"), fieldtype="Data", width=120),
        dict(fieldname="country", label=_("Country"), fieldtype="Data", width=130),
        dict(fieldname="county_region", label=_("County or Region"), fieldtype="Data", width=150),
        dict(fieldname="city", label=_("City"), fieldtype="Data", width=140),
        dict(fieldname="categories", label=_("Service Categories"), fieldtype="Data", width=220),
        dict(fieldname="phone", label=_("Main Phone"), fieldtype="Data", width=150),
        dict(fieldname="email", label=_("Hire Email"), fieldtype="Data", width=220),
        dict(fieldname="website", label=_("Website"), fieldtype="Data", width=220),
        dict(fieldname="supplier", label=_("Supplier"), fieldtype="Link", options="Supplier", width=220),
        dict(fieldname="unverified_fields", label=_("Unverified Fields"), fieldtype="Data", width=180),
    ]
    return columns, rows
