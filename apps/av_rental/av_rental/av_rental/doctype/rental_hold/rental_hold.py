import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

from av_rental import domain, holds
from av_rental.guards import require_validated_insert
from av_rental.operations import validate_fulfilment


class RentalHold(Document):
    def validate(self):
        validate_fulfilment(self)
        if self.studio_venue and not self.venue_name:
            self.venue_name = frappe.db.get_value("Studio Venue", self.studio_venue, "studio_name") or self.studio_venue
        if self.is_new() and (self.converted_project or self.status == holds.STATUS_CONVERTED):
            frappe.throw("Create an open hold before converting it")
        if not self.expires_at:
            self.expires_at = holds.default_expiry(now_datetime(), holds.DEFAULT_HOLD_HOURS)

        try:
            check_now = now_datetime() if self.is_new() else None
            holds.validate_hold_window(self.hold_start, self.hold_end, self.expires_at, now=check_now)
        except domain.DomainError as exc:
            frappe.throw(str(exc), frappe.ValidationError)

        if not self.items:
            frappe.throw("Add at least one equipment item to hold")

        item_meta = frappe.get_meta("Item")
        has_type_cf = item_meta.has_field("av_gear_item_type")
        for row in self.items:
            if domain.qty(row.qty) <= 0:
                frappe.throw(f"Hold quantity for {row.item_code} must be positive")
            if row.item_code and frappe.db.exists("Item", row.item_code):
                fields = ["item_name", "standard_rate"]
                if has_type_cf:
                    fields.append("av_gear_item_type")
                info = frappe.db.get_value("Item", row.item_code, fields, as_dict=True) or {}
                if not row.item_name and info.get("item_name"):
                    row.item_name = info["item_name"]
                if not row.daily_rate and info.get("standard_rate"):
                    row.daily_rate = info["standard_rate"]
                if has_type_cf and not row.gear_item_type and info.get("av_gear_item_type"):
                    row.gear_item_type = info["av_gear_item_type"]

        if not self.is_new():
            previous = self.get_doc_before_save()
            prev_status = previous.status
            if (self.converted_project != previous.converted_project or
                    (self.status == holds.STATUS_CONVERTED and prev_status != holds.STATUS_CONVERTED)):
                require_validated_insert(self)
            if self.status in holds.OPEN_STATUSES or self.status == holds.STATUS_CONVERTED:
                if holds.is_hold_expired(previous.as_dict(), now_datetime()):
                    frappe.throw("This hold has expired")
                if prev_status in (holds.STATUS_RELEASED, holds.STATUS_EXPIRED):
                    frappe.throw("Closed holds cannot be reopened or converted")
            if prev_status == holds.STATUS_CONVERTED and self.status != holds.STATUS_CONVERTED:
                frappe.throw("Converted holds cannot be reopened; create a new Rental Hold instead.")
