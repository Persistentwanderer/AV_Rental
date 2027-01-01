import frappe
from frappe.model.document import Document

from av_rental.customer_intake_rules import IntakeError, validate_ai_base_url


class CustomerIntakeSettings(Document):
    def validate(self):
        days = int(self.retention_days or 0)
        limit = int(self.rate_limit_per_hour or 0)
        if not 30 <= days <= 3650:
            frappe.throw("Intake retention must be between 30 and 3650 days")
        if not 1 <= limit <= 60:
            frappe.throw("Public form rate limit must be between 1 and 60 per hour")
        if self.enable_ai_intake:
            if not (self.ai_base_url and self.ai_model):
                frappe.throw("Set the AI base URL and model before enabling extraction")
            try:
                validate_ai_base_url(self.ai_base_url)
            except IntakeError as exc:
                frappe.throw(str(exc))
