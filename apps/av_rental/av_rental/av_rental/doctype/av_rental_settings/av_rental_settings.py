import frappe
from frappe.model.document import Document

from av_rental import domain, warehouse


class AVRentalSettings(Document):
    def validate(self):
        rows = [r.as_dict() for r in (self.get("warehouse_statuses") or [])]
        if rows:
            try:
                normalized = warehouse.validate_warehouse_statuses(rows)
            except domain.DomainError as exc:
                frappe.throw(str(exc))
            self.set("warehouse_statuses", [])
            for row in normalized:
                self.append("warehouse_statuses", row)

