from frappe.model.document import Document

from av_rental.guards import require_validated_insert


class RentalInsuranceSubmission(Document):
    def validate(self):
        require_validated_insert(self)
