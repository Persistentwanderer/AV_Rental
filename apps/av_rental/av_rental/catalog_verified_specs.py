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
    "LT-ARRI-S60C": {
        "product_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "datasheet_url": "https://www.arri.com/resource/blob/31124/a3ef8cd7d9f50f5dcd314e9e1b2299de/arri-skypanel-s60-c-data-sheet-en-data.pdf",
        "weight_kg": 12.6,
        "weight_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "weight_data_tier": "Verified",
        "dimensions_cm": "82.6 x 56.6 x 13.3",
        "dimensions_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "packed_length_cm": 86.0,
        "packed_width_cm": 47.0,
        "packed_height_cm": 30.0,
        "packed_weight_kg": 21.0,
        "packed_dims_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "packed_dims_unverified": 0,
        "packed_data_tier": "Verified",
        "power_watts": 400.0,
        "power_draw_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "voltage_input": "48 V DC from the SkyPanel power supply",
        "key_specs": (
            "ARRI SkyPanel S60-C manual version. Net weight 12.6 kg, packed 21 kg. "
            "Body incl. pin 826 x 566 x 133 mm. Packed size 860 x 470 x 300 mm. "
            "Maximum power 400 W. Source: ARRI S60-C product page."
        ),
    },
}

S8_PAGE = "https://cookeoptics.com/lens/s8-i-ff/"
for _code, _kg in (
    ("LNS-COOKE-S8I-25", 2.4),
    ("LNS-COOKE-S8I-32", 2.4),
    ("LNS-COOKE-S8I-50", 2.1),
    ("LNS-COOKE-S8I-75", 2.4),
    ("LNS-COOKE-S8I-100", 2.4),
):
    VERIFIED_SPECS[_code] = {
        "product_url": S8_PAGE,
        "weight_kg": _kg,
        "weight_source_url": S8_PAGE,
        "weight_data_tier": "Verified",
    }

S4_PAGE = "https://cookeoptics.com/lens/s4-i-prime/"
for _code, _kg in (
    ("LNS-COOKE-S4I-18", 1.75),
    ("LNS-COOKE-S4I-25", 1.6),
    ("LNS-COOKE-S4I-32", 1.85),
    ("LNS-COOKE-S4I-50", 1.5),
    ("LNS-COOKE-S4I-75", 1.75),
    ("LNS-COOKE-S4I-100", 2.0),
):
    VERIFIED_SPECS[_code] = {
        "product_url": S4_PAGE,
        "weight_kg": _kg,
        "weight_source_url": S4_PAGE,
        "weight_data_tier": "Verified",
    }

ALEXA_265 = "https://www.arri.com/en/cine-systems/cine-cameras/alexa-265"
VERIFIED_SPECS["CAM-ARRI-ALEXA265"] = {
    "product_url": ALEXA_265,
    "weight_kg": 3.3,
    "weight_source_url": ALEXA_265,
    "weight_data_tier": "Verified",
    "dimensions_cm": "19.9 x 16.4 x 14.7",
    "dimensions_source_url": ALEXA_265,
}

SKYPANEL_X = "https://www.arri.com/en/lighting/led-panel-lights/skypanel-x/tech-data"
VERIFIED_SPECS["LT-ARRI-SKYPANELX21"] = {
    "product_url": "https://www.arri.com/en/lighting/led-panel-lights/skypanel-x",
    "datasheet_url": SKYPANEL_X,
    "weight_kg": 15.0,
    "weight_source_url": SKYPANEL_X,
    "weight_data_tier": "Verified",
    "dimensions_cm": "73.8 x 33.9 x 15.4",
    "dimensions_source_url": SKYPANEL_X,
    "power_watts": 800.0,
    "power_draw_source_url": SKYPANEL_X,
}

CP3_PAGE = "https://www.zeiss.com/photonics-and-optics/en/cinematography/lenses/compact-prime-cp-3-lenses.html"
for _code, _kg in (
    ("LNS-ZEISS-CP3-18", 0.86),
    ("LNS-ZEISS-CP3-25", 0.82),
    ("LNS-ZEISS-CP3-35", 0.80),
    ("LNS-ZEISS-CP3-50", 0.77),
    ("LNS-ZEISS-CP3-85", 0.88),
    ("LNS-ZEISS-CP3-100", 1.01),
    ("LNS-ZEISS-CP3-135", 1.15),
):
    VERIFIED_SPECS[_code] = {
        "product_url": CP3_PAGE,
        "weight_kg": _kg,
        "weight_source_url": CP3_PAGE,
        "weight_data_tier": "Verified",
    }

OCON_2575 = "https://www.ocon.com/products/fluid-heads/2575d/"
VERIFIED_SPECS["SUP-OCON-2575D"] = {
    "product_url": OCON_2575,
    "weight_kg": 10.4,
    "weight_source_url": OCON_2575,
    "weight_data_tier": "Verified",
    "dimensions_cm": "21.8 x 31.5 x 21.3",
    "dimensions_source_url": OCON_2575,
}

OCON_1030 = "https://www.ocon.com/wp-content/uploads/2013/05/1030D-Ds-Fluid-Head-English.pdf"
VERIFIED_SPECS["SUP-OCON-1030D"] = {
    "product_url": "https://www.ocon.com/oconnor-ultimate-1030d-1030ds-fluid-heads/",
    "datasheet_url": OCON_1030,
    "weight_kg": 3.9,
    "weight_source_url": OCON_1030,
    "weight_data_tier": "Verified",
    "dimensions_cm": "11.7 x 19.3 x 16.8",
    "dimensions_source_url": OCON_1030,
}

FLOWTECH = "https://www.sachtler.com/en/product/tripod-flowtech-100-ms/"
VERIFIED_SPECS["SUP-SACH-FLOWTECH100"] = {
    "product_url": FLOWTECH,
    "weight_kg": 4.1,
    "weight_source_url": FLOWTECH,
    "weight_data_tier": "Verified",
}

CODEX_DRIVE = "https://codex.online/us/products/compact-drive"
VERIFIED_SPECS["MED-CODEX-2TB"] = {
    "product_url": CODEX_DRIVE,
    "weight_kg": 0.085,
    "weight_source_url": CODEX_DRIVE,
    "weight_data_tier": "Verified",
    "dimensions_cm": "4.5 x 7.7 x 1.0",
    "dimensions_source_url": CODEX_DRIVE,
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
