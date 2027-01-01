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
        self._validate_clearance()

    def _validate_clearance(self):
        from av_rental.guards import VALIDATED_INSERT

        previous = self.get_doc_before_save()
        fields = ("repair_clearance", "cleared_by", "cleared_at", "clearance_reason")
        if self.flags.get("rental_validation") is not VALIDATED_INSERT:
            if any(str(self.get(k) or "") != (str(previous.get(k) or "") if previous else "") for k in fields):
                frappe.throw("Use the manager clearance action", frappe.PermissionError)
            # Changing the repair invalidates any previous release decision.
            if previous and any(previous.get(k) != self.get(k) for k in (
                "item_code", "serial_no", "qty", "severity", "status", "issue_description", "warehouse"
            )):
                self.repair_clearance = 0
        if self.status != "Resolved":
            self.quarantined = int(not (self.repair_clearance and self.severity == "Minor"
                                        and self.status in ("In Repair", "Awaiting Parts")))
