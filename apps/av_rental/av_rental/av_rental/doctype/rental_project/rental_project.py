import frappe
from frappe.model.document import Document

from av_rental import domain
from av_rental.guards import lock_baseline, reject_delete_with_events


class RentalProject(Document):
    def validate(self):
        start = domain.parse_dt(self.planned_start) if self.planned_start else None
        end = domain.parse_dt(self.planned_end) if self.planned_end else None
        if start and end and end <= start:
            frappe.throw("Planned end must be after planned start")
        if float(self.prep_buffer_hours or 0) < 0:
            frappe.throw("Prep buffer hours cannot be negative")
        if float(self.turnaround_hours or 0) < 0:
            frappe.throw("Turnaround buffer hours cannot be negative")
        load_in = domain.parse_dt(self.load_in) if self.load_in else None
        load_out = domain.parse_dt(self.load_out) if self.load_out else None
        if load_in and load_out and load_out <= load_in:
            frappe.throw("Load out must be after load in")
        if not self.pricing_profile:
            self.pricing_profile = "3-Day Week"
        lock_baseline(self)

    def on_trash(self):
        reject_delete_with_events(self, "this rental project")
