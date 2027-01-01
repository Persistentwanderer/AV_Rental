import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

from av_rental.operations import apply_vehicle

from av_rental import domain, pricing


class SubHireOrder(Document):
    def validate(self):
        apply_vehicle(self)
        before = self.get_doc_before_save()
        self.received_at = before.received_at if before else None
        if self.status == "Received" and not self.received_at and (not before or before.status != "Received"):
            self.received_at = now_datetime()
        if domain.qty(self.qty) <= 0:
            frappe.throw("Sub-hire qty must be positive")
        start = domain.parse_dt(self.needed_from) if self.needed_from else None
        end = domain.parse_dt(self.needed_until) if self.needed_until else None
        if start and end and end <= start:
            frappe.throw("Needed until must be after needed from")
        if self.gear_list and self.rental_project:
            gl_project = frappe.db.get_value("Gear List", self.gear_list, "rental_project")
            if gl_project and gl_project != self.rental_project:
                frappe.throw("Gear List must belong to the selected Rental Project")
        if self.rental_line:
            line = frappe.db.get_value(
                "Rental Line",
                self.rental_line,
                ["rental_project", "gear_list", "item_code"],
                as_dict=True,
            )
            if line:
                if self.rental_project and line.rental_project != self.rental_project:
                    frappe.throw("Rental Line must belong to the selected Rental Project")
                if not self.rental_project:
                    self.rental_project = line.rental_project
                if not self.gear_list:
                    self.gear_list = line.gear_list
                if not self.item_code:
                    self.item_code = line.item_code
        if self.item_code:
            self.item_name = frappe.db.get_value("Item", self.item_code, "item_name") or self.item_code
        days = pricing.hire_days(self.needed_from, self.needed_until)
        factor = pricing.charge_factor(days, pricing.PROFILE_3_DAY_WEEK)
        self.estimated_cost = round(domain.qty(self.qty) * float(self.supplier_rate or 0) * factor, 2)
