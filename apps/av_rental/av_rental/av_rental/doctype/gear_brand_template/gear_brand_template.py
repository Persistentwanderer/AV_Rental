import frappe
from frappe.model.document import Document


class GearBrandTemplate(Document):
    def validate(self):
        if not self.supported_types:
            frappe.throw("Add at least one supported Gear Item Type for this brand template")
        seen = set()
        for row in self.supported_types:
            if not row.item_type:
                frappe.throw("Each supported row must reference a Gear Item Type")
            if row.item_type in seen:
                frappe.throw(f"Duplicate Gear Item Type {row.item_type} in brand template {self.brand}")
            seen.add(row.item_type)
            type_doc = frappe.db.get_value(
                "Gear Item Type",
                row.item_type,
                [
                    "category",
                    "mount_standard",
                    "typical_daily_rate",
                    "typical_weight_kg",
                    "typical_power_watts",
                    "typical_replacement_value",
                ],
                as_dict=True,
            )
            if not type_doc:
                continue
            row.category = type_doc.category
            if not row.default_mount and type_doc.mount_standard:
                row.default_mount = type_doc.mount_standard
            if not row.default_daily_rate and type_doc.typical_daily_rate:
                row.default_daily_rate = type_doc.typical_daily_rate
            if not row.default_weight_kg and type_doc.typical_weight_kg:
                row.default_weight_kg = type_doc.typical_weight_kg
            if not row.default_power_watts and type_doc.typical_power_watts:
                row.default_power_watts = type_doc.typical_power_watts
            if not row.default_replacement_value and type_doc.typical_replacement_value:
                row.default_replacement_value = type_doc.typical_replacement_value
