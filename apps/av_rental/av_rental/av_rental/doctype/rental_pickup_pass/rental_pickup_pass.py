import frappe
from frappe.model.document import Document

from av_rental import domain


class RentalPickupPass(Document):
    def validate(self):
        if not self.show_on_portal:
            return
        if not frappe.db.exists("Gear List", {"name": self.gear_list, "rental_project": self.rental_project}):
            frappe.throw("Choose a gear list belonging to this project")
        start = domain.parse_dt(self.pickup_window_start)
        end = domain.parse_dt(self.pickup_window_end)
        if not start or not end or end <= start:
            frappe.throw("Set a valid pickup window before sharing this appointment")
