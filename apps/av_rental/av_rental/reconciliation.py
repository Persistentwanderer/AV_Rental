"""Read-only checks for legacy imports. A description is a review hint, never a billing link."""
import re

import frappe

from av_rental import custody


def invoice_candidates(projects):
    """Find older partials marked with the project name and uncoded hire drafts."""
    linked = {p.sales_invoice for p in projects if p.sales_invoice}
    linked.update(frappe.get_all("Rental Project Invoice Moment", filters={"sales_invoice": ["is", "set"]},
                                 pluck="sales_invoice"))
    names = {p.name for p in projects}
    invoices = frappe.get_all(
        "Sales Invoice", filters={"docstatus": ["<", 2], "av_rental_project": ["is", "not set"]},
        fields=["name", "docstatus"],
    )
    candidates = {i.name: i.docstatus for i in invoices if i.name not in linked}
    if not candidates:
        return []
    matches = {}
    for item in frappe.get_all("Sales Invoice Item", filters={"parent": ["in", list(candidates)]},
                               fields=["parent", "description"]):
        description = item.description or ""
        references = names.intersection(re.findall(r"\(([^()]+)\)", description))
        if references or description.startswith(("Hire: ", "Extension surcharge", "Loss & Damage Waiver")):
            matches.setdefault(item.parent, set()).update(references)
    return [{"invoice": name, "docstatus": candidates[name], "possible_projects": sorted(ids)}
            for name, ids in sorted(matches.items())]


def review():
    """Run via bench execute. Return IDs for manual review without changing the books or stock."""
    if frappe.session.user != "Administrator" and "System Manager" not in frappe.get_roles():
        frappe.throw("System Manager required", frappe.PermissionError)
    tracked = set(frappe.get_all("Rental Unit", pluck="item_code"))
    tracked.update(frappe.get_all("Item", filters={"has_serial_no": 1}, pluck="name"))
    lines = frappe.get_all("Rental Line", fields=["name", "item_code", "serial_no"])
    tracked_lines = {r.name for r in lines if r.serial_no or r.item_code in tracked}
    events = frappe.get_all(
        "Rental Event", filters={"event_type": ["in", ["Issue", "Partial Return", "Missing", "Found"]]},
        fields=["name", "rental_line", "qty", "serial_numbers"],
    )
    tracked_lines.update(r.rental_line for r in events if r.serial_numbers)
    suspect = []
    for row in events:
        if row.rental_line not in tracked_lines:
            continue
        codes = custody.serials(row.serial_numbers)
        if len(codes) != row.qty or len(set(codes)) != len(codes):
            suspect.append(row.name)
    tickets = frappe.get_all(
        "Gear Maintenance Ticket", filters={"status": ["!=", "Resolved"]},
        fields=["name", *custody.REPAIR_FIELDS],
    )
    projects = frappe.get_all("Rental Project", fields=["name", "contract_status", "accepted_quote", "sales_invoice"])
    return {
        "incomplete_serial_events": sorted(suspect),
        "unmatched_quarantine_tickets": sorted(
            t.name for t in tickets
            if custody.repair_blocks(t) and len(set(custody.serials(t.serial_no))) != t.qty
        ),
        "signed_without_archive": sorted(
            p.name for p in projects if p.contract_status == "Signed" and not p.accepted_quote
        ),
        "unlinked_invoice_candidates": invoice_candidates(projects),
    }
