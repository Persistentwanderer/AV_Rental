import frappe
from frappe.model.document import Document

from av_rental.guards import require_validated_insert


class RentalProjectTemplate(Document):
    def validate(self):
        if not self.is_new():
            frappe.throw("Save a new template from the source project")
        require_validated_insert(self)
