import frappe
from frappe.model.document import Document

from av_rental.rental_house_catalog import format_address


class PartnerRentalHouse(Document):
    def validate(self):
        if not self.address:
            self.address = format_address(self.as_dict()) or self.partner_name
        if self.operating_status in ("Closed", "Merged") and self.supplier:
            frappe.msgprint(
                frappe._("Closed or merged houses should not be used as active sub-hire suppliers."),
                indicator="orange",
            )
