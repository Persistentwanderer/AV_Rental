from frappe import _
from frappe.utils import add_days, nowdate

from av_rental.api import fleet_utilization_rows

COLUMNS = [
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 135},
    {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 195},
    {"label": "Department", "fieldname": "category", "fieldtype": "Data", "width": 150},
    {"label": "Brand", "fieldname": "brand", "fieldtype": "Data", "width": 110},
    {"label": "Owned Qty", "fieldname": "owned_qty", "fieldtype": "Float", "width": 90},
    {"label": "Hired Unit-Days", "fieldname": "hired_unit_days", "fieldtype": "Float", "width": 120},
    {"label": "Utilization %", "fieldname": "utilization_pct", "fieldtype": "Percent", "width": 110},
    {"label": "Hire Revenue", "fieldname": "hire_revenue", "fieldtype": "Currency", "width": 120},
    {"label": "Sub-Hires", "fieldname": "subhire_count", "fieldtype": "Int", "width": 85},
    {"label": "Sub-Hire Cost", "fieldname": "subhire_cost", "fieldtype": "Currency", "width": 120},
    {"label": "Fleet Value", "fieldname": "replacement_cost_total", "fieldtype": "Currency", "width": 120},
    {"label": "ROI %", "fieldname": "roi_pct", "fieldtype": "Percent", "width": 85},
    {"label": "Payback (mo)", "fieldname": "payback_months", "fieldtype": "Float", "width": 105},
    {"label": "Recommendation", "fieldname": "recommendation", "fieldtype": "Data", "width": 200},
]


def execute(filters=None):
    filters = filters or {}
    to_date = filters.get("to_date") or nowdate()
    from_date = filters.get("from_date") or add_days(to_date, -90)
    rows = fleet_utilization_rows(
        from_date=from_date,
        to_date=to_date,
        category=filters.get("category") or None,
        brand=filters.get("brand") or None,
        recommendation=filters.get("recommendation") or None,
    )

    stocked = [r for r in rows if r["owned_qty"] > 0]
    avg_util = round(sum(r["utilization_pct"] for r in stocked) / len(stocked), 1) if stocked else 0.0
    total_rev = round(sum(r["hire_revenue"] for r in rows), 2)
    total_subhire = round(sum(r["subhire_cost"] for r in rows), 2)
    buy_more = sum(1 for r in rows if r["recommendation"].startswith("Buy More"))

    summary = [
        {"label": _("Avg Utilization %"), "value": avg_util, "datatype": "Percent", "indicator": "Blue"},
        {"label": _("Total Hire Revenue"), "value": total_rev, "datatype": "Currency", "indicator": "Green"},
        {"label": _("Sub-Hire Spend"), "value": total_subhire, "datatype": "Currency", "indicator": "Orange"},
        {
            "label": _("Buy-More Candidates"),
            "value": buy_more,
            "datatype": "Int",
            "indicator": "Red" if buy_more > 0 else "Green",
        },
    ]

    top = rows[:12]
    chart = (
        {
            "data": {
                "labels": [r["item_code"] for r in top],
                "datasets": [
                    {"name": _("Utilization %"), "values": [r["utilization_pct"] for r in top]},
                    {"name": _("ROI %"), "values": [r["roi_pct"] for r in top]},
                ],
            },
            "type": "bar",
            "colors": ["#2563eb", "#16a34a"],
        }
        if top
        else None
    )
    return [{**c, "label": _(c["label"])} for c in COLUMNS], rows, None, chart, summary
