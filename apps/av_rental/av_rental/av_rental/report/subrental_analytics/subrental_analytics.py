from frappe import _

from av_rental import analytics, reporting


def execute(filters=None):
    filters = filters or {}
    company, currency, window = reporting.context(filters)
    rows = analytics.supplier_rows(reporting.orders(company, window, filters), window)
    for row in rows:
        row["currency"] = currency
    columns = [
        dict(fieldname="supplier", label=_("Supplier"), fieldtype="Link", options="Supplier", width=220),
        dict(fieldname="orders", label=_("Orders"), fieldtype="Int", width=90),
        dict(fieldname="sub_cost", label=_("Sub-Hire Cost"), fieldtype="Currency", options="currency", width=150),
        dict(fieldname="sub_days", label=_("Sub-Hire Unit-Days"), fieldtype="Float", width=155),
        dict(fieldname="blocked", label=_("Blocked"), fieldtype="Int", width=105),
        dict(fieldname="received", label=_("Recorded Receipts"), fieldtype="Int", width=150),
        dict(fieldname="on_time", label=_("On Time"), fieldtype="Int", width=95),
        dict(fieldname="reliability", label=_("On-Time Receipts %"), fieldtype="Percent", width=165),
    ]
    chart = {"type": "bar", "data": {"labels": [r["supplier"] for r in rows[:15]],
             "datasets": [{"name": _("Sub-Hire Cost"), "values": [r["sub_cost"] for r in rows[:15]]}]}}
    return columns, rows, None, chart
