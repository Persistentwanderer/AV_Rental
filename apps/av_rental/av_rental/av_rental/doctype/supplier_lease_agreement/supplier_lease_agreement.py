import frappe
from frappe.model.document import Document

from av_rental import leases


class SupplierLeaseAgreement(Document):
    def validate(self):
        payload = self.as_dict()
        payload["items"] = [row.as_dict() for row in self.get("items") or []]
        errors = leases.validate_agreement(payload)
        if errors:
            frappe.throw("; ".join(errors))
        dates = leases.reminder_dates(payload, self.renewal_reminder_days or 14)
        self.open_ended = 1 if dates["open_ended"] else 0
        self.renewal_reminder_on = dates["renewal_reminder_on"]
        self.return_due_on = dates["return_due_on"]
        if self.end_date:
            self.estimated_term_cost = leases.period_cost(
                self.start_date,
                self.end_date,
                self.billing_period,
                self.rate_per_period,
            )
        else:
            self.estimated_term_cost = 0
