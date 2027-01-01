import frappe
from frappe.model.document import Document

from av_rental import domain, pricing
from av_rental.operations import holiday_dates
from av_rental.guards import VALIDATED_INSERT, lock_baseline, reject_delete_with_events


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
        if not self.line_type:
            self.line_type = domain.LINE_TYPE_CATALOG
        if self.sub_hire_order:
            self.is_subrented = 1

        if not self.planned_out:
            self.planned_out = gear.planned_out
        if not self.planned_in:
            self.planned_in = gear.planned_in
        if not self.warehouse:
            self.warehouse = gear.warehouse

        self._apply_linked_schedule()
        self._check_kit_edit()

        try:
            domain.load_weight(self.unit_weight_kg)
        except domain.DomainError as exc:
            frappe.throw(str(exc))
        if self.line_type == domain.LINE_TYPE_COMMENT:
            self.qty = 0
            self.daily_rate = 0
            self.charge_days = 0
            self.discount_pct = 0
            self.line_total = 0
            self.unit_weight_kg = 0
            self.unit_power_watts = 0
            if not (self.item_name or self.description):
                frappe.throw("Comment / Section line requires Item Name or Description")
            lock_baseline(self)
            return

        if self.line_type == domain.LINE_TYPE_CATALOG and not self.item_code:
            frappe.throw("Item is required for Catalog Item lines")
        if self.line_type == domain.LINE_TYPE_TEMP and not (self.item_name or self.description):
            frappe.throw("Temporary Equipment requires a name or description")

        swapping = self.flags.get('approved_swap') is VALIDATED_INSERT
        if self.item_code:
            item_meta = frappe.get_meta("Item")
            item_fields = ["item_name", "stock_uom", "standard_rate", "valuation_rate", "weight_per_unit", "brand"]
            if item_meta.has_field("av_gear_item_type"):
                item_fields.append("av_gear_item_type")
            if item_meta.has_field("av_power_watts"):
                item_fields.append("av_power_watts")
            item_fields.extend(["av_external_remarks", "av_product_reference"])
            item = frappe.db.get_value("Item", self.item_code, item_fields, as_dict=True)
            if item:
                # Snapshot public copy once. Never refresh a quoted line from a changing catalog.
                if (self.is_new() and not self.external_remarks) or (not self.is_new() and self.has_value_changed("item_code")):
                    self.external_remarks = item.av_external_remarks or (
                        frappe.db.get_value("Gear Product Reference", item.av_product_reference, "external_remarks")
                        if item.av_product_reference else None
                    )
                self.item_name = item.item_name
                if not self.uom:
                    self.uom = item.stock_uom
                if not self.brand and item.get("brand"):
                    self.brand = item.brand
                if not self.gear_item_type and item.get("av_gear_item_type"):
                    self.gear_item_type = item.av_gear_item_type
                if not self.unit_power_watts and item.get("av_power_watts"):
                    self.unit_power_watts = item.av_power_watts
                if not swapping and not self.daily_rate and item.standard_rate:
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
                if not swapping and not self.daily_rate and type_doc.typical_daily_rate:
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
        u_start_dt = domain.parse_dt(self.usage_start) if self.usage_start else None
        u_end_dt = domain.parse_dt(self.usage_end) if self.usage_end else None
        if u_start_dt and u_end_dt and u_end_dt <= u_start_dt:
            frappe.throw("Usage end must be after usage start")

        proj_meta = frappe.db.get_value(
            "Rental Project",
            self.rental_project,
            ["pricing_profile", "factor_group", "discount_group", "non_working_days"],
            as_dict=True,
        ) or {}
        profile = proj_meta.get("pricing_profile") or pricing.PROFILE_3_DAY_WEEK
        day_curve, extra_inc = self._load_factor_curve(proj_meta.get("factor_group"))
        if not swapping and not float(self.discount_pct or 0) and proj_meta.get("discount_group"):
            dg_doc = self._load_discount_group(proj_meta.get("discount_group"))
            category = ""
            if self.gear_item_type and frappe.db.exists("Gear Item Type", self.gear_item_type):
                category = frappe.db.get_value("Gear Item Type", self.gear_item_type, "category") or ""
            self.discount_pct = pricing.resolve_discount_pct(
                dg_doc,
                item_code=self.item_code or "",
                gear_item_type=self.gear_item_type or "",
                category=category,
                explicit_discount_pct=self.discount_pct,
            )

        bill_start, bill_end = domain.usage_window(
            {
                "planned_out": self.planned_out,
                "planned_in": self.planned_in,
                "usage_start": self.usage_start,
                "usage_end": self.usage_end,
            }
        )
        if int(self.kit_component or 0):
            from av_rental.catalog_kit_visibility import kit_component_daily_rate

            product = {}
            if self.item_code and frappe.db.exists("Gear Product Reference", self.item_code):
                product = frappe.db.get_value(
                    "Gear Product Reference",
                    self.item_code,
                    ["product_name", "daily_rate", "item_type"],
                    as_dict=True,
                ) or {}
            kept = kit_component_daily_rate(
                {
                    "item_code": self.item_code,
                    "daily_rate": self.daily_rate or product.get("daily_rate") or 0,
                    "notes": self.description or "",
                },
                product,
            )
            self.daily_rate = kept
        charge = pricing.line_charge(
            self.qty,
            self.daily_rate,
            bill_start or self.planned_out,
            bill_end or self.planned_in,
            discount_pct=self.discount_pct or 0.0,
            profile=profile,
            is_consumable=bool(self.is_consumable),
            charge_days_override=self.charge_days or None,
            day_curve=day_curve,
            extra_day_increment=extra_inc,
            holidays=holiday_dates(proj_meta.get("non_working_days")),
        )
        self.charge_days = charge["charge_days"]
        self.line_total = charge["net_total"]
        lock_baseline(self)

    def _apply_linked_schedule(self):
        if not self.schedule_name or not self.rental_project:
            return
        if not frappe.db.exists("DocType", "Rental Project Schedule"):
            return
        sched = frappe.db.get_value(
            "Rental Project Schedule",
            {
                "parent": self.rental_project,
                "parenttype": "Rental Project",
                "schedule_name": self.schedule_name,
            },
            ["start_datetime", "end_datetime", "is_usage_period"],
            as_dict=True,
        )
        if not sched:
            return
        if sched.is_usage_period:
            if not self.usage_start:
                self.usage_start = sched.start_datetime
            if not self.usage_end:
                self.usage_end = sched.end_datetime
        else:
            if not self.planned_out:
                self.planned_out = sched.start_datetime
            if not self.planned_in:
                self.planned_in = sched.end_datetime

    def _check_kit_edit(self):
        before = self.get_doc_before_save()
        if not before or self.flags.get("kit_sync") is VALIDATED_INSERT:
            return
        # Document.is_locked reports Frappe's background job lock, not the kit field.
        if before.kit_component and before.get("is_locked"):
            protected = ("parent_rental_line", "kit_component", "is_locked", "allow_removal",
                         "gear_list", "item_code", "line_type", "qty", "warehouse", "planned_out", "planned_in")
            if any(self.has_value_changed(field) for field in protected):
                frappe.throw("Edit the parent kit to change its locked components")
        if self.has_value_changed("item_code") or self.has_value_changed("line_type"):
            if frappe.db.exists("Rental Line", {"parent_rental_line": self.name, "kit_component": 1}):
                frappe.throw("Remove the planned kit and book the replacement as a new line")
        if self.has_value_changed("planned_out") or self.has_value_changed("planned_in"):
            if not self.has_value_changed("charge_days"):
                self.charge_days = None

    def on_update(self):
        before = self.get_doc_before_save()
        if not before or self.parent_rental_line or self.flags.get("kit_sync") is VALIDATED_INSERT:
            return
        fields = ("gear_list", "warehouse", "planned_out", "planned_in")
        changed = [key for key in fields if self.has_value_changed(key)]
        resize = self.has_value_changed("qty")
        if not changed and not resize:
            return
        from av_rental.catalog_kit_visibility import scaled_component_quantity

        for name in frappe.get_all("Rental Line", filters={
            "parent_rental_line": self.name, "kit_component": 1, "is_locked": 1,
        }, pluck="name", order_by="name asc"):
            child = frappe.get_doc("Rental Line", name, for_update=True)
            if child.parent_rental_line != self.name:
                frappe.throw("Kit contents changed. Reload the booking and try again.")
            if resize:
                child.qty = scaled_component_quantity(child.qty, before.qty, self.qty)
            for key in changed:
                child.set(key, self.get(key))
            if "planned_in" in changed or "planned_out" in changed:
                child.charge_days = None
            child.flags.kit_sync = VALIDATED_INSERT
            child.save()  # Includes event-history guards. Any failure rolls back the entire edit.

    def after_insert(self):
        if self.flags.get("restore_kit_snapshot") is VALIDATED_INSERT:
            return
        self._reserve_locked_kit_components()
        self._auto_add_stand_sandbags()

    def _reserve_locked_kit_components(self):
        if self.parent_rental_line or not self.item_code:
            return
        from av_rental.catalog_kit_visibility import kit_component_daily_rate
        from av_rental.catalog_set_contents import set_contents_for

        contents = set_contents_for(self.item_code)
        if not contents:
            return
        for row in contents:
            if not int(row.get("is_mandatory") or 0):
                continue
            child_code = row["component_product"]
            if not frappe.db.exists("Item", child_code):
                frappe.throw(f"Kit component {child_code} has no Item, so {self.item_code} cannot be booked")
            if frappe.db.exists(
                "Rental Line",
                {"parent_rental_line": self.name, "item_code": child_code},
            ):
                continue
            product = {}
            if frappe.db.exists("Gear Product Reference", child_code):
                product = frappe.db.get_value(
                    "Gear Product Reference",
                    child_code,
                    ["product_name", "daily_rate", "item_type"],
                    as_dict=True,
                ) or {}
            frappe.get_doc(
                {
                    "doctype": "Rental Line",
                    "gear_list": self.gear_list,
                    "parent_rental_line": self.name,
                    "item_code": child_code,
                    "qty": float(self.qty or 0) * float(row.get("qty") or 0),
                    "daily_rate": kit_component_daily_rate(row, product),
                    "kit_component": 1,
                    "is_locked": int(row.get("is_locked") or 0),
                    "allow_removal": int(row.get("allow_removal") or 0),
                    "show_on_customer_documents": int(row.get("show_on_customer_documents") or 0),
                    "returnable": int(row.get("returnable") or 0),
                    "shortage_severity": row.get("shortage_severity") or "Blocking",
                    "planned_out": self.planned_out,
                    "planned_in": self.planned_in,
                    "warehouse": self.warehouse,
                }
            ).insert(ignore_permissions=True)

    def _auto_add_stand_sandbags(self):
        if self.parent_rental_line or not self.item_code:
            return
        if not frappe.db.exists("DocType", "AV Rental Settings"):
            return
        settings = frappe.get_single("AV Rental Settings")
        if not int(settings.get("auto_add_stand_sandbags") if settings.get("auto_add_stand_sandbags") is not None else 1):
            return
        from av_rental.catalog_kit_visibility import DEFAULT_SANDBAG_PRODUCT, sandbag_addon_for_line
        from av_rental.catalog_products import GEAR_PRODUCTS
        from av_rental.catalog_set_contents import set_contents_for

        # Do not enrich 1,200+ products with images, packing and spares on each insert.
        products = {p["product_code"]: p for p in GEAR_PRODUCTS}
        addon = sandbag_addon_for_line(
            self.as_dict(),
            set_contents_for(self.item_code),
            products,
            sandbags_per_stand=float(settings.get("sandbags_per_stand") or 2),
            sandbag_product=(settings.get("default_sandbag_product") or DEFAULT_SANDBAG_PRODUCT),
        )
        if not addon:
            return
        sandbag_code = addon["item_code"]
        if not frappe.db.exists("Item", sandbag_code):
            return
        if frappe.db.exists("Rental Line", {"parent_rental_line": self.name, "item_code": sandbag_code}):
            return
        frappe.get_doc(
            {
                "doctype": "Rental Line",
                "gear_list": self.gear_list,
                "parent_rental_line": self.name,
                "item_code": sandbag_code,
                "qty": addon["qty"],
                "daily_rate": addon["daily_rate"],
                "kit_component": 1,
                "is_locked": 1,
                "allow_removal": 1,
                "show_on_customer_documents": 1,
                "returnable": 1,
                "shortage_severity": "Warning",
                "planned_out": self.planned_out,
                "planned_in": self.planned_in,
                "warehouse": self.warehouse,
            }
        ).insert(ignore_permissions=True)

    def _load_factor_curve(self, factor_group_name: str | None):
        if not factor_group_name or not frappe.db.exists("DocType", "Rental Factor Group"):
            return None, 0.5
        if not frappe.db.exists("Rental Factor Group", factor_group_name):
            return None, 0.5
        extra = frappe.db.get_value("Rental Factor Group", factor_group_name, "extra_day_increment")
        rows = frappe.get_all(
            "Rental Factor Day",
            filters={"parent": factor_group_name, "parenttype": "Rental Factor Group"},
            fields=["day_number", "multiplier"],
            order_by="day_number asc",
        )
        return (rows or None), float(extra if extra is not None else 0.5)

    def _load_discount_group(self, group_name: str | None) -> dict | None:
        if not group_name or not frappe.db.exists("DocType", "Rental Discount Group"):
            return None
        if not frappe.db.exists("Rental Discount Group", group_name):
            return None
        default_pct = frappe.db.get_value("Rental Discount Group", group_name, "default_discount_pct") or 0
        rules = frappe.get_all(
            "Rental Discount Rule",
            filters={"parent": group_name, "parenttype": "Rental Discount Group"},
            fields=["scope_type", "gear_category", "gear_item_type", "item_code", "discount_pct"],
        )
        return {"default_discount_pct": float(default_pct), "rules": rules}

    def on_trash(self):
        from av_rental.catalog_kit_visibility import locked_component_removal_blocked

        reject_delete_with_events(self, "this rental line")
        deleting = frappe.flags.get("av_deleting_kit")
        if self.parent_rental_line and deleting == (VALIDATED_INSERT, self.parent_rental_line):
            return
        if locked_component_removal_blocked(self.as_dict()):
            frappe.throw("This kit component is locked and cannot be removed from the job")
        if self.parent_rental_line:
            return
        try:
            frappe.flags.av_deleting_kit = (VALIDATED_INSERT, self.name)
            for name in frappe.get_all("Rental Line", filters={
                "parent_rental_line": self.name, "kit_component": 1,
            }, pluck="name", order_by="name asc"):
                frappe.delete_doc("Rental Line", name)
        finally:
            frappe.flags.av_deleting_kit = deleting
