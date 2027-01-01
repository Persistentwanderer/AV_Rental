import frappe
from frappe.model.document import Document


class RentalDiscountGroup(Document):
    def validate(self):
        default_pct = float(self.default_discount_pct or 0)
        if default_pct < 0 or default_pct > 100:
            frappe.throw("Default discount percentage must be between 0 and 100")
        for row in self.rules or []:
            pct = float(row.discount_pct or 0)
            if pct < 0 or pct > 100:
                frappe.throw(f"Rule discount percentage must be between 0 and 100 (got {pct})")
