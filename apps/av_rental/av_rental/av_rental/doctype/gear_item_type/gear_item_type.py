import frappe
from frappe.model.document import Document


class GearItemType(Document):
    def validate(self):
        self.type_code = (self.type_code or "").strip().upper()
        if not self.type_code:
            frappe.throw("Type Code is required")
        for field in (
            "typical_power_watts",
            "typical_weight_kg",
            "typical_daily_rate",
            "typical_replacement_value",
        ):
            if float(self.get(field) or 0) < 0:
                frappe.throw(f"{field} cannot be negative")
