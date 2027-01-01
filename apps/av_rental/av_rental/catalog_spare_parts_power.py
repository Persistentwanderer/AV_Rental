"""Verified spare parts for power-department SKUs.

Honda numbers come from Honda Parts Europe pages that list the generator model.
Maréchal socket order codes come from the published Maréchal catalogue extract.
"""

from __future__ import annotations

from av_rental.catalog_spare_parts import _sp

POWER_SPARES: dict[str, tuple[dict, ...]] = {
    "PW-HND-EU22I": (
        _sp(
            "Air filter element",
            "17211-Z07-000",
            "https://www.honda-parts.eu/en/power-products/parts/air-filter/air-filter-17211-z07-000",
            kind="Consumable",
            compatible_with="Honda EU22i",
        ),
        _sp(
            "Spark plug",
            "98056-547-57",
            "https://www.honda-parts.eu/eu/power-products/parts/spark-plug/spark-plug-denso-98056-547-57",
            kind="Consumable",
            compatible_with="Honda EU22i",
        ),
    ),
    "PW-HND-EU70IS": (
        _sp(
            "Air filter element",
            "17211-Z3S-003",
            "https://www.honda-parts.eu/en/power-products/parts/air-filter/air-filter-17211-z3s-003",
            kind="Consumable",
            compatible_with="Honda EU70iS",
        ),
    ),
    "PW-MAR-DSN6-SKT": (
        _sp(
            "DSN6 socket-outlet 3P+N+E",
            "6164017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DSN6 63 A",
        ),
        _sp(
            "DSN6 inlet 3P+N+E",
            "6168017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DSN6 63 A",
        ),
    ),
    "PW-MAR-DSN3-SKT": (
        _sp(
            "DSN3 socket-outlet 3P+N+E",
            "6134017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DSN3 32 A",
        ),
        _sp(
            "DSN3 inlet 3P+N+E",
            "6138017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DSN3 32 A",
        ),
    ),
    "PW-MAR-DS9-SKT": (
        _sp(
            "DS9 socket-outlet 3P+N+E",
            "3194017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DS9 150 A",
        ),
        _sp(
            "DS9 inlet 3P+N+E",
            "3198017",
            "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf",
            kind="Replacement",
            compatible_with="Maréchal DS9 150 A",
        ),
    ),
    "PW-NEU-TRUE1": (
        _sp(
            "powerCON TRUE1 TOP female cable connector",
            "NAC3FX-W-TOP",
            "https://www.neutrik.com/en/product/nac3fx-w-top",
            kind="Replacement",
            compatible_with="powerCON TRUE1 and TRUE1 TOP",
        ),
    ),
}
