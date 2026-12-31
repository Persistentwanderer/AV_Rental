import frappe
from frappe.model.document import Document

from av_rental.operations import apply_vehicle

from av_rental import barcodes, domain, warehouse
from av_rental.guards import lock_baseline, reject_delete_with_events


class GearList(Document):
    def validate(self):
        apply_vehicle(self)
        start = domain.parse_dt(self.planned_out) if self.planned_out else None
        end = domain.parse_dt(self.planned_in) if self.planned_in else None
        if start and end and end <= start:
            frappe.throw("Planned in must be after planned out")
        try:
            domain.load_weight(self.max_payload_kg)
        except domain.DomainError as exc:
            frappe.throw(str(exc))
        self._parent_in_same_project()
        self._unique_name()
        self._validate_prep_status()
        if self.name and not self.list_barcode:
            self.list_barcode = barcodes.generate_list_barcode(self.name)
        lock_baseline(self)

    def _validate_prep_status(self):
        if not self.prep_status:
            self.prep_status = "Pending"
        if not frappe.db.exists("DocType", "AV Rental Settings"):
            return
        cfg_rows = frappe.get_all(
            "Warehouse Prep Status",
            filters={"parent": "AV Rental Settings", "parenttype": "AV Rental Settings"},
            fields=["status_name", "display_order", "color", "is_locked", "allowed_next_statuses"],
            order_by="display_order asc",
        )
        prev = self.get_doc_before_save()
        prev_status = prev.get("prep_status") if prev else ""
        try:
            warehouse.validate_prep_transition(prev_status, self.prep_status, cfg_rows or None)
        except domain.DomainError as exc:
            frappe.throw(str(exc))

    def after_insert(self):
        if self.name and not self.list_barcode:
            code = barcodes.generate_list_barcode(self.name)
            self.list_barcode = code
            frappe.db.set_value("Gear List", self.name, "list_barcode", code, update_modified=False)

    def on_trash(self):
        if frappe.db.exists("Gear List", {"parent_gear_list": self.name}):
            frappe.throw("Remove child gear lists before deleting this one")
        if frappe.db.exists("Rental Line", {"gear_list": self.name}):
            frappe.throw("Remove rental lines before deleting this gear list")
        reject_delete_with_events(self, "this gear list")

    def _parent_in_same_project(self):
        parent = self.parent_gear_list
        if not parent:
            return
        if parent == self.name:
            frappe.throw("A gear list cannot be its own parent")
        parent_project = frappe.db.get_value("Gear List", parent, "rental_project")
        if parent_project and parent_project != self.rental_project:
            frappe.throw("Parent gear list must belong to the same rental project")
        seen = {self.name}
        current = parent
        while current:
            if current in seen:
                frappe.throw("Gear list parent cycle")
            seen.add(current)
            current = frappe.db.get_value("Gear List", current, "parent_gear_list")

    def _unique_name(self):
        existing = frappe.db.exists(
            "Gear List",
            {
                "rental_project": self.rental_project,
                "list_name": self.list_name,
                "name": ["!=", self.name],
            },
        )
        if existing:
            frappe.throw(f"This project already has a gear list named {self.list_name}")
