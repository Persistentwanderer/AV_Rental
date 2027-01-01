from math import isfinite

import frappe
from frappe.model.document import Document


class GearProductReference(Document):
    def validate(self):
        self.product_code = (self.product_code or "").strip().upper()
        if not self.product_code:
            frappe.throw("Product Code (SKU) is required")
        rate = float(self.online_rate or 0)
        if not isfinite(rate) or rate < 0:
            frappe.throw("Invalid online rate")
        if self.featured_online and not self.published_online:
            frappe.throw("Publish a product before featuring it")
        if self.published_online and (not rate or not self.linked_item or not frappe.db.exists(
            "Item", {"name": self.linked_item, "disabled": 0, "is_stock_item": 1}
        )):
            frappe.throw("Publish only active stock items with a positive online rate")
        for url_field in ("product_url", "manual_url", "photo_source_url", "part_number_source_url"):
            val = (self.get(url_field) or "").strip()
            if val and not (val.startswith("https://") or val.startswith("http://")):
                frappe.throw(f"{url_field} must start with https:// or http://")
        self.photo_status = (
            "Verified Manufacturer Photo"
            if (self.get("image") or "").strip()
            else "TODO - Missing Manufacturer Photo"
        )
        for num_field in (
            "weight_kg",
            "power_watts",
            "max_payload_kg",
            "max_height_cm",
            "daily_rate",
            "replacement_value",
        ):
            if float(self.get(num_field) or 0) < 0:
                frappe.throw(f"{num_field} cannot be negative")
        if self.item_type and frappe.db.exists("Gear Item Type", self.item_type):
            type_doc = frappe.db.get_value(
                "Gear Item Type",
                self.item_type,
                [
                    "category",
                    "mount_standard",
                    "typical_weight_kg",
                    "typical_power_watts",
                    "typical_daily_rate",
                    "typical_replacement_value",
                    "is_consumable",
                ],
                as_dict=True,
            )
            if type_doc:
                self.category = type_doc.category
                if not self.mount_standard and type_doc.mount_standard:
                    self.mount_standard = type_doc.mount_standard
                if not self.weight_kg and type_doc.typical_weight_kg:
                    self.weight_kg = type_doc.typical_weight_kg
                if not self.power_watts and type_doc.typical_power_watts:
                    self.power_watts = type_doc.typical_power_watts
                if not self.daily_rate and type_doc.typical_daily_rate:
                    self.daily_rate = type_doc.typical_daily_rate
                if not self.replacement_value and type_doc.typical_replacement_value:
                    self.replacement_value = type_doc.typical_replacement_value
                if not self.is_consumable and type_doc.is_consumable:
                    self.is_consumable = 1
        if not (self.manufacturer_part_no or "").strip() and not int(self.part_number_unverified or 0):
            frappe.throw("Manufacturer Part No is required unless Part Number Unverified is ticked")
        for row in self.get("spare_parts") or []:
            mpn = (row.manufacturer_part_no or "").strip()
            unverified = int(row.part_number_unverified or 0)
            if not mpn and not unverified:
                frappe.throw(f"Spare part {row.part_name} needs an MPN or Part Number Unverified")
            src = (row.source_url or "").strip()
            if src and not (src.startswith("https://") or src.startswith("http://")):
                frappe.throw("Spare part source_url must start with https:// or http://")
        if int(self.is_combination or 0) and not (self.get("set_contents") or []):
            frappe.throw("Combination / kit SKUs must list default set contents")
