import frappe

from av_rental.api import warehouse_pull_sheet


def execute(filters=None):
    filters = filters or {}
    project = filters.get("rental_project")
    if not project:
        frappe.msgprint(frappe._("Choose a Rental Project"))
        return [], []
    payload = warehouse_pull_sheet(
        project,
        gear_list=filters.get("gear_list") or None,
        outstanding_only=int(bool(filters.get("outstanding_only"))),
        source_filter=filters.get("source_filter") or "All",
    )
    return payload["columns"], payload["rows"]
