"""Manufacturer-verified catalogue specs.

Only values read from the manufacturer's own page, datasheet, or manual are
stored here. Each record keeps the source URL. Estimates stay on the packing
fallback and are not copied into these fields.
"""

from __future__ import annotations

import json
from pathlib import Path

ARRI_M18 = "https://www.arri.com/en/lighting/daylight-tungsten/daylight/m-series/m18"
COLLECTED_PATH = Path(__file__).resolve().parent / "catalog_collected_specs.json"

VERIFIED_SPECS = {
    "LT-ARRI-M18": {
        "product_url": ARRI_M18,
        "datasheet_url": ARRI_M18,
        "weight_kg": 11.5,
        "weight_source_url": ARRI_M18,
        "weight_data_tier": "Verified",
        "dimensions_cm": "52.5 x 38.8 x 39.3",
        "dimensions_source_url": ARRI_M18,
        "packed_length_cm": 55.5,
        "packed_width_cm": 51.0,
        "packed_height_cm": 53.0,
        "packed_weight_kg": 14.9,
        "packed_dims_source_url": ARRI_M18,
        "packed_dims_unverified": 0,
        "packed_data_tier": "Verified",
        "power_watts": 1800.0,
        "power_draw_source_url": ARRI_M18,
        "voltage_input": "100-140 V via ARRI ballast; runs from most domestic sockets",
        "mount_standard": "28 mm / 1 1/8 in spigot",
        "color_temp_range": "6000 K",
        "ip_rating": "IP23",
        "key_specs": (
            "ARRI M18 1,800 W open-face HMI. Net weight 11.5 kg, packed 14.9 kg. "
            "Packed size 530 x 510 x 555 mm. Body excl. pin 525 x 388 x 393 mm. "
            "IP23. CCT 6000 K. Spigot 28 mm. Source: ARRI M18 product page."
        ),
    },
}


def load_collected_specs() -> dict:
    if not COLLECTED_PATH.exists():
        return {}
    data = json.loads(COLLECTED_PATH.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def apply_verified_specs(product: dict) -> dict:
    row = dict(product)
    code = row.get("product_code") or ""
    collected = load_collected_specs().get(code) or {}
    if collected:
        for key, value in collected.items():
            if key == "source_url" or value in (None, ""):
                continue
            if key.endswith("_url") and (not str(value).startswith("https://") or len(str(value)) > 512):
                continue
            row[key] = value
    spec = VERIFIED_SPECS.get(code)
    if spec:
        row.update(spec)
    return row
