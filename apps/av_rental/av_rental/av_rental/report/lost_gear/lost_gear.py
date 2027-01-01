"""Loss register. Financial settlement never returns physical stock."""
from collections import defaultdict

import frappe
from frappe import _

from av_rental import api, custody, domain


def _loss_invoices(project):
    if not frappe.has_permission("Sales Invoice", "read"):
        return {}
    invoices = frappe.get_list(
        "Sales Invoice", filters={"av_rental_project": project, "docstatus": ["<", 2], "is_return": 0},
        fields=["name", "docstatus"], limit_page_length=0,
    )
    states = {inv.name: inv.docstatus for inv in invoices}
    if not states:
        return {}
    charges = defaultdict(list)
    for row in frappe.get_all(
        "Sales Invoice Item", filters={"parent": ["in", list(states)], "av_loss_event": ["is", "set"]},
        fields=["parent", "av_loss_event", "item_code", "qty", "net_amount"],
    ):
        row.submitted = states[row.parent] == 1
        charges[row.av_loss_event].append(row)
    return charges


def execute(filters=None):
    project = (filters or {}).get("rental_project")
    columns = [
        dict(fieldname="rental_line", label=_("Rental Line"), fieldtype="Link", options="Rental Line", width=145),
        dict(fieldname="item_code", label=_("Item"), fieldtype="Link", options="Item", width=145),
        dict(fieldname="status", label=_("Status"), fieldtype="Data", width=115),
        dict(fieldname="missing_qty", label=_("Missing Qty"), fieldtype="Float", width=105),
        dict(fieldname="found_qty", label=_("Qty Found"), fieldtype="Float", width=100),
        dict(fieldname="serials", label=_("Serial Nos"), fieldtype="Data", width=180),
        dict(fieldname="last_event", label=_("Rental Event"), fieldtype="Link", options="Rental Event", width=145),
        dict(fieldname="billing", label=_("Billing"), fieldtype="Data", width=145),
        dict(fieldname="invoice", label=_("Sales Invoice"), fieldtype="Link", options="Sales Invoice", width=170),
    ]
    if not project:
        return columns, []
    lists, lines, events = api._snapshot(project)
    charges = _loss_invoices(project)
    history = defaultdict(list)
    for event in events:
        if event.event_type in (domain.EVENT_MISSING, domain.EVENT_FOUND):
            history[event.rental_line].append(event)
    rows = []
    for line in lines:
        prior = history[line.name]
        if not prior:
            continue
        missing = domain.unresolved_missing_qty(prior)
        last = prior[-1].name
        row = dict(rental_line=line.name, item_code=line.item_code, last_event=last,
                   missing_qty=missing, found_qty=domain.found_qty(prior),
                   serials=", ".join(sorted(custody.outstanding(prior)[1])),
                   status=_("Missing") if missing else _("Found"))
        linked = [charge for event in prior for charge in charges.get(event.name, [])]
        if linked:
            charge = linked[-1]
            row.update(invoice=charge.parent, billing=_("Review invoice"))
            if (len(linked) == 1 and last == charge.av_loss_event and charge.item_code == line.item_code
                    and missing == charge.qty and charge.net_amount > 0):
                row["billing"] = _("Billed") if charge.submitted else _("Draft")
        rows.append(row)
    return columns, rows
