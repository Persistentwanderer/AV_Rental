import frappe
from frappe.model.document import Document


class RentalInvoiceMomentTemplate(Document):
    def validate(self):
        steps = self.steps or []
        if not steps:
            frappe.throw("Add at least one invoice moment step")
        total = 0.0
        for row in steps:
            pct = float(row.percentage or 0)
            if pct <= 0 or pct > 100:
                frappe.throw(f"Milestone percentage must be in (0, 100], got {pct}")
            total += pct
        if total > 100.01:
            frappe.throw(f"Invoice moment percentages cannot exceed 100% (got {total:.2f}%)")
