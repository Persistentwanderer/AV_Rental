import frappe
from frappe.model.document import Document

from av_rental.guards import require_validated_insert


class InvoiceDeliveryUpdate(Document):
    def validate(self):
        require_validated_insert(self)
        if not self.is_new():
            frappe.throw("Delivery history is append-only")

    def on_trash(self):
        frappe.throw("Delivery history is append-only")
