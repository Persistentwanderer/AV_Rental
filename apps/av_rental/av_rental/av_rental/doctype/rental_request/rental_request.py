from frappe.model.document import Document

from av_rental.guards import require_validated_insert
from av_rental.operations import validate_fulfilment


class RentalRequest(Document):
    def validate(self):
        # The submitted wishlist is evidence. Only the intake and review actions write it.
        require_validated_insert(self)
        validate_fulfilment(self)
