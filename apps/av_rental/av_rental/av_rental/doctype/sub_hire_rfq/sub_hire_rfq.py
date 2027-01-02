import frappe
from frappe.model.document import Document

from av_rental.guards import require_validated_insert
from av_rental.subhire_actions import validate_rfq


class SubHireRFQ(Document):
    def validate(self):
        before = self.get_doc_before_save()
        if before and before.status == "Converted":
            frappe.throw("Converted supplier offers cannot be edited")
        if self.status == "Converted" or any(r.sub_hire_order for r in self.offers):
            require_validated_insert(self)
        validate_rfq(self, convert=self.status == "Converted")
