from av_rental.install import ensure_supplier_custom_fields
from av_rental.rental_houses import seed_rental_house_directory


def execute():
    ensure_supplier_custom_fields()
    seed_rental_house_directory()
