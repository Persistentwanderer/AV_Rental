"""International rental-house directory for sub-hire.

Pure validation helpers have no Frappe imports so unit tests can run offline.
The seed writes ERPNext Supplier, Contact, Address and Partner Rental House
records and is safe to re-run.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "rental_houses.json"
URL_MAX = 512
PHONE_RE = re.compile(r"^\+[1-9][0-9 ()-]{6,22}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ACTIVE_STATUSES = {"Active"}
INACTIVE_STATUSES = {"Closed", "Merged", "Rebranded", "Unverified", "Not a rental house"}
KNOWN_COUNTRIES = {
    "Ireland",
    "United Kingdom",
    "France",
    "United States",
    "Hong Kong",
    "Spain",
    "Belgium",
    "Netherlands",
    "Germany",
    "Italy",
    "Singapore",
    "China",
    "Japan",
    "Taiwan",
    "United Arab Emirates",
    "Australia",
    "Portugal",
    "Switzerland",
    "Austria",
    "Czech Republic",
    "Hungary",
    "Poland",
    "Malta",
    "Sweden",
    "Denmark",
    "Norway",
    "Finland",
    "Canada",
    "Korea, Republic of",
    "Thailand",
    "Malaysia",
    "Philippines",
    "Vietnam",
    "India",
    "South Africa",
    "Morocco",
    "Mexico",
    "New Zealand",
    "Puerto Rico",
}
KNOWN_CATEGORIES = {
    "Camera",
    "Lenses",
    "Lighting",
    "Grip",
    "Generators and Power",
    "Sound",
    "AV",
    "LED Screens",
    "Staging",
    "Rigging and Truss",
    "Event Production",
}
SUPPLIER_GROUP = "Rental Houses"
KNOWN_SUPPLIER_TYPES = {
    "Dry hire",
    "Sub-hire only",
    "Long-term lease",
    "Show lease",
    "Manufacturer direct",
    "Rent-to-own or finance",
}
LEASE_TERM_FIELDS = (
    "minimum_term",
    "rate_basis",
    "show_or_season_rates",
    "damage_waiver_or_insurance",
    "deposit",
    "delivery_and_support",
)


def load_directory(path: Path | None = None) -> dict:
    payload = json.loads((path or DATA_PATH).read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or "houses" not in payload:
        raise ValueError("rental house directory must be an object with houses")
    return payload


def normalize_phone(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def phone_digits(value: str) -> str:
    return re.sub(r"\D", "", value or "")


def validate_directory(payload: dict | None = None) -> list[str]:
    payload = payload or load_directory()
    errors: list[str] = []
    house_ids: set[str] = set()
    branch_ids: set[str] = set()
    trading_names: set[str] = set()
    for house in payload.get("houses") or []:
        hid = (house.get("id") or "").strip()
        name = (house.get("trading_name") or "").strip()
        status = house.get("status") or ""
        if not hid:
            errors.append("house missing id")
            continue
        if hid in house_ids:
            errors.append(f"duplicate house id {hid}")
        house_ids.add(hid)
        if not name:
            errors.append(f"{hid}: missing trading_name")
        elif name in trading_names:
            errors.append(f"duplicate trading_name {name}")
        else:
            trading_names.add(name)
        if status not in ACTIVE_STATUSES | INACTIVE_STATUSES:
            errors.append(f"{hid}: unknown status {status}")
        website = house.get("website") or ""
        source = house.get("source_url") or ""
        if website and len(website) > URL_MAX:
            errors.append(f"{hid}: website exceeds {URL_MAX} characters")
        if source and len(source) > URL_MAX:
            errors.append(f"{hid}: source_url exceeds {URL_MAX} characters")
        if status == "Active":
            if not house.get("verified_on"):
                errors.append(f"{hid}: active house missing verified_on")
            if not source:
                errors.append(f"{hid}: active house missing source_url")
            if not house.get("branches"):
                errors.append(f"{hid}: active house has no branches")
        for cat in house.get("categories") or []:
            if cat not in KNOWN_CATEGORIES:
                errors.append(f"{hid}: unknown category {cat}")
        lease = house.get("lease")
        if lease:
            errors.extend(_validate_lease(hid, lease))
        for branch in house.get("branches") or []:
            bid = (branch.get("id") or "").strip()
            if not bid:
                errors.append(f"{hid}: branch missing id")
                continue
            if bid in branch_ids:
                errors.append(f"duplicate branch id {bid}")
            branch_ids.add(bid)
            country = branch.get("country") or ""
            if country not in KNOWN_COUNTRIES:
                errors.append(f"{bid}: unknown country {country}")
            if not (branch.get("city") or "").strip():
                errors.append(f"{bid}: missing city")
            if not (branch.get("source_url") or "").strip() and status == "Active":
                errors.append(f"{bid}: missing source_url")
            if not branch.get("verified_on"):
                errors.append(f"{bid}: missing verified_on")
            phone = normalize_phone(branch.get("phone") or "")
            if phone:
                if not PHONE_RE.match(phone) or not phone.startswith("+"):
                    errors.append(f"{bid}: phone must use an international prefix")
                if len(phone_digits(phone)) < 8:
                    errors.append(f"{bid}: phone is too short")
            elif status == "Active" and "phone" not in (branch.get("unverified_fields") or []):
                errors.append(f"{bid}: blank phone must be flagged unverified")
            email = (branch.get("email") or "").strip()
            if email and not EMAIL_RE.match(email):
                errors.append(f"{bid}: invalid email")
            if email and email.split("@")[0] in {"john", "jane"}:
                errors.append(f"{bid}: personal-looking mailbox")
            for url_field in ("source_url",):
                url = branch.get(url_field) or ""
                if url and len(url) > URL_MAX:
                    errors.append(f"{bid}: {url_field} exceeds {URL_MAX} characters")
            if status == "Active" and not (branch.get("street") or "").strip():
                if "street" not in (branch.get("unverified_fields") or []):
                    errors.append(f"{bid}: blank street must be flagged unverified")
    return errors


def _validate_lease(hid: str, lease: dict) -> list[str]:
    errors = []
    types = lease.get("supplier_types") or []
    if not types:
        errors.append(f"{hid}: lease block missing supplier_types")
    for kind in types:
        if kind not in KNOWN_SUPPLIER_TYPES:
            errors.append(f"{hid}: unknown supplier type {kind}")
    source = lease.get("source_url") or ""
    if not source:
        errors.append(f"{hid}: lease terms missing source_url")
    elif len(source) > URL_MAX:
        errors.append(f"{hid}: lease source_url exceeds {URL_MAX} characters")
    flagged = set(lease.get("unverified_fields") or [])
    for field in LEASE_TERM_FIELDS:
        value = (lease.get(field) or "").strip()
        if not value and field not in flagged:
            errors.append(f"{hid}: blank lease {field} must be flagged unverified")
    return errors


def directory_counts(payload: dict | None = None) -> dict:
    payload = payload or load_directory()
    houses = payload.get("houses") or []
    active = [h for h in houses if h.get("status") == "Active"]
    by_country: Counter[str] = Counter()
    by_market: Counter[str] = Counter()
    by_category: Counter[str] = Counter()
    branches = 0
    for house in active:
        for cat in house.get("categories") or []:
            by_category[cat] += 1
        seen_countries = set()
        seen_markets = set()
        for branch in house.get("branches") or []:
            branches += 1
            country = branch.get("country") or ""
            market = branch.get("market") or country
            if country not in seen_countries:
                by_country[country] += 1
                seen_countries.add(country)
            if market not in seen_markets:
                by_market[market] += 1
                seen_markets.add(market)
    return {
        "houses": len(houses),
        "active_houses": len(active),
        "active_branches": branches,
        "houses_by_country": dict(sorted(by_country.items())),
        "houses_by_market": dict(sorted(by_market.items())),
        "houses_by_category": dict(sorted(by_category.items())),
    }


def filter_houses(payload: dict, countries: list[str] | None = None, limit: int | None = None) -> list[dict]:
    houses = list(payload.get("houses") or [])
    if countries:
        wanted = {c.strip() for c in countries if c and c.strip()}
        filtered = []
        for house in houses:
            markets = {(b.get("market") or b.get("country")) for b in house.get("branches") or []}
            countries_present = {b.get("country") for b in house.get("branches") or []}
            if markets & wanted or countries_present & wanted:
                clone = dict(house)
                clone["branches"] = [
                    b
                    for b in house.get("branches") or []
                    if (b.get("market") in wanted or b.get("country") in wanted)
                ]
                if clone["branches"] or house.get("status") != "Active":
                    filtered.append(clone)
        houses = filtered
    if limit is not None:
        houses = houses[: max(int(limit), 0)]
    return houses


def partner_name_for(house: dict, branch: dict) -> str:
    return f"{house['trading_name']} ({branch['branch_name']})"


def format_address(branch: dict) -> str:
    parts = [
        branch.get("street") or "",
        branch.get("city") or "",
        branch.get("region") or "",
        branch.get("postcode") or "",
        branch.get("country") or "",
    ]
    return ", ".join(p for p in parts if p)


def _require_directory_read():
    import frappe

    if frappe.session.user == "Administrator":
        return
    if not frappe.has_permission("Partner Rental House", "read"):
        frappe.throw("Not permitted to read Partner Rental House", frappe.PermissionError)


def _require_directory_seed():
    import frappe

    if frappe.session.user == "Administrator":
        return
    roles = set(frappe.get_roles(frappe.session.user))
    if not ({"System Manager", "Rental Manager"} & roles):
        frappe.throw("Only System Manager or Rental Manager can seed the rental house directory", frappe.PermissionError)


try:
    import frappe
except ImportError:  # offline unit tests
    frappe = None


if frappe:

    @frappe.whitelist()
    def list_rental_houses(country: str | None = None, city: str | None = None, category: str | None = None, brand: str | None = None, active_only: int = 1):
        """Return directory branches for the sub-hire picker and Desk filters."""
        _require_directory_read()
        filters = {}
        if int(active_only or 0):
            filters["directory_status"] = "Active"
        if country:
            filters["country"] = country
        if city:
            filters["city"] = city
        rows = frappe.get_list(
            "Partner Rental House",
            filters=filters,
            fields=[
                "name",
                "partner_name",
                "supplier",
                "branch_name",
                "city",
                "country",
                "market",
                "address",
                "phone",
                "email",
                "website",
                "categories",
                "brands",
                "directory_status",
                "opening_hours",
            ],
            order_by="country asc, city asc, partner_name asc",
            limit_page_length=0,
        )
        out = []
        for row in rows:
            if category and category.lower() not in (row.categories or "").lower():
                continue
            if brand and brand.lower() not in (row.brands or "").lower():
                continue
            out.append(row)
        return {"houses": out, "count": len(out)}

    @frappe.whitelist()
    def seed_directory(countries: str | None = None, limit: int | None = None, include_inactive: int = 1):
        _require_directory_seed()
        return seed_rental_house_directory(countries=countries, limit=limit, include_inactive=include_inactive)


def seed_rental_house_directory(countries: str | None = None, limit: int | None = None, include_inactive: int = 1):
    """Idempotently load the directory into ERPNext. Safe to re-run."""
    import frappe

    payload = load_directory()
    errors = validate_directory(payload)
    if errors:
        frappe.throw("Rental house directory failed validation: " + "; ".join(errors[:8]))

    country_list = [c.strip() for c in (countries or "").split(",") if c.strip()] or None
    houses = filter_houses(payload, country_list, int(limit) if limit else None)
    if not int(include_inactive or 0):
        houses = [h for h in houses if h.get("status") == "Active"]

    _ensure_supplier_group()
    created = {"suppliers": 0, "branches": 0, "updated": 0}
    for house in houses:
        supplier_name = _upsert_supplier(house)
        if house.get("status") != "Active":
            continue
        for branch in house.get("branches") or []:
            _upsert_branch(house, branch, supplier_name)
            created["branches"] += 1
        created["suppliers"] += 1
    frappe.db.commit()
    return {"ok": True, "counts": directory_counts(payload), "loaded": created}


def _ensure_supplier_group():
    import frappe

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


def _upsert_supplier(house: dict) -> str:
    import frappe

    name = house["trading_name"]
    disabled = 0 if house.get("status") == "Active" else 1
    country = ""
    currency = house.get("default_currency") or ""
    if house.get("branches"):
        country = house["branches"][0].get("country") or ""
        currency = house["branches"][0].get("currency") or currency
    values = {
        "supplier_name": name,
        "supplier_group": SUPPLIER_GROUP,
        "supplier_type": "Company",
        "country": country,
        "default_currency": currency,
        "website": (house.get("website") or "")[:140],
        "disabled": disabled,
    }
    existing = frappe.db.get_value("Supplier", {"supplier_name": name}, "name")
    if existing:
        doc = frappe.get_doc("Supplier", existing)
        changed = False
        for key, value in values.items():
            if key == "supplier_name":
                continue
            if value and doc.get(key) != value:
                doc.set(key, value)
                changed = True
        if changed:
            doc.save(ignore_permissions=True)
        _set_supplier_custom_fields(doc, house)
        return doc.name
    doc = frappe.get_doc({"doctype": "Supplier", **values})
    doc.insert(ignore_permissions=True)
    _set_supplier_custom_fields(doc, house)
    return doc.name


def _set_supplier_custom_fields(doc, house: dict):
    mapping = {
        "av_rental_house_id": house.get("id"),
        "av_directory_status": house.get("status"),
        "av_categories": ", ".join(house.get("categories") or []),
        "av_brands": ", ".join(house.get("brands") or []),
        "av_source_url": house.get("source_url") or "",
        "av_verified_on": house.get("verified_on") or "",
        "av_unverified_fields": ", ".join(house.get("unverified_fields") or []),
        "av_website": house.get("website") or "",
        **_lease_supplier_values(house),
    }
    dirty = False
    for field, value in mapping.items():
        if hasattr(doc, field) or field in doc.as_dict():
            if (doc.get(field) or "") != (value or ""):
                doc.set(field, value)
                dirty = True
    if dirty:
        doc.save(ignore_permissions=True)


def _lease_supplier_values(house: dict) -> dict:
    lease = house.get("lease") or {}
    return {
        "av_supplier_types": ", ".join(lease.get("supplier_types") or []),
        "av_lease_minimum_term": lease.get("minimum_term") or "",
        "av_lease_rate_basis": lease.get("rate_basis") or "",
        "av_lease_show_rates": lease.get("show_or_season_rates") or "",
        "av_lease_insurance": lease.get("damage_waiver_or_insurance") or "",
        "av_lease_deposit": lease.get("deposit") or "",
        "av_lease_support": lease.get("delivery_and_support") or "",
        "av_lease_source_url": lease.get("source_url") or "",
        "av_lease_unverified_fields": ", ".join(lease.get("unverified_fields") or []),
    }


def _upsert_branch(house: dict, branch: dict, supplier_name: str):
    import frappe

    partner_name = partner_name_for(house, branch)
    address_text = format_address(branch) or partner_name
    values = {
        "partner_name": partner_name,
        "city": branch.get("city") or "",
        "address": address_text[:140] if len(address_text) > 140 else address_text,
        "country": branch.get("country") or "",
        "market": branch.get("market") or branch.get("country") or "",
        "region": branch.get("region") or "",
        "postcode": branch.get("postcode") or "",
        "street": branch.get("street") or "",
        "website": house.get("website") or "",
        "phone": normalize_phone(branch.get("phone") or ""),
        "email": branch.get("email") or "",
        "opening_hours": branch.get("opening_hours") or "",
        "currency": branch.get("currency") or house.get("default_currency") or "",
        "languages": ", ".join(branch.get("languages") or house.get("languages") or []),
        "categories": ", ".join(house.get("categories") or []),
        "brands": ", ".join(house.get("brands") or []),
        "delivery_area": branch.get("delivery_area") or house.get("delivery_area") or "",
        "source_url": branch.get("source_url") or house.get("source_url") or "",
        "verified_on": branch.get("verified_on") or house.get("verified_on") or "",
        "unverified_fields": ", ".join(branch.get("unverified_fields") or []),
        "directory_status": house.get("status") or "Active",
        "supplier": supplier_name,
        "branch_name": branch.get("branch_name") or "",
        "specialties": ", ".join((house.get("categories") or [])[:4]),
        "notes": branch.get("notes") or house.get("notes") or "",
        "supplier_types": ", ".join((house.get("lease") or {}).get("supplier_types") or []),
        "lease_minimum_term": (house.get("lease") or {}).get("minimum_term") or "",
        "lease_rate_basis": (house.get("lease") or {}).get("rate_basis") or "",
        "lease_show_rates": (house.get("lease") or {}).get("show_or_season_rates") or "",
        "lease_insurance": (house.get("lease") or {}).get("damage_waiver_or_insurance") or "",
        "lease_deposit": (house.get("lease") or {}).get("deposit") or "",
        "lease_support": (house.get("lease") or {}).get("delivery_and_support") or "",
        "lease_terms_source_url": (house.get("lease") or {}).get("source_url") or "",
        "lease_unverified_fields": ", ".join((house.get("lease") or {}).get("unverified_fields") or []),
        "pickup_open_time": "08:00",
        "pickup_close_time": "18:00",
    }
    if frappe.db.exists("Partner Rental House", partner_name):
        doc = frappe.get_doc("Partner Rental House", partner_name)
        for key, value in values.items():
            if key == "partner_name":
                continue
            doc.set(key, value)
        doc.save(ignore_permissions=True)
    else:
        frappe.get_doc({"doctype": "Partner Rental House", **values}).insert(ignore_permissions=True)

    _upsert_address(supplier_name, house, branch)
    _upsert_contact(supplier_name, house, branch)


def _upsert_address(supplier_name: str, house: dict, branch: dict):
    import frappe

    title = partner_name_for(house, branch)
    existing = frappe.db.get_value("Address", {"address_title": title, "address_type": "Shipping"}, "name")
    payload = {
        "address_title": title,
        "address_type": "Shipping",
        "address_line1": (branch.get("street") or title)[:240],
        "city": branch.get("city") or "Unknown",
        "state": branch.get("region") or "",
        "pincode": branch.get("postcode") or "",
        "country": branch.get("country") or "",
        "phone": normalize_phone(branch.get("phone") or ""),
        "email_id": branch.get("email") or "",
        "links": [{"link_doctype": "Supplier", "link_name": supplier_name}],
    }
    if existing:
        doc = frappe.get_doc("Address", existing)
        for key, value in payload.items():
            if key == "links":
                continue
            doc.set(key, value)
        doc.save(ignore_permissions=True)
        return
    if not payload["country"] or not frappe.db.exists("Country", payload["country"]):
        return
    frappe.get_doc({"doctype": "Address", **payload}).insert(ignore_permissions=True)


def _upsert_contact(supplier_name: str, house: dict, branch: dict):
    import frappe

    first = f"{house['trading_name']} {branch['branch_name']} Hire Desk"
    existing = frappe.db.get_value("Contact", {"first_name": first}, "name")
    payload = {
        "first_name": first,
        "is_primary_contact": 1 if branch is (house.get("branches") or [None])[0] else 0,
        "links": [{"link_doctype": "Supplier", "link_name": supplier_name}],
    }
    email = (branch.get("email") or "").strip()
    phone = normalize_phone(branch.get("phone") or "")
    if existing:
        doc = frappe.get_doc("Contact", existing)
        if email and not any(row.email_id == email for row in doc.email_ids):
            doc.append("email_ids", {"email_id": email, "is_primary": 1})
        if phone and not any(row.phone == phone for row in doc.phone_nos):
            doc.append("phone_nos", {"phone": phone, "is_primary_phone": 1})
        doc.save(ignore_permissions=True)
        return
    doc = frappe.get_doc({"doctype": "Contact", **payload})
    if email:
        doc.append("email_ids", {"email_id": email, "is_primary": 1})
    if phone:
        doc.append("phone_nos", {"phone": phone, "is_primary_phone": 1})
    doc.insert(ignore_permissions=True)
