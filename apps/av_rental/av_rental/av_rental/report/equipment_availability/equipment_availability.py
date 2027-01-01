import frappe

from av_rental.api import equipment_availability


def execute(filters=None):
    filters = filters or {}
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    if not from_date or not to_date:
        frappe.msgprint(frappe._("Choose both From and To datetimes"))
        return [], []
    include_holds = 1 if filters.get("include_holds") is None else int(bool(filters.get("include_holds")))
    payload = equipment_availability(
        from_date,
        to_date,
        item_code=filters.get("item_code") or None,
        warehouse=filters.get("warehouse") or None,
        include_drafts=int(bool(filters.get("include_drafts"))),
        shortages_only=int(bool(filters.get("shortages_only"))),
        include_holds=include_holds,
        category=filters.get("category") or None,
        gear_item_type=filters.get("gear_item_type") or None,
        brand=filters.get("brand") or None,
    )
    rows = payload["rows"]
    total_owned = sum(float(r.get("owned_qty") or 0) for r in rows)
    total_committed = sum(float(r.get("committed_qty") or 0) for r in rows)
    total_held = sum(float(r.get("held_qty") or 0) for r in rows)
    shortage_items = sum(1 for r in rows if float(r.get("shortage_incl_holds_qty") or 0) > 0)

    summary = [
        {"label": frappe._("Total Owned Fleet"), "value": total_owned, "datatype": "Float", "indicator": "Blue"},
        {"label": frappe._("Peak Committed"), "value": total_committed, "datatype": "Float", "indicator": "Orange"},
        {"label": frappe._("Held (1st Holds)"), "value": total_held, "datatype": "Float", "indicator": "Yellow"},
        {
            "label": frappe._("Items in Shortage"),
            "value": shortage_items,
            "datatype": "Int",
            "indicator": "Red" if shortage_items else "Green",
        },
    ]
    top = rows[:12]
    chart = {
        "data": {
            "labels": [r["item_code"] for r in top],
            "datasets": [
                {"name": frappe._("Net Fleet"), "values": [r.get("net_fleet_qty", 0) for r in top]},
                {"name": frappe._("Committed"), "values": [r.get("committed_qty", 0) for r in top]},
                {"name": frappe._("1st Held"), "values": [r.get("held_qty", 0) for r in top]},
            ],
        },
        "type": "bar",
        "colors": ["#2563eb", "#f97316", "#eab308"],
    } if top else None
    return payload["columns"], rows, None, chart, summary
