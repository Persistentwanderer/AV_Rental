from collections import defaultdict

from frappe import _

from av_rental.api import project_workload_rows

COLUMNS = [
    {"label": "Project", "fieldname": "rental_project", "fieldtype": "Link", "options": "Rental Project", "width": 135},
    {"label": "Title", "fieldname": "project_title", "fieldtype": "Data", "width": 185},
    {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 145},
    {"label": "Client PO / Ref", "fieldname": "client_po_number", "fieldtype": "Data", "width": 130},
    {"label": "Client Contact", "fieldname": "primary_client_contact", "fieldtype": "Data", "width": 145},
    {"label": "Contact Phone", "fieldname": "primary_client_phone", "fieldtype": "Data", "width": 125},
    {"label": "Sales / Account Mgr", "fieldname": "account_manager", "fieldtype": "Link", "options": "User", "width": 155},
    {"label": "Warehouse Lead", "fieldname": "warehouse_lead", "fieldtype": "Link", "options": "User", "width": 145},
    {"label": "Workshop Tech", "fieldname": "workshop_technician", "fieldtype": "Link", "options": "User", "width": 145},
    {"label": "Status", "fieldname": "project_status", "fieldtype": "Data", "width": 100},
    {"label": "Planned Start", "fieldname": "planned_start", "fieldtype": "Datetime", "width": 150},
    {"label": "Planned End", "fieldname": "planned_end", "fieldtype": "Datetime", "width": 150},
    {"label": "Open Tickets", "fieldname": "open_tickets", "fieldtype": "Int", "width": 100},
    {"label": "Missing Qty", "fieldname": "missing_qty", "fieldtype": "Float", "width": 95},
    {"label": "Overdue Lines", "fieldname": "overdue_lines", "fieldtype": "Int", "width": 105},
    {"label": "Est. Hire Total", "fieldname": "expected_revenue", "fieldtype": "Currency", "width": 125},
]


def execute(filters=None):
    filters = filters or {}
    rows = project_workload_rows(
        assigned_user=filters.get("assigned_user") or None,
        role_filter=filters.get("role_filter") or "All Roles",
        project_status=filters.get("project_status") or None,
        customer=filters.get("customer") or None,
    )
    active_count = sum(1 for r in rows if r["project_status"] in ("Confirmed", "In Progress"))
    open_tickets = sum(int(r["open_tickets"] or 0) for r in rows)
    at_risk_projects = sum(1 for r in rows if (r["missing_qty"] > 0 or r["overdue_lines"] > 0))

    summary = [
        {"label": _("Assigned Projects"), "value": len(rows), "datatype": "Int", "indicator": "Blue"},
        {"label": _("Active (Confirmed / In Progress)"), "value": active_count, "datatype": "Int", "indicator": "Green"},
        {
            "label": _("Open Repair Tickets"),
            "value": open_tickets,
            "datatype": "Int",
            "indicator": "Orange" if open_tickets > 0 else "Green",
        },
        {
            "label": _("Projects w/ Missing or Overdue"),
            "value": at_risk_projects,
            "datatype": "Int",
            "indicator": "Red" if at_risk_projects > 0 else "Green",
        },
    ]

    by_person: dict[str, int] = defaultdict(int)
    tickets_by_person: dict[str, int] = defaultdict(int)
    for r in rows:
        owner = r.get("account_manager") or r.get("warehouse_lead") or r.get("workshop_technician") or _("Unassigned")
        by_person[owner] += 1
        tickets_by_person[owner] += int(r.get("open_tickets") or 0)
    labels = sorted(by_person.keys())
    chart = {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": _("Projects"), "values": [by_person[k] for k in labels]},
                {"name": _("Open Tickets"), "values": [tickets_by_person[k] for k in labels]},
            ],
        },
        "type": "bar",
        "colors": ["#2563eb", "#f97316"],
    } if labels else None
    return [{**c, "label": _(c["label"])} for c in COLUMNS], rows, None, chart, summary
