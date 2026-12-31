import frappe
from frappe.model.document import Document

from av_rental.guards import require_validated_insert


class BenchQCRecord(Document):
    def validate(self):
        if not self.is_new():
            frappe.throw("Record a new inspection instead of changing a completed checklist")
        require_validated_insert(self)

    def on_trash(self):
        frappe.throw("Completed checklists cannot be deleted")
