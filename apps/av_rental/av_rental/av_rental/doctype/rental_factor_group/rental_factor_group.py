import frappe
from frappe.model.document import Document

from av_rental import domain, pricing


class RentalFactorGroup(Document):
    def validate(self):
        if float(self.extra_day_increment if self.extra_day_increment is not None else 0.5) < 0:
            frappe.throw("Extra day increment cannot be negative")
        rows = [
            {"day_number": r.day_number, "multiplier": r.multiplier}
            for r in (self.day_factors or [])
        ]
        if rows:
            try:
                pricing.charge_factor_from_curve(
                    1,
                    rows,
                    extra_day_increment=float(self.extra_day_increment or 0.5),
                )
            except domain.DomainError as exc:
                frappe.throw(str(exc))
