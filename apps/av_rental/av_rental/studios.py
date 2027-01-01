"""Studio and venue directory for job delivery addresses.

Pure validation helpers have no Frappe imports so unit tests can run offline.
The seed writes Studio Venue records and is safe to re-run.
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from av_rental.rental_houses import EMAIL_RE, KNOWN_COUNTRIES, PHONE_RE, URL_MAX, normalize_phone, phone_digits

DATA_PATH = Path(__file__).resolve().parent / "data" / "studios.json"
ACTIVE_STATUSES = {"Active"}
INACTIVE_STATUSES = {"Closed", "Merged", "Rebranded", "Unverified", "Not a studio"}
STUDIO_TYPES = {
    "Film and TV",
    "Photo and commercial",
    "Virtual production",
    "Greenscreen and infinity cove",
}
CONTACT_FIELDS = ("phone", "email", "street", "postcode")


def load_directory(path: Path | None = None) -> dict:
    payload = json.loads((path or DATA_PATH).read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or "studios" not in payload:
        raise ValueError("studio directory must be an object with studios")
    return payload


def format_address(studio: dict) -> str:
    parts = [
        studio.get("street") or "",
        studio.get("city") or "",
        studio.get("region") or "",
        studio.get("postcode") or "",
        studio.get("country") or "",
    ]
    return ", ".join(part for part in parts if part)


def delivery_address(studio: dict) -> str:
    """Address a driver can use, plus published gate notes."""
    lines = [format_address(studio)]
    if studio.get("gate_or_entrance"):
        lines.append(studio["gate_or_entrance"])
    if studio.get("access_notes"):
        lines.append(studio["access_notes"])
    return "\n".join(line for line in lines if line)


def largest_stage_sqm(studio: dict) -> float:
    sizes = [float(stage.get("area_sqm") or 0) for stage in studio.get("stages") or []]
    return max(sizes) if sizes else 0.0


def validate_directory(payload: dict | None = None) -> list[str]:
    payload = payload or load_directory()
    errors: list[str] = []
    ids: set[str] = set()
    names: set[str] = set()
    for studio in payload.get("studios") or []:
        sid = (studio.get("id") or "").strip()
        name = (studio.get("name") or "").strip()
        status = studio.get("status") or ""
        if not sid:
            errors.append("studio missing id")
            continue
        if sid in ids:
            errors.append(f"duplicate studio id {sid}")
        ids.add(sid)
        if not name:
            errors.append(f"{sid}: missing name")
        elif name in names:
            errors.append(f"duplicate studio name {name}")
        else:
            names.add(name)
        if status not in ACTIVE_STATUSES | INACTIVE_STATUSES:
            errors.append(f"{sid}: unknown status {status}")
        if not studio.get("verified_on"):
            errors.append(f"{sid}: missing verified_on")
        source = studio.get("source_url") or ""
        if not source:
            errors.append(f"{sid}: missing source_url")
        elif len(source) > URL_MAX:
            errors.append(f"{sid}: source_url exceeds {URL_MAX} characters")
        website = (studio.get("website") or "").strip()
        if website and len(website) > URL_MAX:
            errors.append(f"{sid}: website exceeds {URL_MAX} characters")
        if status == "Active" and not website:
            errors.append(f"{sid}: active studio missing website or confirmation URL")
        elif website and not website.startswith(("http://", "https://")):
            errors.append(f"{sid}: website must be an http URL")
        country = studio.get("country") or ""
        if status == "Active" and country not in KNOWN_COUNTRIES:
            errors.append(f"{sid}: unknown country {country}")
        if status == "Active" and not (studio.get("city") or "").strip():
            errors.append(f"{sid}: missing city")
        types = studio.get("studio_types") or []
        if status == "Active" and not types:
            errors.append(f"{sid}: active studio missing studio_types")
        for kind in types:
            if kind not in STUDIO_TYPES:
                errors.append(f"{sid}: unknown studio type {kind}")
        flagged = set(studio.get("unverified_fields") or [])
        for field in CONTACT_FIELDS:
            if status == "Active" and not (studio.get(field) or "").strip() and field not in flagged:
                errors.append(f"{sid}: blank {field} must be flagged unverified")
        phone = normalize_phone(studio.get("phone") or "")
        if phone:
            if not PHONE_RE.match(phone) or not phone.startswith("+"):
                errors.append(f"{sid}: phone must use an international prefix")
            if len(phone_digits(phone)) < 8:
                errors.append(f"{sid}: phone is too short")
        email = (studio.get("email") or "").strip()
        if email and not EMAIL_RE.match(email):
            errors.append(f"{sid}: invalid email")
        for stage in studio.get("stages") or []:
            if not (stage.get("name") or "").strip():
                errors.append(f"{sid}: stage missing name")
        for supplier in studio.get("onsite_suppliers") or []:
            if not (supplier.get("rental_house_id") or "").strip():
                errors.append(f"{sid}: onsite supplier missing rental_house_id")
    return errors


def directory_counts(payload: dict | None = None) -> dict:
    payload = payload or load_directory()
    studios = payload.get("studios") or []
    active = [row for row in studios if row.get("status") == "Active"]
    by_market: Counter[str] = Counter()
    by_type: Counter[str] = Counter()
    for studio in active:
        by_market[studio.get("market") or studio.get("country") or ""] += 1
        for kind in studio.get("studio_types") or []:
            by_type[kind] += 1
    return {
        "studios": len(studios),
        "active_studios": len(active),
        "studios_by_market": dict(sorted(by_market.items())),
        "studios_by_type": dict(sorted(by_type.items())),
    }


def filter_studios(
    payload: dict,
    country: str | None = None,
    city: str | None = None,
    studio_type: str | None = None,
    min_stage_sqm: float | None = None,
    active_only: bool = True,
) -> list[dict]:
    rows = []
    for studio in payload.get("studios") or []:
        if active_only and studio.get("status") != "Active":
            continue
        if country and country not in {studio.get("country"), studio.get("market")}:
            continue
        if city and city.lower() not in (studio.get("city") or "").lower():
            continue
        if studio_type and studio_type not in (studio.get("studio_types") or []):
            continue
        if min_stage_sqm and largest_stage_sqm(studio) < float(min_stage_sqm):
            continue
        rows.append(studio)
    return rows


try:
    import frappe
except ImportError:  # offline unit tests
    frappe = None


if frappe:

    def _require_read():
        if not frappe.has_permission("Studio Venue", "read"):
            frappe.throw("Not permitted to read Studio Venue", frappe.PermissionError)

    def _require_seed():
        if frappe.session.user == "Administrator":
            return
        roles = set(frappe.get_roles(frappe.session.user))
        if not ({"System Manager"} & roles):
            frappe.throw("Only System Manager can seed the studio directory", frappe.PermissionError)

    @frappe.whitelist()
    def list_studios(
        country: str | None = None,
        city: str | None = None,
        studio_type: str | None = None,
        min_stage_sqm: float | None = None,
        active_only: int = 1,
    ):
        """Return studio venues for the job picker and Desk filters."""
        _require_read()
        filters = {}
        if int(active_only or 0):
            filters["directory_status"] = "Active"
        if country:
            filters["country"] = country
        if city:
            filters["city"] = ["like", f"%{city}%"]
        rows = frappe.get_list(
            "Studio Venue",
            filters=filters,
            fields=[
                "name",
                "studio_name",
                "city",
                "country",
                "market",
                "studio_types",
                "phone",
                "email",
                "largest_stage_sqm",
                "delivery_address",
                "directory_status",
            ],
            order_by="country asc, city asc, studio_name asc",
            limit_page_length=0,
        )
        out = []
        for row in rows:
            if studio_type and studio_type.lower() not in (row.studio_types or "").lower():
                continue
            if min_stage_sqm and float(row.largest_stage_sqm or 0) < float(min_stage_sqm):
                continue
            out.append(row)
        return {"studios": out, "count": len(out)}

    @frappe.whitelist(methods=["POST"])
    def seed_directory(countries: str | None = None, limit: int | None = None, include_inactive: int = 0, preview: int = 1):
        _require_seed()
        return seed_studio_directory(countries=countries, limit=limit, include_inactive=include_inactive, preview=preview)


def seed_studio_directory(countries: str | None = None, limit: int | None = None, include_inactive: int = 0, preview: int = 1):
    """Idempotently load studios into Studio Venue. Safe to re-run."""
    import frappe

    payload = load_directory()
    errors = validate_directory(payload)
    if errors:
        frappe.throw("Studio directory failed validation: " + "; ".join(errors[:8]))
    wanted = {part.strip() for part in (countries or "").split(",") if part.strip()}
    names = []
    written = 0
    for studio in payload.get("studios") or []:
        if studio.get("status") != "Active" and not int(include_inactive or 0):
            continue
        market = studio.get("market") or studio.get("country")
        if wanted and studio.get("country") not in wanted and market not in wanted:
            continue
        if studio["name"] in names or frappe.db.exists("Studio Venue", studio["name"]):
            continue
        names.append(studio["name"])
        if not int(preview):
            _insert_studio(studio)
            written += 1
        if limit and len(names) >= int(limit):
            break
    return {"written": written, "studios": names, "preview": bool(int(preview))}


def _partner_name(rental_house_id: str, branch_id: str) -> str:
    from av_rental.rental_houses import load_directory as load_houses
    from av_rental.rental_houses import partner_name_for

    for house in load_houses().get("houses") or []:
        if house.get("id") != rental_house_id:
            continue
        for branch in house.get("branches") or []:
            if not branch_id or branch.get("id") == branch_id:
                return partner_name_for(house, branch)
    return ""


def _insert_studio(studio: dict):
    import frappe

    name = studio["name"]
    values = {
        "studio_name": name,
        "operator": studio.get("operator") or "",
        "directory_status": studio.get("status") or "Active",
        "studio_types": ", ".join(studio.get("studio_types") or []),
        "street": studio.get("street") or "",
        "city": studio.get("city") or "",
        "region": studio.get("region") or "",
        "postcode": studio.get("postcode") or "",
        "country": studio.get("country") or "",
        "market": studio.get("market") or studio.get("country") or "",
        "phone": normalize_phone(studio.get("phone") or ""),
        "email": studio.get("email") or "",
        "website": studio.get("website") or "",
        "power_supply": studio.get("power_supply") or "",
        "lighting_grid": studio.get("lighting_grid") or "",
        "loading_access": studio.get("loading_access") or "",
        "parking_and_unit_base": studio.get("parking_and_unit_base") or "",
        "workshops": studio.get("workshops") or "",
        "gate_or_entrance": studio.get("gate_or_entrance") or "",
        "loading_times": studio.get("loading_times") or "",
        "access_notes": studio.get("access_notes") or "",
        "delivery_address": delivery_address(studio),
        "largest_stage_sqm": largest_stage_sqm(studio),
        "source_url": studio.get("source_url") or "",
        "verified_on": studio.get("verified_on") or "",
        "unverified_fields": ", ".join(studio.get("unverified_fields") or []),
        "notes": studio.get("notes") or "",
    }
    doc = frappe.get_doc({"doctype": "Studio Venue", **values})
    doc.set("stages", [])
    for stage in studio.get("stages") or []:
        doc.append(
            "stages",
            {
                "stage_name": stage.get("name"),
                "area_sqm": stage.get("area_sqm") or 0,
                "area_sqft": stage.get("area_sqft") or 0,
                "clear_height": stage.get("clear_height") or "",
                "cyc": 1 if stage.get("cyc") else 0,
                "led_volume": 1 if stage.get("led_volume") else 0,
                "soundproof": 1 if stage.get("soundproof") else 0,
            },
        )
    doc.set("onsite_suppliers", [])
    for supplier in studio.get("onsite_suppliers") or []:
        partner = _partner_name(supplier.get("rental_house_id") or "", supplier.get("branch_id") or "")
        doc.append(
            "onsite_suppliers",
            {
                "rental_house_id": supplier.get("rental_house_id"),
                "partner_rental_house": partner if partner and frappe.db.exists("Partner Rental House", partner) else "",
                "notes": supplier.get("notes") or "",
            },
        )
    doc.insert()
