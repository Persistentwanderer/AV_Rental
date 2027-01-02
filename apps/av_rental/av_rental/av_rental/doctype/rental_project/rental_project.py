import frappe
from frappe.model.document import Document

from av_rental.operations import holiday_dates, project_defaults, update_project_prices, validate_fulfilment

from av_rental import domain
from av_rental.guards import lock_baseline, reject_delete_with_events


class RentalProject(Document):
    def validate(self):
        validate_fulfilment(self)
        project_defaults(self)
        if self.studio_venue:
            studio = frappe.db.get_value(
                "Studio Venue",
                self.studio_venue,
                ["studio_name", "delivery_address", "phone"],
                as_dict=True,
            )
            if studio:
                self.venue_name = studio.studio_name
                self.venue_address = studio.delivery_address
                if studio.phone and not self.site_phone:
                    self.site_phone = studio.phone
        before = self.get_doc_before_save()
        if self.customer and (not before or self.customer != before.customer):
            self.customer_planning_notes = frappe.db.get_value("Customer", self.customer, "av_planning_notes") or ""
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
        previous = self.get_doc_before_save()
        immutable = ("accepted_quote", "signature_hash", "signature_svg", "signed_by_email", "signed_by_name", "signed_at")
        if any((self.get(k) or "") != (previous.get(k) if previous and previous.get(k) else "") for k in immutable):
            frappe.throw("Use online quote acceptance to record a signature")
        if (self.contract_status == "Signed") != bool(previous and previous.contract_status == "Signed"):
            frappe.throw("Signed status can only be recorded by accepting a quote")
        self._validate_parent_project()
        self._validate_schedules()
        self._apply_customer_discount_group()
        contacts = self.get("client_contacts") or []
        if contacts and not self.primary_client_contact:
            primary = next((row for row in contacts if row.is_primary), contacts[0])
            self.primary_client_contact = primary.contact_name
            if not self.primary_client_email and primary.email:
                self.primary_client_email = primary.email
            if not self.primary_client_phone and primary.phone:
                self.primary_client_phone = primary.phone
        lock_baseline(self)

    def on_update(self):
        before = self.get_doc_before_save()
        dates = set()
        if before and before.non_working_days != self.non_working_days:
            dates = holiday_dates(before.non_working_days) ^ holiday_dates(self.non_working_days)
        reset = bool(before and self.project_type and self.project_type != before.project_type
                     and self.pricing_profile != before.pricing_profile)
        if dates or reset or self.services or self.additional_costs or (before and (before.services or before.additional_costs)):
            self.estimated_hire_total = update_project_prices(self.name, changed_dates=dates, reset_profile=reset)

    def _validate_parent_project(self):
        parent = self.parent_rental_project
        if not parent:
            return
        if parent == self.name:
            frappe.throw("A rental project cannot be its own parent")
        seen = {self.name}
        current = parent
        while current:
            if current in seen:
                frappe.throw("Rental project parent cycle detected")
            seen.add(current)
            current = frappe.db.get_value("Rental Project", current, "parent_rental_project")

    def _validate_schedules(self):
        seen_names = set()
        for row in self.get("time_schedules") or []:
            s_name = (row.schedule_name or "").strip()
            if s_name:
                if s_name in seen_names:
                    frappe.throw(f"Duplicate schedule name {s_name!r} on Rental Project")
                seen_names.add(s_name)
            st = domain.parse_dt(row.start_datetime) if row.start_datetime else None
            en = domain.parse_dt(row.end_datetime) if row.end_datetime else None
            if st and en and en <= st:
                frappe.throw(f"Schedule {s_name or row.idx}: end must be after start")

    def _apply_customer_discount_group(self):
        if self.discount_group or not self.customer:
            return
        if frappe.db.exists("DocType", "Customer") and frappe.get_meta("Customer").has_field("av_discount_group"):
            cust_dg = frappe.db.get_value("Customer", self.customer, "av_discount_group")
            if cust_dg:
                self.discount_group = cust_dg

    def on_trash(self):
        reject_delete_with_events(self, "this rental project")
