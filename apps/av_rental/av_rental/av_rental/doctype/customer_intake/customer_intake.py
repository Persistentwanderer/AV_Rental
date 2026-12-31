import frappe
from frappe.model.document import Document

from av_rental.guards import VALIDATED_INSERT, require_validated_insert


class CustomerIntake(Document):
    def validate(self):
        if self.is_new():
            require_validated_insert(self)
            return
        before = self.get_doc_before_save()
        if before and before.status != self.status and self.flags.get("rental_validation") is not VALIDATED_INSERT:
            frappe.throw("Use the intake review actions to change status", frappe.PermissionError)
