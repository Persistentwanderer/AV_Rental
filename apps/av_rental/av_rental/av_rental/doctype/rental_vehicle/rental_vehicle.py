import frappe
from frappe.model.document import Document

from av_rental import domain


class RentalVehicle(Document):
    def validate(self):
        self.plate = (self.plate or "").strip().upper()
        try:
            if not self.plate or not domain.load_weight(self.max_payload_kg):
                frappe.throw("Enter a plate and positive payload")
        except domain.DomainError as exc:
            frappe.throw(str(exc))
