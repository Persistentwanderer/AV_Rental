"""Idempotent seed of rental-house suppliers, contacts, addresses, and partners."""

from __future__ import annotations

import os

from av_rental.rental_house_catalog import active_houses, catalog, validate_catalog

SUPPLIER_GROUP = "Rental Houses"
SKIP_ENV = "AV_RENTAL_SKIP_RENTAL_HOUSE_SEED"


def skip_requested(settings_skip: bool = False) -> bool:
    flag = (os.environ.get(SKIP_ENV) or "").strip().lower()
    return settings_skip or flag in {"1", "true", "yes", "on"}


def seed_plan(rows: list[dict] | None = None) -> dict:
    """Pure plan used by tests and by the Frappe seed."""
    rows = catalog() if rows is None else rows
    errors = validate_catalog(rows)
    if errors:
        raise ValueError("; ".join(errors[:8]))
    partners = []
    suppliers = []
    for row in rows:
        partners.append(_partner_payload(row))
        if row["operating_status"] == "Active":
            suppliers.append(_supplier_payload(row))
    return {
        "supplier_group": SUPPLIER_GROUP,
        "partners": partners,
        "suppliers": suppliers,
        "active_count": len(suppliers),
        "catalog_count": len(partners),
    }


def apply_plan(store: dict, plan: dict | None = None) -> dict:
    """Apply a seed plan to an in-memory store. Re-running creates no duplicates."""
    plan = seed_plan() if plan is None else plan
    store.setdefault("supplier_groups", set())
    store.setdefault("partners", {})
    store.setdefault("suppliers", {})
    store.setdefault("contacts", {})
    store.setdefault("addresses", {})
    created = {"partners": 0, "suppliers": 0, "contacts": 0, "addresses": 0}
    store["supplier_groups"].add(plan["supplier_group"])
    for partner in plan["partners"]:
        name = partner["partner_name"]
        if name not in store["partners"]:
            store["partners"][name] = dict(partner)
            created["partners"] += 1
        else:
            # Fill catalogue fields that are still blank; never rename.
            current = store["partners"][name]
            for key, value in partner.items():
                if value and not current.get(key):
                    current[key] = value
    for supplier in plan["suppliers"]:
        name = supplier["supplier_name"]
        if name not in store["suppliers"]:
            store["suppliers"][name] = dict(supplier)
            created["suppliers"] += 1
        contact_key = supplier["contact_name"]
        if contact_key not in store["contacts"]:
            store["contacts"][contact_key] = {
                "name": contact_key,
                "email": supplier.get("email") or "",
                "phone": supplier.get("phone") or "",
                "supplier": name,
                "is_primary_contact": 1,
            }
            created["contacts"] += 1
        address_key = supplier["address_name"]
        if address_key not in store["addresses"]:
            store["addresses"][address_key] = {
                "name": address_key,
                "address": supplier.get("address") or "",
                "supplier": name,
                "is_primary_address": 1,
            }
            created["addresses"] += 1
        partner = store["partners"].get(name)
        if partner is not None:
            partner["supplier"] = name
    return {
        "created": created,
        "partner_count": len(store["partners"]),
        "supplier_count": len(store["suppliers"]),
        "contact_count": len(store["contacts"]),
        "address_count": len(store["addresses"]),
    }


def seed_rental_houses(force: bool = False) -> dict:
    """Insert missing ERPNext records. Safe to re-run. Honours the skip flag."""
    import frappe

    settings_skip = False
    if frappe.db.exists("DocType", "AV Rental Settings"):
        settings_skip = bool(frappe.db.get_single_value("AV Rental Settings", "skip_rental_house_seed"))
    if not force and skip_requested(settings_skip):
        return {"skipped": True, "reason": "skip_rental_house_seed"}
    if not frappe.db.exists("DocType", "Partner Rental House"):
        return {"skipped": True, "reason": "Partner Rental House missing"}

    plan = seed_plan()
    _ensure_supplier_group()
    created = {"partners": 0, "suppliers": 0, "contacts": 0, "addresses": 0}
    supplier_ready = frappe.db.exists("DocType", "Supplier")
    for partner in plan["partners"]:
        if _upsert_partner(partner):
            created["partners"] += 1
    if supplier_ready:
        for supplier in plan["suppliers"]:
            result = _upsert_supplier(supplier)
            for key in ("suppliers", "contacts", "addresses"):
                created[key] += result[key]
            if result["supplier_name"]:
                frappe.db.set_value(
                    "Partner Rental House",
                    supplier["supplier_name"],
                    "supplier",
                    result["supplier_name"],
                    update_modified=False,
                )
    return {"skipped": False, "created": created, "catalog_count": plan["catalog_count"]}


def _partner_payload(row: dict) -> dict:
    return {
        "partner_name": row["partner_name"],
        "legal_name": row.get("legal_name") or "",
        "trading_name": row.get("trading_name") or row["partner_name"],
        "website": row.get("website") or "",
        "street": row.get("street") or "",
        "city": row.get("city") or "",
        "county_region": row.get("county_region") or "",
        "postcode": row.get("postcode") or "",
        "country": row.get("country") or "",
        "address": row.get("address") or "",
        "phone": row.get("phone") or "",
        "email": row.get("email") or "",
        "opening_hours": row.get("opening_hours") or "",
        "categories": row.get("categories") or "",
        "notable_brands": row.get("notable_brands") or "",
        "specialties": row.get("specialties") or "",
        "delivery_area": row.get("delivery_area") or "",
        "source_url": row.get("source_url") or "",
        "contact_checked_on": row.get("contact_checked_on") or "",
        "unverified_fields": row.get("unverified_fields") or "",
        "operating_status": row.get("operating_status") or "Active",
        "successor": row.get("successor") or "",
        "notes": row.get("notes") or "",
        "pickup_open_time": row.get("pickup_open_time") or "08:00",
        "pickup_close_time": row.get("pickup_close_time") or "18:00",
        "record_kind": "Directory",
    }


def _supplier_payload(row: dict) -> dict:
    name = row["partner_name"]
    return {
        "supplier_name": name,
        "supplier_group": SUPPLIER_GROUP,
        "supplier_type": "Company",
        "country": row.get("country") or "",
        "website": row.get("website") or "",
        "email": row.get("email") or "",
        "phone": row.get("phone") or "",
        "address": row.get("address") or "",
        "street": row.get("street") or "",
        "city": row.get("city") or "",
        "county_region": row.get("county_region") or "",
        "postcode": row.get("postcode") or "",
        "contact_name": f"{name} Hire Desk",
        "address_name": f"{name} Primary",
        "categories": row.get("categories") or "",
    }


def _ensure_supplier_group():
    import frappe

    if not frappe.db.exists("DocType", "Supplier Group"):
        return
    if not frappe.db.exists("Supplier Group", "All Supplier Groups"):
        frappe.get_doc(
            {"doctype": "Supplier Group", "supplier_group_name": "All Supplier Groups", "is_group": 1}
        ).insert(ignore_permissions=True)
    if not frappe.db.exists("Supplier Group", SUPPLIER_GROUP):
        frappe.get_doc(
            {
                "doctype": "Supplier Group",
                "supplier_group_name": SUPPLIER_GROUP,
                "parent_supplier_group": "All Supplier Groups",
                "is_group": 0,
            }
        ).insert(ignore_permissions=True)


def _upsert_partner(partner: dict) -> bool:
    import frappe

    name = partner["partner_name"]
    if frappe.db.exists("Partner Rental House", name):
        doc = frappe.get_doc("Partner Rental House", name)
        changed = False
        for key, value in partner.items():
            if key == "partner_name" or not value:
                continue
            if not doc.get(key):
                doc.set(key, value)
                changed = True
        if changed:
            doc.save(ignore_permissions=True)
        return False
    payload = {"doctype": "Partner Rental House", **partner}
    # Demo routing defaults stay in place when hours were not published.
    if not partner.get("address"):
        payload["address"] = partner["partner_name"]
    frappe.get_doc(payload).insert(ignore_permissions=True)
    return True


def _upsert_supplier(supplier: dict) -> dict:
    import frappe

    created = {"suppliers": 0, "contacts": 0, "addresses": 0, "supplier_name": ""}
    name = supplier["supplier_name"]
    if not frappe.db.exists("Supplier", name):
        doc = frappe.get_doc(
            {
                "doctype": "Supplier",
                "supplier_name": name,
                "supplier_group": supplier["supplier_group"],
                "supplier_type": "Company",
                "country": supplier.get("country") or None,
            }
        )
        if supplier.get("website") and doc.meta.has_field("website"):
            website = supplier["website"]
            field = doc.meta.get_field("website")
            limit = getattr(field, "length", None) or 140
            if len(website) <= int(limit):
                doc.website = website
        doc.insert(ignore_permissions=True)
        created["suppliers"] = 1
        name = doc.name
    created["supplier_name"] = name

    contact_name = _ensure_contact(name, supplier)
    if contact_name:
        created["contacts"] = 1 if contact_name == "created" else 0
        primary = frappe.db.get_value("Supplier", name, "supplier_primary_contact")
        contact_id = frappe.db.get_value(
            "Contact",
            {"first_name": supplier["contact_name"]},
            "name",
        ) or frappe.db.get_value("Dynamic Link", {"link_doctype": "Supplier", "link_name": name, "parenttype": "Contact"}, "parent")
        if contact_id and not primary:
            frappe.db.set_value("Supplier", name, "supplier_primary_contact", contact_id, update_modified=False)

    address_id, address_created = _ensure_address(name, supplier)
    created["addresses"] = 1 if address_created else 0
    if address_id and not frappe.db.get_value("Supplier", name, "supplier_primary_address"):
        frappe.db.set_value("Supplier", name, "supplier_primary_address", address_id, update_modified=False)
    return created


def _ensure_contact(supplier_name: str, supplier: dict) -> str:
    import frappe

    existing = frappe.db.sql(
        """
        select parent from `tabDynamic Link`
        where parenttype='Contact' and link_doctype='Supplier' and link_name=%s
        limit 1
        """,
        supplier_name,
    )
    if existing:
        return existing[0][0]
    contact = frappe.get_doc(
        {
            "doctype": "Contact",
            "first_name": supplier["contact_name"],
            "is_primary_contact": 1,
            "links": [{"link_doctype": "Supplier", "link_name": supplier_name}],
        }
    )
    if supplier.get("email"):
        contact.append("email_ids", {"email_id": supplier["email"], "is_primary": 1})
    if supplier.get("phone"):
        contact.append("phone_nos", {"phone": supplier["phone"], "is_primary_phone": 1})
    contact.insert(ignore_permissions=True)
    return "created"


def _ensure_address(supplier_name: str, supplier: dict) -> tuple[str, bool]:
    import frappe

    existing = frappe.db.sql(
        """
        select parent from `tabDynamic Link`
        where parenttype='Address' and link_doctype='Supplier' and link_name=%s
        limit 1
        """,
        supplier_name,
    )
    if existing:
        return existing[0][0], False
    address = frappe.get_doc(
        {
            "doctype": "Address",
            "address_title": supplier_name,
            "address_type": "Office",
            "address_line1": (supplier.get("street") or supplier.get("address") or supplier_name)[:240],
            "city": supplier.get("city") or "Unknown",
            "county": supplier.get("county_region") or "",
            "pincode": supplier.get("postcode") or "",
            "country": supplier.get("country") or "Ireland",
            "is_primary_address": 1,
            "is_shipping_address": 1,
            "links": [{"link_doctype": "Supplier", "link_name": supplier_name}],
        }
    )
    address.insert(ignore_permissions=True)
    return address.name, True


def partner_supplier_name(partner_name: str) -> str:
    import frappe

    if not partner_name:
        return ""
    return frappe.db.get_value("Partner Rental House", partner_name, "supplier") or ""
