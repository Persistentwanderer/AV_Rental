"""Install desk actions, gear-house roles, and role permissions."""

from __future__ import annotations

import os

import frappe

SCRIPTS = (
    ("Sales Invoice", "invoice_delivery.js", "AV Rental Invoice Delivery"),
    ("Rental Insurance Submission", "insurance_submission.js", "AV Rental Insurance Review"),
    ("Rental Request", "rental_request.js", "AV Rental Request Review"),
    ("Item", "item_webshop.js", "AV Rental Webshop"),
    ("Gear List", "gear_list.js", "AV Rental Gear List"),
    ("Rental Line", "rental_line.js", "AV Rental Rental Line"),
    ("Rental Project", "rental_project.js", "AV Rental Rental Project"),
    ("Rental Hold", "rental_hold.js", "AV Rental Rental Hold"),
    ("Rental Unit", "rental_unit.js", "AV Rental Rental Unit"),
    ("Sub Hire RFQ", "sub_hire_rfq.js", "AV Rental Supplier Offers"),
    ("Sub Hire Order", "sub_hire_order.js", "AV Rental Sub Hire Order"),
    ("Gear Maintenance Ticket", "gear_maintenance_ticket.js", "AV Rental Gear Maintenance Ticket"),
    ("Gear Item Type", "gear_item_type.js", "AV Rental Gear Item Type"),
    ("Gear Brand Template", "gear_brand_template.js", "AV Rental Gear Brand Template"),
    ("Gear Product Reference", "gear_product_reference.js", "AV Rental Gear Product Reference"),
    ("Partner Rental House", "partner_rental_house.js", "AV Rental Partner Rental House"),
    ("Supplier Lease Agreement", "supplier_lease_agreement.js", "AV Rental Supplier Lease Agreement"),
    ("Studio Venue", "studio_venue.js", "AV Rental Studio Venue"),
    ("AV Rental Settings", "av_rental_settings.js", "AV Rental Settings"),
    ("Customer Intake", "customer_intake.js", "AV Rental Customer Intake"),
    ("Job Enquiry", "job_enquiry.js", "AV Rental Job Enquiry"),
)

WAREHOUSE_CUSTOM_FIELDS = (
    {
        "fieldname": "av_address",
        "fieldtype": "Data",
        "label": "AV Warehouse Address",
        "insert_after": "company",
    },
    {
        "fieldname": "av_latitude",
        "fieldtype": "Float",
        "label": "AV Latitude",
        "precision": "6",
        "insert_after": "av_address",
    },
    {
        "fieldname": "av_longitude",
        "fieldtype": "Float",
        "label": "AV Longitude",
        "precision": "6",
        "insert_after": "av_latitude",
    },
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
        "length": 512,
        "fieldtype": "Data",
        "label": "Product page URL",
        "options": "URL",
        "insert_after": "av_manufacturer_part_no",
    },
    {
        "fieldname": "av_image_source_url",
        "length": 512,
        "fieldtype": "Data",
        "label": "Image source URL",
        "options": "URL",
        "insert_after": "av_product_url",
    },
    {
        "fieldname": "av_is_composite_unit",
        "fieldtype": "Check",
        "label": "Composite Sub-Assembly Unit",
        "insert_after": "av_image_source_url",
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
    {"fieldname": "av_internal_remarks", "fieldtype": "Small Text", "label": "Internal Remarks", "print_hide": 1,
     "insert_after": "av_product_reference"},
    {"fieldname": "av_external_remarks", "fieldtype": "Small Text", "label": "External Remarks",
     "insert_after": "av_internal_remarks"},
    {"fieldname": "av_alternative_item", "fieldtype": "Link", "label": "Approved Alternative",
     "options": "Item", "insert_after": "av_external_remarks"},

)

SUPPLIER_CUSTOM_FIELDS = (
    {"fieldname": "av_rental_house_id", "fieldtype": "Data", "label": "Rental House ID", "insert_after": "supplier_name"},
    {"fieldname": "av_directory_status", "fieldtype": "Data", "label": "Directory Status", "insert_after": "av_rental_house_id"},
    {"fieldname": "av_categories", "fieldtype": "Data", "label": "Rental Categories", "insert_after": "av_directory_status"},
    {"fieldname": "av_brands", "fieldtype": "Data", "label": "Rental Brands", "insert_after": "av_categories"},
    {"fieldname": "av_website", "fieldtype": "Data", "label": "Rental House Website", "length": 512, "insert_after": "av_brands"},
    {"fieldname": "av_source_url", "fieldtype": "Data", "label": "Directory Source URL", "length": 512, "insert_after": "av_website"},
    {"fieldname": "av_verified_on", "fieldtype": "Date", "label": "Directory Verified On", "insert_after": "av_source_url"},
    {"fieldname": "av_unverified_fields", "fieldtype": "Small Text", "label": "Unverified Directory Fields", "insert_after": "av_verified_on"},
    {"fieldname": "av_supplier_types", "fieldtype": "Data", "label": "Supplier Types", "insert_after": "av_unverified_fields"},
    {"fieldname": "av_lease_minimum_term", "fieldtype": "Data", "label": "Published Minimum Lease Term", "insert_after": "av_supplier_types"},
    {"fieldname": "av_lease_rate_basis", "fieldtype": "Data", "label": "Published Lease Rate Basis", "insert_after": "av_lease_minimum_term"},
    {"fieldname": "av_lease_show_rates", "fieldtype": "Small Text", "label": "Published Show or Season Rates", "insert_after": "av_lease_rate_basis"},
    {"fieldname": "av_lease_insurance", "fieldtype": "Small Text", "label": "Published Insurance Requirements", "insert_after": "av_lease_show_rates"},
    {"fieldname": "av_lease_deposit", "fieldtype": "Data", "label": "Published Deposit Terms", "insert_after": "av_lease_insurance"},
    {"fieldname": "av_lease_support", "fieldtype": "Small Text", "label": "Published Delivery and Support", "insert_after": "av_lease_deposit"},
    {"fieldname": "av_lease_source_url", "fieldtype": "Data", "label": "Lease Terms Source URL", "length": 512, "insert_after": "av_lease_support"},
    {"fieldname": "av_lease_unverified_fields", "fieldtype": "Small Text", "label": "Unverified Lease Fields", "insert_after": "av_lease_source_url"},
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

CUSTOMER_CUSTOM_FIELDS = (
    {"fieldname": "av_planning_notes", "fieldtype": "Small Text", "label": "Rental Planning Notes",
     "insert_after": "customer_group", "description": "Internal instructions copied to new rental projects."},
    {"fieldname": "av_endpoint_scheme", "fieldtype": "Data", "label": "E-Invoice Endpoint Scheme",
     "insert_after": "av_planning_notes"},
    {"fieldname": "av_endpoint_id", "fieldtype": "Data", "label": "E-Invoice Endpoint ID",
     "insert_after": "av_endpoint_scheme"},
    {"fieldname": "av_trading_name", "fieldtype": "Data", "label": "Trading Name",
     "insert_after": "customer_name"},
    {"fieldname": "av_cro_number", "fieldtype": "Data", "label": "CRO Company Number",
     "insert_after": "tax_id", "in_standard_filter": 1},
    {"fieldname": "av_po_required", "fieldtype": "Check", "label": "Purchase Order Required",
     "insert_after": "av_cro_number"},
    {"fieldname": "av_payment_terms_requested", "fieldtype": "Data", "label": "Payment Terms Requested",
     "insert_after": "av_po_required"},
    {"fieldname": "av_coi_insurer", "fieldtype": "Data", "label": "COI Insurer",
     "insert_after": "av_payment_terms_requested"},
    {"fieldname": "av_coi_policy_number", "fieldtype": "Data", "label": "COI Policy Number",
     "insert_after": "av_coi_insurer"},
    {"fieldname": "av_coi_coverage_limit", "fieldtype": "Currency", "label": "COI Cover Amount",
     "insert_after": "av_coi_policy_number"},
    {"fieldname": "av_coi_expiry_date", "fieldtype": "Date", "label": "COI Expiry Date",
     "insert_after": "av_coi_coverage_limit"},
    {"fieldname": "av_coi_document", "fieldtype": "Attach", "label": "COI Certificate File",
     "insert_after": "av_coi_expiry_date"},
    {"fieldname": "av_credit_account", "fieldtype": "Check", "label": "Credit Account Approved",
     "insert_after": "av_coi_document"},
    {"fieldname": "av_credit_limit", "fieldtype": "Currency", "label": "Approved Credit Limit",
     "insert_after": "av_credit_account"},
    {"fieldname": "av_customer_intake", "fieldtype": "Link", "label": "Customer Intake",
     "options": "Customer Intake", "insert_after": "av_credit_limit", "read_only": 1},
    {
        "fieldname": "av_discount_group",
        "fieldtype": "Link",
        "label": "AV Rental Discount Group",
        "options": "Rental Discount Group",
        "insert_after": "customer_group",
    },
)

CUSTOM_ROLES = (
    "Rental Manager",
    "Warehouse Technician",
    "Service Technician",
    "Availability Viewer",
)

# Never grant write or delete on Rental Event to any role (append-only trail).
ROLE_MATRIX = {
    "Availability Viewer": {"Gear Item Type": ("read", "report")},
    "Rental Manager": {
        "Rental Project": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Hold": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear List": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Line": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "write", "create", "delete", "report", "export", "print"),
        "Sub Hire RFQ": ("read", "write", "create", "report"),
        "Sub Hire Order": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Maintenance Ticket": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Item Type": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Brand Template": ("read", "write", "create", "delete", "report", "export", "print"),
        "Gear Product Reference": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Unit": ("read", "write", "create", "delete", "report", "export", "print"),
        "AV Rental Settings": ("read", "write", "print"),
        "Partner Rental House": ("read", "write", "create", "delete", "report", "export", "print"),
        "Supplier Lease Agreement": ("read", "write", "create", "delete", "report", "export", "print"),
        "Studio Venue": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Insurance Submission": ("read", "write", "report"),
        "Rental Pickup Pass": ("read", "write", "create", "delete", "report", "export", "print"),
        "Vehicle Class": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Dropoff Receipt": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Shipment": ("read", "write", "create", "delete", "report", "export", "print"),
        "Bench QC Template": ("read", "write", "create", "delete", "report", "export", "print"),
        "Bench QC Record": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Crew Assignment": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Call Sheet": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Deposit Hold": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Factor Group": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Discount Group": ("read", "write", "create", "delete", "report", "export", "print"),
        "Rental Invoice Moment Template": ("read", "write", "create", "delete", "report", "export", "print"),
        "Customer Intake": ("read", "write", "create", "report", "export", "print"),
        "Job Enquiry": ("read", "write", "create", "report", "export", "print"),
        "Customer Intake Settings": ("read", "print"),
        "AI Intake Log": ("read", "report", "print"),
    },
    "Warehouse Technician": {
        "Rental Project": ("read", "report", "print"),
        "Rental Hold": ("read", "report", "print"),
        "Gear List": ("read", "write", "report", "export", "print"),
        "Rental Line": ("read", "report", "export", "print"),
        "Rental Event": ("read", "create", "report", "export", "print"),
        "Gear Kit": ("read", "report", "print"),
        "Sub Hire Order": ("read", "write", "report"),
        "Supplier Lease Agreement": ("read", "write", "report"),
        "Studio Venue": ("read", "report", "print"),
        "Gear Maintenance Ticket": ("read", "create", "report"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "write", "report", "export", "print"),
        "Vehicle Class": ("read", "report"),
        "Rental Factor Group": ("read",),
        "Rental Discount Group": ("read",),
        "Rental Invoice Moment Template": ("read",),
    },
    "Service Technician": {
        "Rental Project": ("read",),
        "Rental Hold": ("read",),
        "Gear List": ("read",),
        "Rental Line": ("read",),
        "Rental Event": ("read", "report"),
        "Gear Kit": ("read",),
        "Sub Hire Order": ("read",),
        "Supplier Lease Agreement": ("read",),
        "Studio Venue": ("read",),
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
        "Sub Hire RFQ": ("read", "write", "create", "report"),
        "Sub Hire Order": ("read", "write", "create", "report", "export", "print"),
        "Supplier Lease Agreement": ("read", "write", "create", "report", "export", "print"),
        "Studio Venue": ("read", "report", "print"),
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
        "Supplier Lease Agreement": ("read", "create", "report"),
        "Studio Venue": ("read", "report", "print"),
        "Gear Maintenance Ticket": ("read", "report"),
        "Gear Item Type": ("read", "report"),
        "Gear Brand Template": ("read", "report"),
        "Gear Product Reference": ("read", "report"),
        "Rental Unit": ("read", "report"),
        "Vehicle Class": ("read", "report"),
        "Rental Factor Group": ("read", "report"),
        "Rental Discount Group": ("read", "report"),
        "Rental Invoice Moment Template": ("read", "report"),
        "Partner Rental House": ("read", "report", "print"),
        "Customer Intake": ("read", "write", "create", "report", "print"),
        "Job Enquiry": ("read", "write", "create", "report", "print"),
    },
    "Accounts User": {
        "Customer Intake": ("read", "report", "print"),
    },
}


def after_install():
    ensure_roles()
    ensure_item_custom_fields()
    ensure_serial_custom_fields()
    ensure_warehouse_custom_fields()
    ensure_supplier_custom_fields()
    ensure_customer_custom_fields()
    ensure_invoice_link()
    ensure_client_scripts()
    ensure_permissions()
    seed_defaults()
    seed_intake_settings()


def after_migrate():
    ensure_roles()
    ensure_item_custom_fields()
    ensure_serial_custom_fields()
    ensure_warehouse_custom_fields()
    ensure_supplier_custom_fields()
    ensure_customer_custom_fields()
    ensure_invoice_link()
    ensure_client_scripts()
    ensure_permissions()
    seed_defaults()
    seed_intake_settings()


def seed_intake_settings():
    if not frappe.db.exists("DocType", "Customer Intake Settings"):
        return
    from av_rental.customer_intake import DEFAULT_GDPR, DEFAULT_RETENTION
    doc = frappe.get_single("Customer Intake Settings")
    changed = False
    if doc.public_intake_enabled is None:
        doc.public_intake_enabled = 0
        changed = True
    if not doc.retention_days:
        doc.retention_days = 730
        changed = True
    if not doc.rate_limit_per_hour:
        doc.rate_limit_per_hour = 8
        changed = True
    if not doc.gdpr_consent_text:
        doc.gdpr_consent_text = DEFAULT_GDPR
        changed = True
    if not doc.retention_note:
        doc.retention_note = DEFAULT_RETENTION
        changed = True
    if changed:
        doc.save(ignore_permissions=True)


def ensure_invoice_link():
    for fieldname, label, kind, options in (
        ("av_supplier_lease", "Supplier Lease Agreement", "Link", "Supplier Lease Agreement"),
        ("av_lease_period_start", "Lease Period Start", "Date", None),
    ):
        if not frappe.db.exists("Custom Field", f"Purchase Order-{fieldname}"):
            frappe.get_doc({
                "doctype": "Custom Field", "dt": "Purchase Order", "fieldname": fieldname,
                "fieldtype": kind, "options": options, "label": label, "insert_after": "supplier",
                "read_only": 1, "no_copy": 1, "search_index": 1,
            }).insert(ignore_permissions=True)

    if not frappe.db.exists("Custom Field", "Sales Invoice-av_exclude_accounting_export"):
        frappe.get_doc({
            "doctype": "Custom Field", "dt": "Sales Invoice", "fieldname": "av_exclude_accounting_export",
            "fieldtype": "Check", "label": "Exclude from Accounting Export",
            "insert_after": "customer", "allow_on_submit": 1, "no_copy": 1, "in_standard_filter": 1,
        }).insert(ignore_permissions=True)

    if not frappe.db.exists("Custom Field", "Sales Invoice Item-av_loss_event"):
        frappe.get_doc({
            "doctype": "Custom Field", "dt": "Sales Invoice Item", "fieldname": "av_loss_event",
            "fieldtype": "Link", "options": "Rental Event", "label": "Rental Loss Event",
            "insert_after": "description", "read_only": 1, "no_copy": 1, "search_index": 1,
        }).insert(ignore_permissions=True)

    if not frappe.db.exists("Custom Field", "Sales Invoice-av_rental_project"):
        frappe.get_doc({
            "doctype": "Custom Field", "dt": "Sales Invoice", "fieldname": "av_rental_project",
            "fieldtype": "Link", "options": "Rental Project", "label": "Rental Project",
            "insert_after": "customer", "read_only": 1, "no_copy": 1, "search_index": 1,
        }).insert(ignore_permissions=True)


def ensure_customer_custom_fields():
    """Add Rental Discount Group link to ERPNext Customer without forking ERPNext."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Customer"):
        return
    if not frappe.db.exists("Custom Field", "Contact-av_travel_notes"):
        frappe.get_doc({
            "doctype": "Custom Field", "dt": "Contact", "fieldname": "av_travel_notes",
            "label": "Travel and Access Notes", "fieldtype": "Small Text", "insert_after": "designation",
            "description": "Use for travel logistics only. Do not store access codes or credentials.",
        }).insert(ignore_permissions=True)
    for spec in CUSTOMER_CUSTOM_FIELDS:
        name = f"Customer-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            continue
        frappe.get_doc({"doctype": "Custom Field", "dt": "Customer", **spec}).insert(ignore_permissions=True)


def ensure_supplier_custom_fields():
    """Add directory fields to ERPNext Supplier without forking ERPNext."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Supplier"):
        return
    for spec in SUPPLIER_CUSTOM_FIELDS:
        name = f"Supplier-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            continue
        frappe.get_doc({"doctype": "Custom Field", "dt": "Supplier", **spec}).insert(ignore_permissions=True)


def ensure_warehouse_custom_fields():
    """Add geolocation fields to ERPNext Warehouse for Google Maps & sub-rental routing."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Warehouse"):
        return
    for spec in WAREHOUSE_CUSTOM_FIELDS:
        name = f"Warehouse-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            continue
        frappe.get_doc({"doctype": "Custom Field", "dt": "Warehouse", **spec}).insert(ignore_permissions=True)


def seed_defaults():
    """Idempotently seed AV Rental Settings defaults, partner houses, and Bench QC templates."""
    if frappe.db.exists("DocType", "AV Rental Settings"):
        s = frappe.get_single("AV Rental Settings")
        if not s.default_turnaround_hours:
            s.default_turnaround_hours = 24
            s.append("turnaround_rules", {"scope_type": "Category", "category": "Power & Distribution", "turnaround_hours": 48})
            s.append("turnaround_rules", {"scope_type": "Category", "category": "Lighting", "turnaround_hours": 24})
            s.append("turnaround_rules", {"scope_type": "Category", "category": "Grip & Support", "turnaround_hours": 24})
            s.save(ignore_permissions=True)
        if not s.get("power_profile"):
            from av_rental.catalog_power_profiles import DEFAULT_BANDS, DEFAULT_PROFILE

            s.power_profile = DEFAULT_PROFILE
            s.long_run_standard = "P17"
            s.domestic_connector = "Schuko CEE 7/4"
            s.domestic_max_watts = DEFAULT_BANDS["domestic_max_watts"]
            s.band_16_max_watts = DEFAULT_BANDS["band_16_max_watts"]
            s.band_32_max_watts = DEFAULT_BANDS["band_32_max_watts"]
            s.save(ignore_permissions=True)
        if s.get("load_floor_margin_pct") in (None, "", 0):
            s.load_floor_margin_pct = 25
            s.load_metre_margin_pct = 25
            s.load_weight_margin_pct = 20
            s.load_usable_payload_pct = 80
            s.load_height_clearance_cm = 10
            s.load_near_limit_pct = 15
            s.save(ignore_permissions=True)
        if s.get("sandbags_per_stand") in (None, "", 0):
            s.auto_add_stand_sandbags = 1
            s.sandbags_per_stand = 2
            s.default_sandbag_product = "GR-KPO-SW10B"
            s.save(ignore_permissions=True)
        if frappe.db.exists("DocType", "Vehicle Class"):
            from av_rental.catalog_packing import VEHICLE_CLASSES

            for row in VEHICLE_CLASSES:
                if frappe.db.exists("Vehicle Class", row["class_code"]):
                    continue
                frappe.get_doc({"doctype": "Vehicle Class", **row}).insert(ignore_permissions=True)
        if not s.get("warehouse_statuses"):
            from av_rental import warehouse

            for st in warehouse.default_warehouse_statuses():
                s.append("warehouse_statuses", st)
            s.save(ignore_permissions=True)
    if frappe.db.exists("DocType", "Rental Factor Group"):
        from av_rental import pricing

        for fg_name, fg_spec in pricing.DEFAULT_FACTOR_CURVES.items():
            if frappe.db.exists("Rental Factor Group", fg_name):
                continue
            doc = frappe.get_doc(
                {
                    "doctype": "Rental Factor Group",
                    "factor_group_name": fg_name,
                    "is_default": 1 if fg_name == pricing.PROFILE_3_DAY_WEEK else 0,
                    "extra_day_increment": fg_spec["extra_day_increment"],
                    "day_factors": [
                        {"day_number": d, "multiplier": m}
                        for d, m in sorted(fg_spec["curve"].items())
                    ],
                }
            )
            doc.insert(ignore_permissions=True)
    if frappe.db.exists("DocType", "Rental Invoice Moment Template"):
        for tpl in (
            {
                "template_name": "50% Booking / 50% Return",
                "description": "Standard 50% deposit on confirmation and 50% balance on return.",
                "steps": [
                    {"milestone_label": "Booking Deposit", "trigger_stage": "On Confirmation", "percentage": 50},
                    {"milestone_label": "Final Balance", "trigger_stage": "On Return", "percentage": 50},
                ],
            },
            {
                "template_name": "30% Deposit / 40% Load-In / 30% Final",
                "description": "Multi-stage production milestone billing preset.",
                "steps": [
                    {"milestone_label": "Booking Deposit", "trigger_stage": "On Confirmation", "percentage": 30},
                    {"milestone_label": "Pre-Load Out", "trigger_stage": "Pre-Load Out", "percentage": 40},
                    {"milestone_label": "Final Settlement", "trigger_stage": "On Return", "percentage": 30},
                ],
            },
        ):
            if not frappe.db.exists("Rental Invoice Moment Template", tpl["template_name"]):
                frappe.get_doc({"doctype": "Rental Invoice Moment Template", **tpl}).insert(ignore_permissions=True)
    if frappe.db.exists("DocType", "Partner Rental House"):
        for ph in (
            {"partner_name": "Nord Cine Lighting (Saint-Denis)", "city": "Saint-Denis, FR", "address": "48 Avenue du Président Wilson, 93210 Saint-Denis, France", "latitude": 48.9098, "longitude": 2.3522, "dock_load_minutes": 20, "courier_transit_hours": 14, "courier_cutoff_hour": 16, "specialties": "ARRI LED, HMI, Lamps, Grip"},
            {"partner_name": "Lumière Est Rental (Pantin)", "city": "Pantin, FR", "address": "90 Avenue Jean Lolive, 93500 Pantin, France", "latitude": 48.8942, "longitude": 2.4090, "dock_load_minutes": 25, "courier_transit_hours": 18, "courier_cutoff_hour": 15, "specialties": "Moving Lights, Consoles, Socapex"},
            {"partner_name": "Atelier Optique (Bagnolet)", "city": "Bagnolet, FR", "address": "14 Rue Sadi Carnot, 93170 Bagnolet, France", "latitude": 48.8692, "longitude": 2.4184, "dock_load_minutes": 15, "courier_transit_hours": 12, "courier_cutoff_hour": 16, "specialties": "Cinema Lenses, ALEXA/VENICE Bodies, FIZ"},
            {"partner_name": "Son Pro Hub (Gennevilliers)", "city": "Gennevilliers, FR", "address": "6 Avenue Louis Roche, 92230 Gennevilliers, France", "latitude": 48.9324, "longitude": 2.2995, "dock_load_minutes": 20, "courier_transit_hours": 20, "courier_cutoff_hour": 14, "specialties": "Wireless RF, Mixers, PA, Intercom"},
        ):
            if not frappe.db.exists("Partner Rental House", ph["partner_name"]):
                frappe.get_doc({"doctype": "Partner Rental House", "directory_status": "Demo", **ph}).insert(ignore_permissions=True)


def ensure_item_custom_fields():
    """Add AV rental classification fields to ERPNext Item without forking ERPNext."""
    if not frappe.db.exists("DocType", "Custom Field") or not frappe.db.exists("DocType", "Item"):
        return
    for spec in ITEM_CUSTOM_FIELDS:
        name = f"Item-{spec['fieldname']}"
        if frappe.db.exists("Custom Field", name):
            if spec.get("length"):
                # Save through Frappe to widen the SQL column on existing sites.
                field = frappe.get_doc("Custom Field", name)
                if field.fieldtype == "Data" and int(field.length or 0) < spec["length"]:
                    field.length = spec["length"]
                    field.save(ignore_permissions=True)
            frappe.db.set_value(
                "Custom Field",
                name,
                {"label": spec.get("label"), "insert_after": spec.get("insert_after")},
                update_modified=False,
            )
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
    from frappe.model.utils import render_include

    base = os.path.join(os.path.dirname(__file__), "public", "js")
    for dt, filename, name in SCRIPTS:
        with open(os.path.join(base, filename), encoding="utf-8") as handle:
            script = render_include(handle.read())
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
