"""Desk endpoints for the rental-house directory."""

from __future__ import annotations

import frappe

from av_rental.rental_house_seed import partner_supplier_name, seed_rental_houses


@frappe.whitelist()
def get_partner_supplier(partner_name: str | None = None):
    frappe.has_permission("Partner Rental House", "read", throw=True)
    return {"supplier": partner_supplier_name(partner_name or "")}


@frappe.whitelist()
def seed_directory():
    frappe.only_for(("System Manager", "Rental Manager"))
    return seed_rental_houses(force=True)
