import frappe

from av_rental.api import equipment_availability


def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    if not from_date or not to_date:
        frappe.msgprint("Choose both From and To datetimes")
        return [], []
    payload = equipment_availability(
        from_date,
        to_date,
        item_code=filters.get("item_code") or None,
        warehouse=filters.get("warehouse") or None,
        include_drafts=int(bool(filters.get("include_drafts"))),
        shortages_only=int(bool(filters.get("shortages_only"))),
    )
    return payload["columns"], payload["rows"]
