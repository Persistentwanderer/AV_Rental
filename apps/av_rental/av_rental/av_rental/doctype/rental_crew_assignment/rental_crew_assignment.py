import frappe
from frappe.model.document import Document

from av_rental import domain


class RentalCrewAssignment(Document):
    def validate(self):
        if self.start_at and self.end_at and domain.parse_dt(self.start_at) >= domain.parse_dt(self.end_at):
            frappe.throw("Shift end must be after its start")
        if self.gear_list and frappe.db.get_value("Gear List", self.gear_list, "rental_project") != self.rental_project:
            frappe.throw("Choose a gear list on the assigned project")
