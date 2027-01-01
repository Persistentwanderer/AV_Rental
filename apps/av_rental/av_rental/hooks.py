from av_rental.permissions import PROJECT_RECORDS as _project_records

app_name = "av_rental"
app_title = "AV Rental"
app_publisher = "Issac"
app_description = (
    "Dry-hire AV and lighting rental: nested gear lists and append-only hire events on ERPNext."
)
app_email = "issac@example.invalid"
app_license = "MIT"

required_apps = ["erpnext"]

# Desk buttons are Client Scripts synced from public/js. That works on the
# production image without a separate `bench build` of this app's assets.
after_install = "av_rental.install.after_install"
after_migrate = "av_rental.install.after_migrate"

scheduler_events = {
    "hourly": [
        "av_rental.api.expire_stale_holds",
    ],
    "daily": [
        "av_rental.api.remind_supplier_leases",
        "av_rental.customer_intake.remind_expiring_coi",
    ],
}

doc_events = {
    "Holiday List": {"on_update": "av_rental.operations.calendar_changed"},
    "Item": {
        "before_save": "av_rental.barcode_hooks.ensure_item_barcode",
    },
    "Serial No": {
        "before_save": "av_rental.barcode_hooks.ensure_serial_barcode",
    },
}

permission_query_conditions = {
    "Rental Hold": "av_rental.permissions.rental_hold_query",
    "Gear Product Reference": "av_rental.permissions.gear_product_reference_query",
    "Rental Project": "av_rental.permissions.rental_project_query",
    **{dt: "av_rental.permissions.project_record_query" for dt in _project_records},
}

has_permission = {
    "Rental Hold": "av_rental.permissions.project_record_permission",
    "Rental Project": "av_rental.permissions.project_record_permission",
    **{dt: "av_rental.permissions.project_record_permission" for dt in _project_records},
}

add_to_apps_screen = [
    {
        "name": "av_rental",
        "logo": "/assets/erpnext/images/erpnext-logo.svg",
        "title": "AV Rental",
        "route": "/app/av-rental",
        "has_permission": "av_rental.api.has_app_permission",
    }
]

doctype_list_js = {
    "Item": "public/js/item_list.js",
    "Rental Project": "public/js/project_list.js",
    "Gear Product Reference": "public/js/product_list.js",
    "Rental Unit": "public/js/inspection_queue.js",
    "Customer Intake": "public/js/customer_intake_list.js",
}

page_js = {"print": "public/js/invoice_preview.js"}
