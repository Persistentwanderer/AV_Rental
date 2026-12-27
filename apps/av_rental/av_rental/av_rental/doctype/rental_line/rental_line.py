import frappe
from frappe.model.document import Document

from av_rental import domain, pricing
from av_rental.guards import lock_baseline, reject_delete_with_events


class RentalLine(Document):
    def validate(self):
        if not self.gear_list:
            frappe.throw("Gear List is required")
        gear = frappe.db.get_value(
            "Gear List",
            self.gear_list,
            ["rental_project", "planned_out", "planned_in", "warehouse"],
            as_dict=True,
        )
        if not gear:
            frappe.throw("Gear List was not found")
        if self.rental_project and self.rental_project != gear.rental_project:
            frappe.throw("Rental Line must stay on the gear list's project")
        self.rental_project = gear.rental_project
        if self.parent_rental_line:
            if self.parent_rental_line == self.name:
                frappe.throw("A rental line cannot be its own parent")
            parent_list = frappe.db.get_value("Rental Line", self.parent_rental_line, "gear_list")
            if parent_list and parent_list != self.gear_list:
                frappe.throw("Parent rental line must belong to the same gear list")
        if not self.planned_out:
            self.planned_out = gear.planned_out
        if not self.planned_in:
            self.planned_in = gear.planned_in
        if not self.warehouse:
            self.warehouse = gear.warehouse
        if self.item_code:
            item_meta = frappe.get_meta("Item")
            item_fields = ["item_name", "stock_uom", "standard_rate", "valuation_rate", "weight_per_unit", "brand"]
            if item_meta.has_field("av_gear_item_type"):
                item_fields.append("av_gear_item_type")
            if item_meta.has_field("av_power_watts"):
                item_fields.append("av_power_watts")
            item = frappe.db.get_value("Item", self.item_code, item_fields, as_dict=True)
            if item:
                self.item_name = item.item_name
                if not self.uom:
                    self.uom = item.stock_uom
                if not self.brand and item.get("brand"):
                    self.brand = item.brand
                if not self.gear_item_type and item.get("av_gear_item_type"):
                    self.gear_item_type = item.av_gear_item_type
                if not self.unit_power_watts and item.get("av_power_watts"):
                    self.unit_power_watts = item.av_power_watts
                if not self.daily_rate and item.standard_rate:
                    self.daily_rate = item.standard_rate
                if not self.replacement_value and item.valuation_rate:
                    self.replacement_value = item.valuation_rate
                if not self.unit_weight_kg and item.weight_per_unit:
                    self.unit_weight_kg = item.weight_per_unit
        if self.gear_item_type and frappe.db.exists("Gear Item Type", self.gear_item_type):
            type_doc = frappe.db.get_value(
                "Gear Item Type",
                self.gear_item_type,
                [
                    "is_consumable",
                    "typical_daily_rate",
                    "typical_weight_kg",
                    "typical_power_watts",
                    "typical_replacement_value",
                ],
                as_dict=True,
            )
            if type_doc:
                if not self.is_consumable and type_doc.is_consumable:
                    self.is_consumable = 1
                if not self.daily_rate and type_doc.typical_daily_rate:
                    self.daily_rate = type_doc.typical_daily_rate
                if not self.unit_weight_kg and type_doc.typical_weight_kg:
                    self.unit_weight_kg = type_doc.typical_weight_kg
                if not self.unit_power_watts and type_doc.typical_power_watts:
                    self.unit_power_watts = type_doc.typical_power_watts
                if not self.replacement_value and type_doc.typical_replacement_value:
                    self.replacement_value = type_doc.typical_replacement_value
        if domain.qty(self.qty) <= 0:
            frappe.throw("Qty must be positive")
        start = domain.parse_dt(self.planned_out) if self.planned_out else None
        end = domain.parse_dt(self.planned_in) if self.planned_in else None
        if start and end and end <= start:
            frappe.throw("Planned in must be after planned out")

        profile = (
            frappe.db.get_value("Rental Project", self.rental_project, "pricing_profile")
            or pricing.PROFILE_3_DAY_WEEK
        )
        charge = pricing.line_charge(
            self.qty,
            self.daily_rate,
            self.planned_out,
            self.planned_in,
            discount_pct=self.discount_pct or 0.0,
            profile=profile,
            is_consumable=bool(self.is_consumable),
            charge_days_override=self.charge_days or None,
        )
        self.charge_days = charge["charge_days"]
        self.line_total = charge["net_total"]
        lock_baseline(self)

    def on_trash(self):
        reject_delete_with_events(self, "this rental line")
