import frappe
from frappe.model.document import Document

from av_rental.guards import require_validated_insert


class AIIntakeLog(Document):
    def validate(self):
        if self.is_new():
            require_validated_insert(self)
        else:
            frappe.throw("AI intake logs stay as recorded")

    def on_trash(self):
        frappe.throw("AI intake logs cannot be deleted")
