import frappe
from frappe.model.document import Document

from av_rental import domain


class GearKit(Document):
    def validate(self):
        if not self.items:
            frappe.throw("Add at least one item to this gear kit")
        seen = set()
        total_weight = 0.0
        total_power = 0.0
        for row in self.items:
            if not row.item_code:
                frappe.throw("Each kit row must specify an item")
            if domain.qty(row.qty) <= 0:
                frappe.throw(f"Qty for {row.item_code} must be positive")
            if row.item_code in seen:
                frappe.throw(f"Duplicate item {row.item_code} in gear kit; combine quantities instead")
            seen.add(row.item_code)
            if row.item_code and not row.unit_weight_kg:
                weight = frappe.db.get_value("Item", row.item_code, "weight_per_unit")
                if weight:
                    row.unit_weight_kg = weight
            if not row.is_optional:
                total_weight += domain.qty(row.qty) * float(row.unit_weight_kg or 0)
                total_power += domain.qty(row.qty) * float(row.unit_power_watts or 0)
        self.total_weight_kg = round(total_weight, 2)
        self.total_power_watts = round(total_power, 2)
