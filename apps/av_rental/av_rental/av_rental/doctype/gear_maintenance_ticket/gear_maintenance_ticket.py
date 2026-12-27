import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

from av_rental import domain


class GearMaintenanceTicket(Document):
    def validate(self):
        if domain.qty(self.qty) <= 0:
            frappe.throw("Ticket qty must be positive")
        if self.item_code:
            self.item_name = frappe.db.get_value("Item", self.item_code, "item_name") or self.item_code
        if not self.reported_on:
            self.reported_on = now_datetime()
        if self.status == "Resolved":
            self.quarantined = 0
            if not self.resolved_on:
                self.resolved_on = now_datetime()
        elif self.status == "Written Off":
            # Written-off gear stays out of rentable fleet until stock ledger adjustment.
            self.quarantined = 1
