"""Transactional Desk actions, including safe retries after a lost response."""
import frappe

from av_rental import api, domain, subhire
from av_rental.guards import VALIDATED_INSERT


def validate_rfq(doc, *, convert=False):
    api._require_perm("Rental Project", "read", doc.rental_project)
    api._require_perm("Gear List", "read", doc.gear_list)
    project = frappe.get_doc("Rental Project", doc.rental_project)
    if project.project_status in ("Closed", "Cancelled"):
        frappe.throw("Choose an open project")
    if frappe.db.get_value("Gear List", doc.gear_list, "rental_project") != project.name:
        frappe.throw("Gear List must belong to the selected Rental Project")
    if not frappe.db.exists("Item", {"name": doc.item_code, "disabled": 0, "is_stock_item": 1}):
        frappe.throw("Choose an active stock item")
    currency = frappe.db.get_value("Company", project.company, "default_currency")
    if convert and (doc.company != project.company or doc.currency != currency):
        frappe.throw("Check the company and currency before creating orders")
    doc.company = project.company
    doc.currency = currency
    try:
        plan = subhire.compare_offers(doc.qty, doc.needed_from, doc.needed_until, doc.offers, convert=convert)
    except domain.DomainError as exc:
        frappe.throw(frappe._(str(exc)))
    for row, cost in zip(doc.offers, plan["rows"]):
        if row.allocated_qty and not frappe.db.exists("Supplier", {"name": row.supplier, "disabled": 0}):
            frappe.throw("Choose an active supplier")
        row.quoted_cost = cost["quoted_cost"]
        row.allocated_cost = cost["allocated_cost"]
    doc.remaining_qty = plan["remaining"]
    doc.estimated_cost = plan["total"]


@frappe.whitelist(methods=["POST"])
def create_orders(rfq: str, modified: str):
    api._require_perm("Sub Hire RFQ", "write", rfq)
    api._require_perm("Sub Hire Order", "create")
    doc = frappe.get_doc("Sub Hire RFQ", rfq, for_update=True)
    api._require_perm("Rental Project", "read", doc.rental_project)
    if doc.status == "Converted":
        orders = [r.sub_hire_order for r in doc.offers if r.sub_hire_order]
        for order in orders:
            api._require_perm("Sub Hire Order", "read", order)
        return orders
    if doc.status != "Open" or str(doc.modified) != modified:
        frappe.throw("Reload the supplier offers before creating orders")
    validate_rfq(doc, convert=True)
    orders = []
    for row in doc.offers:
        if not row.allocated_qty:
            continue
        order = frappe.get_doc(dict(
            doctype="Sub Hire Order", supplier=row.supplier, company=doc.company, rental_project=doc.rental_project,
            gear_list=doc.gear_list, item_code=doc.item_code, qty=row.allocated_qty, supplier_rate=row.supplier_rate,
            needed_from=doc.needed_from, needed_until=doc.needed_until, status="Requested",
            notes=f"{doc.name} · {row.quote_reference or ''}".strip(" ·"),
        )).insert()
        row.sub_hire_order = order.name
        orders.append(order.name)
    doc.status = "Converted"
    doc.flags.rental_validation = VALIDATED_INSERT
    doc.save()
    return orders


@frappe.whitelist(methods=["POST"])
def receive_order(order: str, modified: str):
    api._require_perm("Sub Hire Order", "write", order)
    doc = frappe.get_doc("Sub Hire Order", order, for_update=True)
    if not doc.rental_project:
        frappe.throw("Choose a project order")
    api._require_perm("Rental Project", "read", doc.rental_project)
    if doc.gear_list:
        api._require_perm("Gear List", "read", doc.gear_list)
    if doc.status == "Received" and doc.received_at:
        return str(doc.received_at)
    if doc.status != "Confirmed" or str(doc.modified) != modified or doc.received_at:
        frappe.throw("Refresh the board and check the confirmed order")
    doc.status = "Received"
    doc.save()
    return str(doc.received_at)
