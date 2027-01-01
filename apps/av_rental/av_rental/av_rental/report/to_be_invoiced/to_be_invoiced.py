import frappe

from av_rental.api import pending_invoice_queue


def execute(filters=None):
    filters = filters or {}
    payload = pending_invoice_queue(
        customer=filters.get("customer") or None,
        account_manager=filters.get("account_manager") or None,
        include_drafts=int(bool(filters.get("include_drafts"))),
    )
    columns = [
        {"label": frappe._("Project"), "fieldname": "rental_project", "fieldtype": "Link", "options": "Rental Project", "width": 130},
        {"label": frappe._("Project Title"), "fieldname": "project_title", "fieldtype": "Data", "width": 190},
        {"label": frappe._("Customer"), "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 160},
        {"label": frappe._("Status"), "fieldname": "project_status", "fieldtype": "Data", "width": 100},
        {"label": frappe._("Planned End"), "fieldname": "planned_end", "fieldtype": "Datetime", "width": 150},
        {"label": frappe._("Estimated Total"), "fieldname": "estimated_total", "fieldtype": "Currency", "width": 120},
        {"label": frappe._("Draft"), "fieldname": "draft_total", "fieldtype": "Currency", "width": 120},
        {"label": frappe._("Invoiced Total"), "fieldname": "invoiced_total", "fieldtype": "Currency", "width": 120},
        {"label": frappe._("Uninvoiced Balance"), "fieldname": "uninvoiced_balance", "fieldtype": "Currency", "width": 130},
        {"label": frappe._("Pending Moments"), "fieldname": "pending_moments", "fieldtype": "Int", "width": 110},
        {"label": frappe._("Next Moment"), "fieldname": "next_moment_label", "fieldtype": "Data", "width": 150},
        {"label": frappe._("Next Amount"), "fieldname": "next_moment_amount", "fieldtype": "Currency", "width": 115},
        {"label": frappe._("Client PO"), "fieldname": "client_po_number", "fieldtype": "Data", "width": 120},
    ]
    return columns, payload.get("rows") or []
