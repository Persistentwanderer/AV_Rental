from frappe import _

from av_rental import reporting


def execute(filters=None):
    f = filters or {}
    data, summary, currency = reporting.equipment(f)
    detail = f.get("view") == "Data"
    columns = [
        dict(fieldname="item_group", label=_("Item Group"), fieldtype="Data", width=155),
        dict(fieldname="item_code", label=_("Equipment"), fieldtype="Link", options="Item", width=165),
        dict(fieldname="total", label=_("Summary"), fieldtype="Data", width=110),
    ]
    if detail:
        columns[2:] = [dict(fieldname="source", label=_("Source"), fieldtype="Data", width=160),
                       dict(fieldname="reference", label=_("Reference"), fieldtype="Dynamic Link", options="source", width=165)]
    metrics = [
        ("revenue", _("Revenue"), "Currency"), ("repair_cost", _("Repair Cost"), "Currency"),
        ("sub_cost", _("Sub-Hire Cost"), "Currency"), ("daily_rate", _("Average Daily Rate"), "Currency"),
        ("discount", _("Average Discount"), "Percent"), ("planned_days", _("Planned Unit-Days"), "Float"),
        ("sub_days", _("Sub-Hire Unit-Days"), "Float"), ("repair_days", _("Repair Unit-Days"), "Float"),
    ]
    if not detail:
        metrics.extend([("usage", _("Usage %"), "Percent"), ("unusable", _("Unusable %"), "Percent")])
    for key, label, kind in metrics:
        columns.append(dict(fieldname=key, label=label, fieldtype=kind, width=155,
                            options="currency" if kind == "Currency" else None))
    for row in data + summary:
        row["currency"] = currency
        if row.get("total"):
            row["total"] = _(row["total"])
    labels = {key: label for key, label, kind in metrics}
    keys = [f.get("series_one") or "revenue", f.get("series_two") or "sub_cost"]
    top = sorted((r for r in summary if r.get("item_code")), key=lambda r: -r["revenue"])[:15]
    chart = {
        "type": "line" if f.get("chart_type") == "Line" else "bar", "height": 260,
        "data": {"labels": [r["item_code"] for r in top],
                 "datasets": [{"name": labels[k], "values": [r.get(k) or 0 for r in top]}
                              for k in dict.fromkeys(keys) if k in labels]},
    }
    return columns, data if detail else summary, None, chart
