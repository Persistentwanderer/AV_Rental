from frappe import _

from av_rental.api import _can_read_crew_cost, project_cashflow_rows

COLUMNS = [
    {"label": "Project", "fieldname": "rental_project", "fieldtype": "Link", "options": "Rental Project", "width": 140},
    {"label": "Title", "fieldname": "project_title", "fieldtype": "Data", "width": 190},
    {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 145},
    {"label": "Sales / Account Mgr", "fieldname": "account_manager", "fieldtype": "Link", "options": "User", "width": 145},
    {"label": "Client PO / Ref", "fieldname": "client_po_number", "fieldtype": "Data", "width": 125},
    {"label": "Status", "fieldname": "project_status", "fieldtype": "Data", "width": 95},
    {"label": "Expected Revenue", "fieldname": "expected_revenue", "fieldtype": "Currency", "width": 130},
    {"label": "Invoiced", "fieldname": "invoiced_amount", "fieldtype": "Currency", "width": 120},
    {"label": "Collected Cash", "fieldname": "collected_cash", "fieldtype": "Currency", "width": 125},
    {"label": "Receivables Due", "fieldname": "receivables_outstanding", "fieldtype": "Currency", "width": 125},
    {"label": "Sub-Hire Cost", "fieldname": "subhire_cost", "fieldtype": "Currency", "width": 120},
    {"label": "Crew Cost", "fieldname": "crew_cost", "fieldtype": "Currency", "width": 120},
    {"label": "Services and Additional Costs", "fieldname": "project_cost", "fieldtype": "Currency", "width": 140},
    {"label": "Repair Cost", "fieldname": "repair_cost", "fieldtype": "Currency", "width": 115},
    {"label": "Projected Margin", "fieldname": "projected_margin", "fieldtype": "Currency", "width": 130},
    {"label": "Net Cashflow", "fieldname": "net_cashflow", "fieldtype": "Currency", "width": 125},
]


def execute(filters=None):
    filters = filters or {}
    rows = project_cashflow_rows(
        customer=filters.get("customer") or None,
        project_status=filters.get("project_status") or None,
        from_date=filters.get("from_date") or None,
        to_date=filters.get("to_date") or None,
        account_manager=filters.get("account_manager") or None,
    )
    total_expected = sum(r["expected_revenue"] for r in rows)
    total_collected = sum(r["collected_cash"] for r in rows)
    total_cost = sum(r["total_cost"] for r in rows)
    total_net = sum(r["net_cashflow"] for r in rows)

    summary = [
        {"label": _("Expected Revenue"), "value": total_expected, "datatype": "Currency", "indicator": "Blue"},
        {"label": _("Collected Cash"), "value": total_collected, "datatype": "Currency", "indicator": "Green"},
        {"label": _("Total Cost") if _can_read_crew_cost() else _("Costs excluding crew"), "value": total_cost, "datatype": "Currency", "indicator": "Orange"},
        {
            "label": _("Net Cashflow"),
            "value": total_net,
            "datatype": "Currency",
            "indicator": "Green" if total_net >= 0 else "Red",
        },
    ]
    top = rows[:12]
    chart = {
        "data": {
            "labels": [r["project_title"] or r["rental_project"] for r in top],
            "datasets": [
                {"name": _("Expected Revenue"), "values": [r["expected_revenue"] for r in top]},
                {"name": _("Collected Cash"), "values": [r["collected_cash"] for r in top]},
                {"name": _("Costs"), "values": [r["total_cost"] for r in top]},
                {"name": _("Net Cashflow"), "values": [r["net_cashflow"] for r in top]},
            ],
        },
        "type": "bar",
        "colors": ["#2563eb", "#16a34a", "#f97316", "#0ea5e9"],
    } if top else None
    return [{**c, "label": _(c["label"])} for c in COLUMNS
            if c["fieldname"] != "crew_cost" or _can_read_crew_cost()], rows, None, chart, summary
