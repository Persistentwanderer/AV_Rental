"""Desk actions for warehouse coordination and recording platform receipts."""
from time import time

import frappe

from av_rental import api, barcodes
from av_rental.guards import VALIDATED_INSERT


@frappe.whitelist()
def zebra_labels(doctype: str, name: str):
    try:
        labels = api.get_barcode_labels(doctype, name)["labels"]
        return barcodes.zpl_labels(labels)
    except ValueError as exc:
        frappe.throw(str(exc))


@frappe.whitelist(methods=["POST"])
def scan_presence(gear_list: str, mode: str, staged: int = 0):
    """Advisory only. Never reserve or issue items on a heartbeat."""
    api._require_event_create()
    api._require_perm("Gear List", "read", gear_list)
    api._require_perm("Rental Project", "read", api._project_of_list(gear_list))
    if mode not in {"issue", "return", "found", "missing", "leave"} or staged < 0:
        frappe.throw("Invalid scan session")
    key = "av-scan:" + gear_list
    user = frappe.session.user
    if mode == "leave":
        frappe.cache.hdel(key, user)
        return []
    now = time()
    frappe.cache.hset(key, user, dict(operator=user, mode=mode, staged=staged, seen=now))
    frappe.cache.expire_key(key, 60)
    return [entry for entry in frappe.cache.hgetall(key).values() if now - entry["seen"] < 20]


def _invoice(name, lock=False, *, preview=False):
    api._require_roles({"Accounts Manager", "Accounts User", "System Manager"}, "Accounts access required")
    api._require_perm("Sales Invoice", "read", name)
    doc = frappe.get_doc("Sales Invoice", name, for_update=lock)
    if doc.docstatus != 1 and not (preview and doc.docstatus == 0):
        frappe.throw("Select a submitted invoice")
    if doc.av_rental_project:
        api._require_perm("Rental Project", "read", doc.av_rental_project)
    return doc


@frappe.whitelist()
def delivery_history(invoice: str):
    _invoice(invoice)
    return frappe.get_all("Invoice Delivery Update", filters={"sales_invoice": invoice},
                          fields=["platform", "reference", "status", "evidence", "owner", "creation"],
                          order_by="creation desc")


@frappe.whitelist(methods=["POST"])
def record_delivery(invoice: str, platform: str, reference: str, status: str, evidence: str):
    """Record an observed platform status. This does not transmit the invoice."""
    _invoice(invoice, lock=True)
    platform, reference, evidence = platform.strip(), reference.strip(), evidence.strip()
    if not platform or not reference or not evidence:
        frappe.throw("Provide the platform, external reference and evidence")
    states = {"Queued": 0, "Sent": 1, "Delivered": 2, "Accepted": 3, "Rejected": 3, "Failed": 3}
    if status not in states:
        frappe.throw("Unknown delivery status")
    identity = dict(sales_invoice=invoice, platform=platform, reference=reference)
    prior = frappe.db.get_value("Invoice Delivery Update", identity, ["name", "status", "evidence"],
                                as_dict=True, order_by="creation desc", for_update=True)
    if prior and prior.status == status and prior.evidence == evidence:
        return prior.name
    if prior and states[status] <= states[prior.status]:
        frappe.throw("Use a new delivery reference for a retry")
    doc = frappe.get_doc(dict(doctype="Invoice Delivery Update", **identity, status=status, evidence=evidence))
    doc.flags.rental_validation = VALIDATED_INSERT
    # Accounts staff see only the history of the authorised invoice, never a global log.
    return doc.insert(ignore_permissions=True).name


def _country_code(country):
    return (frappe.db.get_value("Country", country, "code") or "").upper() if country else ""


def _invoice_buyer(doc, reference):
    if not doc.customer_address:
        return None
    address = frappe.get_doc("Address", doc.customer_address)
    if not any(row.link_doctype == "Customer" and row.link_name == doc.customer for row in address.links):
        return None
    endpoint = frappe.db.get_value("Customer", doc.customer, ["av_endpoint_id", "av_endpoint_scheme"], as_dict=True)
    return dict(name=doc.customer_name, street=address.address_line1, city=address.city, postcode=address.pincode,
                country=_country_code(address.country), endpoint=endpoint.av_endpoint_id,
                scheme=endpoint.av_endpoint_scheme, buyer_reference=reference.strip())


@frappe.whitelist(methods=["POST"])
def validate_invoice(invoice: str, buyer_reference: str = "", service_date: str = "", modified: str = ""):
    """Preview saved data only. Return rule findings, never XML, account details or a delivery receipt."""
    from av_rental import invoice_preview

    doc = _invoice(invoice, preview=True)
    api._require_perm("Sales Invoice", "print", doc.name)
    if doc.av_exclude_accounting_export:
        frappe.throw("This invoice is excluded from accounting export")
    if modified and str(doc.modified) != modified:
        frappe.throw("Reload the updated invoice before checking it")
    if len(buyer_reference) > 140 or len(service_date) > 10:
        frappe.throw("Check the buyer reference and service date")
    mappings = (frappe.conf.get("av_invoice_exports") or {}).get(doc.company, {})
    seller = mappings.get("einvoice") or mappings.get("xrechnung")
    if seller and _country_code(frappe.db.get_value("Company", doc.company, "country")) != seller.get("country"):
        return {key: invoice_preview.blocked("Check the configured seller country against Company.")
                for key in invoice_preview.PROFILES}
    payload = doc.as_dict()
    payload["service_date"] = service_date
    return invoice_preview.preview(payload, seller, _invoice_buyer(doc, buyer_reference))


@frappe.whitelist(methods=["POST"])
def invoice_export(invoice: str, target: str, buyer_reference: str = "", service_date: str = ""):
    from decimal import InvalidOperation
    from av_rental import invoice_exchange

    doc = _invoice(invoice)
    api._require_perm("Sales Invoice", "export", doc.name)
    if doc.av_exclude_accounting_export:
        frappe.throw("This invoice is excluded from accounting export")
    mappings = (frappe.conf.get("av_invoice_exports") or {}).get(doc.company, {})
    if target not in ("quickbooks", "xero", "sage", "accountsiq", "exact", "xrechnung") or not mappings.get(target):
        frappe.throw("Configure this company's accounting target before exporting")
    settings = mappings[target]
    if target in ("sage", "accountsiq") and doc.currency != frappe.db.get_value("Company", doc.company, "default_currency"):
        frappe.throw("Ledger review requires a base currency invoice")
    try:
        if target != "xrechnung":
            return invoice_exchange.accounting_file(doc.as_dict(), target, settings)
        if frappe.db.get_value("Company", doc.company, "country") != "Germany":
            frappe.throw("The XRechnung profile requires a German company")
        if not doc.customer_address or not buyer_reference.strip() or not service_date:
            frappe.throw("Provide the buyer reference, service date and invoice billing address")
        buyer = _invoice_buyer(doc, buyer_reference)
        if not buyer or buyer["country"] != "DE":
            frappe.throw("Use the invoiced customer's German billing address")
        payload = doc.as_dict()
        from datetime import date
        payload["service_date"] = date.fromisoformat(service_date)
        return invoice_exchange.xrechnung(payload, settings, buyer)
    except (ValueError, KeyError, TypeError, InvalidOperation) as exc:
        frappe.throw(frappe.utils.escape_html(str(exc)))


@frappe.whitelist()
def schedule_week(start: str, view: str):
    """Use the site's wall clock and project permissions, even for personal shifts."""
    from datetime import timedelta
    from frappe.utils import getdate

    first = getdate(start)
    last = first + timedelta(days=7)
    if view == "projects":
        doctype, left, right = "Rental Project", "planned_start", "planned_end"
        fields = ["project_title", "project_status"]
        filters = {}
    elif view == "mine":
        doctype, left, right = "Rental Crew Assignment", "start_at", "end_at"
        fields = ["role", "rental_project", "status"]
        filters = {"staff_user": frappe.session.user, "status": ["!=", "Declined"]}
    else:
        frappe.throw("Unknown calendar")
    filters.update({left: ["<", last], right: [">", first]})
    rows = frappe.get_list(doctype, filters=filters, fields=["name", left, right, *fields],
                           order_by=f"{left} asc, name asc", limit_page_length=0)
    for row in rows:
        # Keep the original timestamps on the label, clipping only the visible bar.
        row["offset"] = (max(first, row[left].date()) - first).days
        end = min(last, (row[right] - timedelta(microseconds=1)).date() + timedelta(days=1))
        row["days"] = (end - first).days - row["offset"]
    return rows


@frappe.whitelist()
def qr_labels(source: str, names):
    """Render the existing scan values locally with Frappe's PyQRCode dependency."""
    from av_rental.operations import selected_equipment
    import pyqrcode

    if source in ("Item", "Gear Product Reference"):
        targets = [("Item", code) for code, _ in selected_equipment(source, names)]
    else:
        entries = api._as_list(names)
        if source not in ("Gear List", "Rental Unit") or len(entries) != 1 or not isinstance(entries[0], str):
            frappe.throw("Choose a gear list or unit")
        targets = [(source, entries[0])]
    labels = []
    for doctype, name in targets:
        for label in api.get_barcode_labels(doctype, name)["labels"]:
            matrix = pyqrcode.create(label["code"], error="M", mode="binary", encoding="utf-8").code
            size = len(matrix) + 8
            path = "".join(f"M{x+4} {y+4}h1v1h-1z" for y, row in enumerate(matrix)
                           for x, bit in enumerate(row) if bit)
            label["svg"] = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
                            'width="38mm" height="38mm" shape-rendering="crispEdges">'
                            f'<rect width="100%" height="100%" fill="white"/><path d="{path}"/></svg>')
            labels.append(label)
    return labels
