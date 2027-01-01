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
    load = payload.get("pickup_load") or {}
    rec = load.get("recommendation") or {}
    fleet = load.get("fleet_suggestion") or {}
    frappe.msgprint(
        frappe._("Load rating")
        + f": {load.get('total_packed_volume_m3')} m³ raw, {load.get('adjusted_volume_m3')} m³ margin-adjusted, "
        + f"{load.get('total_weight_kg')} kg, {load.get('floor_m2')} m², {load.get('load_metres')} load-metres. "
        + (rec.get("class_rating") or rec.get("bring_at_least") or "")
        + " "
        + (fleet.get("summary") or "")
    )
    return payload["columns"], payload["rows"]
