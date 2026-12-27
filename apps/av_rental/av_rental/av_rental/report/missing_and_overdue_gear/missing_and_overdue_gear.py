from frappe import _

from av_rental.api import missing_and_overdue_rows

COLUMNS = [
    {"label": "Issue", "fieldname": "issue_type", "fieldtype": "Data", "width": 85},
    {"label": "Project", "fieldname": "rental_project", "fieldtype": "Link", "options": "Rental Project", "width": 130},
    {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 140},
    {"label": "Client PO / Ref", "fieldname": "client_po_number", "fieldtype": "Data", "width": 125},
    {"label": "Client Contact", "fieldname": "primary_client_contact", "fieldtype": "Data", "width": 135},
    {"label": "Contact Phone", "fieldname": "primary_client_phone", "fieldtype": "Data", "width": 120},
    {"label": "Salesperson", "fieldname": "account_manager", "fieldtype": "Link", "options": "User", "width": 140},
    {"label": "List Path", "fieldname": "list_path", "fieldtype": "Data", "width": 180},
    {"label": "Line", "fieldname": "rental_line", "fieldtype": "Link", "options": "Rental Line", "width": 120},
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
    {"label": "Department", "fieldname": "category", "fieldtype": "Data", "width": 135},
    {"label": "Missing Qty", "fieldname": "missing_qty", "fieldtype": "Float", "width": 95},
    {"label": "On Hire Qty", "fieldname": "on_hire_qty", "fieldtype": "Float", "width": 95},
    {"label": "Expected Return", "fieldname": "effective_expected_in", "fieldtype": "Datetime", "width": 150},
    {"label": "Days Overdue", "fieldname": "days_overdue", "fieldtype": "Float", "width": 95},
    {"label": "Serial Nos", "fieldname": "serial_no", "fieldtype": "Data", "width": 135},
    {"label": "Replacement at Risk", "fieldname": "replacement_at_risk", "fieldtype": "Currency", "width": 140},
]


def execute(filters=None):
    filters = filters or {}
    rows = missing_and_overdue_rows(
        customer=filters.get("customer") or None,
        rental_project=filters.get("rental_project") or None,
        category=filters.get("category") or None,
        only_missing=int(bool(filters.get("only_missing"))),
        account_manager=filters.get("account_manager") or None,
        warehouse_lead=filters.get("warehouse_lead") or None,
        issue_type=filters.get("issue_type") or None,
        client_po_number=filters.get("client_po_number") or None,
    )
    missing_units = sum(r["missing_qty"] for r in rows)
    overdue_lines = sum(1 for r in rows if r["issue_type"] == "Overdue")
    total_at_risk = sum(r["replacement_at_risk"] for r in rows)

    summary = [
        {
            "label": _("Units Still Missing"),
            "value": missing_units,
            "datatype": "Float",
            "indicator": "Red" if missing_units > 0 else "Green",
        },
        {
            "label": _("Overdue Lines"),
            "value": overdue_lines,
            "datatype": "Int",
            "indicator": "Orange" if overdue_lines > 0 else "Green",
        },
        {
            "label": _("Replacement Value at Risk"),
            "value": total_at_risk,
            "datatype": "Currency",
            "indicator": "Red" if total_at_risk > 0 else "Green",
        },
    ]
    top = rows[:12]
    chart = {
        "data": {
            "labels": [r["item_code"] for r in top],
            "datasets": [
                {"name": _("Replacement at Risk"), "values": [r["replacement_at_risk"] for r in top]},
            ],
        },
        "type": "bar",
        "colors": ["#dc2626"],
    } if top else None
    return [{**c, "label": _(c["label"])} for c in COLUMNS], rows, None, chart, summary
