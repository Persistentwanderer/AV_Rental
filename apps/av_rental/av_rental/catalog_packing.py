"""Packed transport data, handling rules, and pickup load estimates.

Verified packed dimensions and weights stay on the published manufacturer
figures. Every other SKU gets a labelled estimated packed size and weight so
the demo load planner can run end to end.
"""

from __future__ import annotations

from math import ceil

DEFAULT_MARGINS = {
    "floor_margin_pct": 25.0,
    "load_metre_margin_pct": 25.0,
    "weight_margin_pct": 20.0,
    "usable_payload_pct": 80.0,
    "height_clearance_cm": 10.0,
    "near_limit_pct": 15.0,
}

# Published packed figures only. Keys are catalogue SKUs.
VERIFIED_PACKED = {
    "LT-ARRI-M18": {
        "packed_length_cm": 55.5,
        "packed_width_cm": 51.0,
        "packed_height_cm": 53.0,
        "packed_weight_kg": 14.9,
        "packed_dims_source_url": "https://www.arri.com/en/lighting/daylight-tungsten/daylight/m-series/m18",
        "packed_dims_unverified": 0,
        "fragile": 1,
        "stackable": "No",
        "handling_notes": "Arri M18 head: do not stack, fragile. Packed size is the published lamphead case.",
        "packed_data_tier": "Verified",
    },
    "LT-ARRI-S60C": {
        "packed_length_cm": 86.0,
        "packed_width_cm": 47.0,
        "packed_height_cm": 30.0,
        "packed_weight_kg": 21.0,
        "packed_dims_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
        "packed_dims_unverified": 0,
        "fragile": 1,
        "stackable": "Only on top",
        "handling_notes": "SkyPanel S60: do not stack under other gear. Packed size and weight are the published ARRI figures.",
        "packed_data_tier": "Verified",
    },
}

# Estimated packed sizes. These are never copied into the verified packed fields.
SKU_ESTIMATES = {
    "GR-AVG-A2030D": {
        "estimated_packed_length_cm": 134.0,
        "estimated_packed_width_cm": 25.0,
        "estimated_packed_height_cm": 20.0,
        "estimated_packed_weight_kg": 6.2,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Manfrotto publishes 134 cm closed length and 6.2 kg. Width and height are estimated from the Avenger 3-stand trolley case of 128 x 40 x 28 cm, divided across nested stands.",
        "estimated_source_url": "https://www.manfrotto.com/global-en/c-stand-30-with-detachable-base-a2030d/",
    },
    "GR-MAN-087NW": {
        "estimated_packed_length_cm": 181.0,
        "estimated_packed_width_cm": 35.0,
        "estimated_packed_height_cm": 30.0,
        "estimated_packed_weight_kg": 21.7,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Manfrotto publishes 181 cm closed length and 21.7 kg. Folded width and height are a category typical for a wind-up stand bundle.",
        "estimated_source_url": "https://www.manfrotto.com/global-en/steel-wind-up-stand-w-safety-release-cable-087nw/",
    },
}

TYPE_ESTIMATES = {
    "GR-STD-CSTAND": {
        "estimated_packed_length_cm": 134.0,
        "estimated_packed_width_cm": 25.0,
        "estimated_packed_height_cm": 20.0,
        "estimated_packed_weight_kg": 8.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Typical 40 inch C-stand folded to the published 134 cm closed length, nested in a stand case.",
        "estimated_source_url": "https://www.manfrotto.com/global-en/c-stand-30-with-detachable-base-a2030d/",
    },
    "GR-STD-CRANK": {
        "estimated_packed_length_cm": 181.0,
        "estimated_packed_width_cm": 35.0,
        "estimated_packed_height_cm": 30.0,
        "estimated_packed_weight_kg": 22.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Typical wind-up stand using the published Manfrotto 087NW closed length of 181 cm.",
        "estimated_source_url": "https://www.manfrotto.com/global-en/steel-wind-up-stand-w-safety-release-cable-087nw/",
    },
    "GR-STD-LONGJOHN": {
        "estimated_packed_length_cm": 195.0,
        "estimated_packed_width_cm": 70.0,
        "estimated_packed_height_cm": 70.0,
        "estimated_packed_weight_kg": 70.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "UK and Irish grip use 'long john' for a Long John Silver stand: a tall wheeled lighting stand, not a pole. Estimate uses the catalogue closed length and a wheeled-base footprint.",
        "estimated_source_url": "https://www.manfrotto.com/global-en/long-john-silver-stand-with-foam-fill-wheels-b7057ff/",
    },
    "GR-SANDBAG": {
        "estimated_packed_length_cm": 40.0,
        "estimated_packed_width_cm": 22.0,
        "estimated_packed_height_cm": 10.0,
        "estimated_packed_weight_kg": 10.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Kupo publishes empty saddle-bag size 40 x 22 x 10 cm for the medium bag. Filled weight uses the catalogue weight when present.",
        "estimated_source_url": "https://kupogrip.com/",
    },
    "GR-APPLEBOX": {
        "estimated_packed_length_cm": 51.0,
        "estimated_packed_width_cm": 30.5,
        "estimated_packed_height_cm": 20.3,
        "estimated_packed_weight_kg": 4.3,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Matthews publishes full apple box 51 x 30.5 x 20.3 cm and 4.3 kg. A nested set stacks to about 38 cm.",
        "estimated_source_url": "https://www.matthewsgrip.com/",
    },
    "LT-FRESNEL-HMI": {
        "estimated_packed_length_cm": 55.5,
        "estimated_packed_width_cm": 51.0,
        "estimated_packed_height_cm": 53.0,
        "estimated_packed_weight_kg": 18.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Typical 1.2-1.8 kW HMI head in a case, using the published ARRI M18 packed case as the category example.",
        "estimated_source_url": "https://www.arri.com/en/lighting/daylight-tungsten/daylight/m-series/m18",
    },
    "LT-PANEL-2X1": {
        "estimated_packed_length_cm": 86.0,
        "estimated_packed_width_cm": 47.0,
        "estimated_packed_height_cm": 30.0,
        "estimated_packed_weight_kg": 21.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Typical 2x1 LED panel case, using the published ARRI SkyPanel S60 packed size and 21 kg packed weight.",
        "estimated_source_url": "https://www.arri.com/en/lighting/led-spotlights/discontinued/s60-c",
    },
    "PW-CABLE": {
        "estimated_packed_length_cm": 40.0,
        "estimated_packed_width_cm": 40.0,
        "estimated_packed_height_cm": 15.0,
        "estimated_packed_weight_kg": 4.0,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Typical coiled power cable. A 10 m Schuko coil is about 40 x 40 x 15 cm; longer or heavier cables scale from catalogue length and weight.",
        "estimated_source_url": "",
    },
}

CLASS_RANK = {
    "CAR-ESTATE": 1,
    "SMALL-VAN": 2,
    "LWB-SPRINTER": 3,
    "LUTON-35": 4,
    "TRUCK-75": 5,
    "TRUCK-18": 6,
}

# Published closed / transport lengths. Width and height stay blank when unpublished.
VERIFIED_LENGTHS = {
    "GR-AVG-A2030D": {
        "long_item_length_cm": 134.0,
        "packed_dims_source_url": "https://www.manfrotto.com/global-en/c-stand-30-with-detachable-base-a2030d/",
    },
    "GR-MAN-087NW": {
        "long_item_length_cm": 181.0,
        "packed_dims_source_url": "https://www.manfrotto.com/global-en/steel-wind-up-stand-w-safety-release-cable-087nw/",
    },
}

HANDLING_BY_TYPE = {
    "GR-STD-CSTAND": {
        "stackable": "Yes",
        "nests_with_same_item": 1,
        "nesting_factor": 0.35,
        "can_lie_horizontal": 1,
        "handling_notes": "C-stands nest together for transport.",
    },
    "GR-STD-CRANK": {
        "stackable": "Yes",
        "nests_with_same_item": 1,
        "nesting_factor": 0.40,
        "can_lie_horizontal": 1,
        "two_person_lift": 1,
        "handling_notes": "Wind-up stands stack and nest efficiently.",
    },
    "GR-STD-LONGJOHN": {
        "stackable": "No",
        "can_lie_horizontal": 0,
        "must_stay_upright": 1,
        "two_person_lift": 1,
        "handling_notes": "Long-johns: transport upright or flat-bed only.",
    },
    "GR-SANDBAG": {
        "stackable": "Yes",
        "can_lie_horizontal": 1,
        "handling_notes": "Sandbags may be stacked.",
    },
    "LT-FRESNEL-HMI": {
        "stackable": "No",
        "fragile": 1,
        "handling_notes": "HMI heads: do not stack, fragile.",
    },
    "LT-PANEL-2X1": {
        "stackable": "Only on top",
        "fragile": 1,
        "handling_notes": "SkyPanel and similar 2x1 panels: only on top, fragile.",
    },
    "LT-PANEL-1X1": {
        "stackable": "Only on top",
        "fragile": 1,
        "handling_notes": "LED panels: only on top, fragile.",
    },
    "LT-PANEL-4X1": {
        "stackable": "No",
        "fragile": 1,
        "handling_notes": "Large LED panels: do not stack, fragile.",
    },
    "PW-CABLE": {
        "stackable": "Yes",
        "can_lie_horizontal": 1,
        "handling_notes": "Coiled cables and cable drums stack.",
    },
    "GR-APPLEBOX": {
        "stackable": "Yes",
        "handling_notes": "Apple boxes stack on their shared footprint.",
    },
    "GR-BOOM": {
        "stackable": "No",
        "can_lie_horizontal": 0,
        "must_stay_upright": 1,
        "handling_notes": "Long poles and booms: transport upright or flat-bed only.",
    },
}

VEHICLE_CLASSES = (
    {
        "class_code": "CAR-ESTATE",
        "class_name": "Car or estate",
        "internal_length_cm": 184.5,
        "internal_width_cm": 100.3,
        "internal_height_cm": 0.0,
        "payload_kg": 0.0,
        "source_url": "https://www.volkswagen.co.uk/en/new/golf-estate/golf-estate-dimensions.html",
        "specs_unverified": 1,
        "notes": "VW Golf Estate boot length with seats folded and width between arches are published. Boot height and payload are not on that page, so they stay blank.",
    },
    {
        "class_code": "SMALL-VAN",
        "class_name": "Small van",
        "internal_length_cm": 260.2,
        "internal_width_cm": 139.2,
        "internal_height_cm": 142.7,
        "payload_kg": 1327.0,
        "source_url": "https://www.ford.co.uk/vans-and-pickups/transit-custom",
        "specs_unverified": 0,
        "notes": "Ford Transit Custom L1: load length 2602 mm, width between arches 1392 mm, load height about 1427 mm. Payload figure is the published range maximum of 1327 kg.",
    },
    {
        "class_code": "LWB-SPRINTER",
        "class_name": "LWB Sprinter or Transit",
        "internal_length_cm": 441.0,
        "internal_width_cm": 135.0,
        "internal_height_cm": 200.9,
        "payload_kg": 1005.0,
        "source_url": "https://www.mercedes-benz.co.uk/vans/models/sprinter/panel-van/overview.html",
        "specs_unverified": 0,
        "notes": "Mercedes-Benz Sprinter L3 H2 RWD: load floor 4410 mm, height 2009 mm, width between arches 1350 mm. Payload 1005 kg is the published 315 Van L3 H2 figure.",
    },
    {
        "class_code": "LUTON-35",
        "class_name": "Luton 3.5t",
        "internal_length_cm": 408.0,
        "internal_width_cm": 202.5,
        "internal_height_cm": 223.5,
        "payload_kg": 754.0,
        "source_url": "https://www.mercedes-benz.co.uk/vans/models/sprinter/sprinter-luton.html",
        "specs_unverified": 0,
        "notes": "Mercedes-Benz Sprinter Luton published cargo length, width, height, and payload.",
    },
    {
        "class_code": "TRUCK-75",
        "class_name": "7.5t",
        "internal_length_cm": 0.0,
        "internal_width_cm": 0.0,
        "internal_height_cm": 0.0,
        "payload_kg": 0.0,
        "source_url": "https://www.daf.global/-/media/files/document-library/brochures/modelrange-euro-6/lf-euro-6/daf-lf-brochure-my2020-hq-gb.pdf",
        "specs_unverified": 1,
        "notes": "DAF publishes the 7.5 t LF chassis, not one standard box body. Internal size and payload stay blank until the company fleet is measured.",
    },
    {
        "class_code": "TRUCK-18",
        "class_name": "18t",
        "internal_length_cm": 0.0,
        "internal_width_cm": 0.0,
        "internal_height_cm": 0.0,
        "payload_kg": 0.0,
        "source_url": "https://www.mercedes-benz-trucks.com/int/en/events/iaa/all-vehicles/actros-l-130-years-trucks-edition.html",
        "specs_unverified": 1,
        "notes": "Mercedes-Benz publishes the 18 t Actros chassis. Body internals vary by builder, so they stay blank until the company fleet is measured.",
    },
)

LOAD_METRE_WIDTH_M = 2.4


def handling_defaults(product: dict) -> dict:
    item_type = product.get("item_type") or ""
    name = f"{product.get('product_code') or ''} {product.get('product_name') or ''}".upper()
    defaults = {
        "stackable": "Yes",
        "max_stack_height_cm": 0.0,
        "max_stack_weight_kg": 0.0,
        "can_lie_horizontal": 1,
        "must_stay_upright": 0,
        "fragile": 0,
        "nests_with_same_item": 0,
        "nesting_factor": 1.0,
        "long_item_length_cm": 0.0,
        "two_person_lift": 1 if float(product.get("weight_kg") or 0) >= 25 else 0,
        "handling_notes": "",
        "packed_length_cm": 0.0,
        "packed_width_cm": 0.0,
        "packed_height_cm": 0.0,
        "packed_weight_kg": 0.0,
        "packed_dims_source_url": "",
        "packed_dims_unverified": 1,
        "packed_data_tier": "Unknown",
        "estimated_packed_length_cm": 0.0,
        "estimated_packed_width_cm": 0.0,
        "estimated_packed_height_cm": 0.0,
        "estimated_packed_weight_kg": 0.0,
        "estimated_source_type": "",
        "estimated_basis": "",
        "estimated_source_url": "",
    }
    defaults.update(HANDLING_BY_TYPE.get(item_type) or {})
    if "ARRIMAX" in name or "ARRI MAX" in name:
        defaults.update(
            {
                "stackable": "No",
                "fragile": 1,
                "handling_notes": "ArriMax head: do not stack, fragile.",
            }
        )
    code = product.get("product_code") or ""
    if code in VERIFIED_LENGTHS:
        defaults.update(VERIFIED_LENGTHS[code])
        defaults["packed_dims_unverified"] = 1
    if code in VERIFIED_PACKED:
        defaults.update(VERIFIED_PACKED[code])
        defaults["packed_data_tier"] = "Verified"
        defaults["packed_dims_unverified"] = 0
    estimate = dict(TYPE_ESTIMATES.get(item_type) or _fallback_estimate(product))
    estimate.update(SKU_ESTIMATES.get(code) or {})
    if float(product.get("weight_kg") or 0) > 0 and item_type in {"GR-SANDBAG", "PW-CABLE", "GR-APPLEBOX"}:
        estimate["estimated_packed_weight_kg"] = float(product.get("weight_kg") or 0)
    if item_type == "PW-CABLE":
        length_m = float(product.get("cable_length_m") or 0)
        section = float(product.get("conductor_section_mm2") or 0)
        if length_m >= 25 or section >= 16:
            estimate["estimated_packed_length_cm"] = 55.0
            estimate["estimated_packed_width_cm"] = 55.0
            estimate["estimated_packed_height_cm"] = 25.0
            estimate["estimated_basis"] = "Typical coil for a 25 m 16 A cable or heavier. 63 A 25 m coils are estimated larger and heavier from catalogue length and weight."
        if section >= 16 and length_m >= 25:
            estimate["estimated_packed_weight_kg"] = float(product.get("weight_kg") or 12.0)
    defaults.update(estimate)
    if defaults.get("packed_data_tier") != "Verified":
        defaults["packed_data_tier"] = "Estimated"
    if "LONG JOHN" in name or "LONGJOHN" in name or item_type == "GR-STD-LONGJOHN":
        defaults.update(
            {
                "stackable": "No",
                "can_lie_horizontal": 0,
                "must_stay_upright": 1,
                "handling_notes": "Long johns are Long John Silver stands: transport upright or flat-bed only.",
            }
        )
    return defaults


def _fallback_estimate(product: dict) -> dict:
    weight = float(product.get("weight_kg") or 1.0)
    side = 30.0 if weight < 8 else 45.0 if weight < 20 else 60.0
    return {
        "estimated_packed_length_cm": side,
        "estimated_packed_width_cm": side,
        "estimated_packed_height_cm": max(12.0, side * 0.6),
        "estimated_packed_weight_kg": weight,
        "estimated_source_type": "category_typical",
        "estimated_basis": "Category typical case derived from catalogue weight when no item-level packed sheet is published.",
        "estimated_source_url": product.get("product_url") or "",
    }


def apply_packing_fields(product: dict) -> dict:
    row = dict(product)
    defaults = handling_defaults(row)
    for key, value in defaults.items():
        if row.get(key) in (None, ""):
            row[key] = value
    return row


def _num(value) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def normalize_margins(margins: dict | None = None) -> dict:
    merged = dict(DEFAULT_MARGINS)
    for key, value in (margins or {}).items():
        if key in merged and value not in (None, ""):
            merged[key] = _num(value)
    return merged


def _round_estimated_weight_up(value: float) -> float:
    if value <= 0:
        return 0.0
    return ceil(value * 10.0 - 1e-9) / 10.0


def item_load_row(line: dict, product: dict | None = None) -> dict:
    product = apply_packing_fields(product or {})
    qty = _num(line.get("qty") or 1)
    verified = (
        _num(product.get("packed_length_cm")) > 0
        and _num(product.get("packed_width_cm")) > 0
        and _num(product.get("packed_height_cm")) > 0
        and (product.get("packed_data_tier") or "") == "Verified"
    )
    if verified:
        packed_l = _num(product.get("packed_length_cm"))
        packed_w = _num(product.get("packed_width_cm"))
        packed_h = _num(product.get("packed_height_cm"))
        packed_weight = _num(product.get("packed_weight_kg"))
        tier = "Verified"
    else:
        packed_l = _num(product.get("estimated_packed_length_cm"))
        packed_w = _num(product.get("estimated_packed_width_cm"))
        packed_h = _num(product.get("estimated_packed_height_cm"))
        packed_weight = _num(product.get("estimated_packed_weight_kg"))
        tier = "Estimated" if packed_l and packed_w and packed_h else "Unknown"
    catalogue_weight = _num(product.get("weight_kg") or line.get("unit_weight_kg"))
    weight_tier = product.get("weight_data_tier") or ""
    raw_weight = 0.0
    if tier == "Verified" and packed_weight > 0:
        weight_each = packed_weight
        raw_weight = weight_each
        weight_label = "verified"
        weight_known = True
    elif weight_tier == "Verified" and catalogue_weight > 0:
        weight_each = catalogue_weight
        raw_weight = weight_each
        weight_label = "verified"
        weight_known = True
    elif weight_tier == "Calculated" and _num(product.get("calculated_weight_kg")) > 0:
        weight_each = _num(product.get("calculated_weight_kg"))
        raw_weight = weight_each
        weight_label = "calculated"
        weight_known = True
    else:
        weight_each = packed_weight or catalogue_weight
        raw_weight = weight_each
        if weight_each:
            weight_each = _round_estimated_weight_up(weight_each)
        weight_label = "estimated" if weight_each else "unknown"
        weight_known = False
    dims_known = packed_l > 0 and packed_w > 0 and packed_h > 0
    long_len = _num(product.get("long_item_length_cm")) or packed_l
    return {
        "item_code": line.get("item_code") or product.get("product_code") or "",
        "item_name": line.get("item_name") or product.get("product_name") or "",
        "qty": qty,
        "image": product.get("image") or "",
        "photo_status": product.get("photo_status") or "",
        "packed_length_cm": packed_l,
        "packed_width_cm": packed_w,
        "packed_height_cm": packed_h,
        "packed_weight_kg": packed_weight,
        "weight_kg": weight_each,
        "raw_weight_kg": raw_weight if weight_label == "estimated" else weight_each,
        "weight_is_packed": int(weight_known),
        "dims_known": int(dims_known),
        "packed_dims_unverified": int(product.get("packed_dims_unverified") or (0 if dims_known else 1)),
        "stackable": product.get("stackable") or "Yes",
        "max_stack_height_cm": _num(product.get("max_stack_height_cm")),
        "max_stack_weight_kg": _num(product.get("max_stack_weight_kg")),
        "can_lie_horizontal": int(product.get("can_lie_horizontal") if product.get("can_lie_horizontal") is not None else 1),
        "must_stay_upright": int(product.get("must_stay_upright") or 0),
        "fragile": int(product.get("fragile") or 0),
        "nests_with_same_item": int(product.get("nests_with_same_item") or 0),
        "nesting_factor": _num(product.get("nesting_factor") or 1) or 1.0,
        "long_item_length_cm": long_len,
        "two_person_lift": int(product.get("two_person_lift") or 0),
        "handling_notes": product.get("handling_notes") or "",
        "packed_dims_source_url": product.get("packed_dims_source_url") or "",
        "packed_data_tier": tier,
        "weight_data_tier": weight_label.title() if weight_label != "unknown" else "Unknown",
        "size_label": "verified" if tier == "Verified" else "estimated" if tier == "Estimated" else "unknown",
        "weight_label": weight_label,
        "weight_formula": product.get("weight_formula") or "",
        "estimated_basis": product.get("estimated_basis") or "",
        "estimated_source_type": product.get("estimated_source_type") or "",
    }


def _unit_footprint_m2(row: dict) -> float | None:
    if row["dims_known"]:
        length = row["packed_length_cm"]
        width = row["packed_width_cm"]
        if row["must_stay_upright"] or not row["can_lie_horizontal"]:
            # Standing transport uses the published packed footprint; height becomes the long side when known.
            return (length / 100.0) * (width / 100.0)
        return (length / 100.0) * (width / 100.0)
    return None


def estimate_load(
    rows: list[dict],
    vehicles: list[dict] | None = None,
    override_class: str = "",
    margins: dict | None = None,
) -> dict:
    """Explainable packing heuristic for a pickup."""
    vehicles = list(vehicles or VEHICLE_CLASSES)
    total_weight = 0.0
    total_volume = 0.0
    footprint = 0.0
    max_height = 0.0
    unknown_dims = []
    unknown_weights = []
    notes = []
    assumptions = [
        "Non-stackable and fragile items keep their full packed footprint and are planned on top or alone.",
        "Nesting items share footprint: first unit takes full footprint, each extra unit adds nesting_factor of that footprint.",
        "Stackable items share one footprint per stack. Stack count uses packed height and max stack height when both are known.",
        "Upright-only items need standing floor space and their transport length as height.",
        f"Load-metres = floor footprint m² / {LOAD_METRE_WIDTH_M:g} m, the usual trailer-width conversion.",
        "Verified packed sizes are used when published. Otherwise the labelled estimated packed size is used.",
        "A vehicle dimension that is unpublished is skipped only for that check, and the assumption is shown.",
    ]
    verified_qty = 0.0
    calculated_qty = 0.0
    estimated_qty = 0.0
    verified_weight = 0.0
    calculated_weight = 0.0
    estimated_weight = 0.0

    for row in rows:
        qty = _num(row.get("qty") or 0)
        if qty <= 0:
            continue
        weight_each = _num(row.get("weight_kg"))
        total_weight += weight_each * qty
        weight_tier = row.get("weight_data_tier") or row.get("packed_data_tier") or ""
        if weight_tier == "Verified" or (row.get("packed_data_tier") or "") == "Verified":
            verified_qty += qty
            verified_weight += weight_each * qty
        elif weight_tier == "Calculated":
            calculated_qty += qty
            calculated_weight += weight_each * qty
        else:
            estimated_qty += qty
            estimated_weight += weight_each * qty
        if not int(row.get("weight_is_packed") or 0):
            unknown_weights.append(row.get("item_code") or "")
        if row.get("handling_notes"):
            notes.append(f"{row.get('item_name') or row.get('item_code')}: {row['handling_notes']}")
        if row.get("fragile"):
            notes.append(f"{row.get('item_name') or row.get('item_code')}: fragile, do not stack.")
        if row.get("must_stay_upright") or not int(row.get("can_lie_horizontal") if row.get("can_lie_horizontal") is not None else 1):
            notes.append(f"{row.get('item_name') or row.get('item_code')}: keep upright or use a flat-bed.")
        unit_fp = _unit_footprint_m2(row)
        if unit_fp is None:
            unknown_dims.append(row.get("item_code") or "")
            if row.get("must_stay_upright") and _num(row.get("long_item_length_cm")):
                max_height = max(max_height, _num(row.get("long_item_length_cm")))
            continue
        unit_vol = (row["packed_length_cm"] * row["packed_width_cm"] * row["packed_height_cm"]) / 1_000_000.0
        total_volume += unit_vol * qty
        stackable = (row.get("stackable") or "Yes") == "Yes" and not row.get("fragile")
        if row.get("nests_with_same_item") and qty > 1:
            footprint += unit_fp * (1.0 + (qty - 1.0) * (_num(row.get("nesting_factor")) or 1.0))
            max_height = max(max_height, row["packed_height_cm"])
        elif stackable and qty > 1 and row["packed_height_cm"] > 0:
            max_stack_h = _num(row.get("max_stack_height_cm")) or row["packed_height_cm"] * qty
            per_stack = max(1, int(max_stack_h // row["packed_height_cm"]))
            stacks = ceil(qty / per_stack)
            footprint += unit_fp * stacks
            max_height = max(max_height, row["packed_height_cm"] * min(per_stack, qty))
        else:
            footprint += unit_fp * qty
            height = row["packed_height_cm"]
            if row.get("must_stay_upright") and _num(row.get("long_item_length_cm")):
                height = max(height, _num(row.get("long_item_length_cm")))
            max_height = max(max_height, height)

    load_metres = footprint / LOAD_METRE_WIDTH_M if footprint else 0.0
    total_qty = verified_qty + calculated_qty + estimated_qty
    margins = normalize_margins(margins)
    raw_weight = sum(_num(row.get("raw_weight_kg") or row.get("weight_kg")) * _num(row.get("qty") or 0) for row in rows)
    max_length = 0.0
    for row in rows:
        if _num(row.get("qty") or 0) <= 0:
            continue
        max_length = max(max_length, _num(row.get("packed_length_cm")), _num(row.get("long_item_length_cm")))
    adjusted_weight = total_weight * (1.0 + margins["weight_margin_pct"] / 100.0)
    adjusted_floor = footprint * (1.0 + margins["floor_margin_pct"] / 100.0)
    adjusted_metres = load_metres * (1.0 + margins["load_metre_margin_pct"] / 100.0)
    adjusted_volume = total_volume * (1.0 + margins["floor_margin_pct"] / 100.0)
    recommendation = recommend_vehicle(
        {
            "total_weight_kg": total_weight,
            "raw_weight_kg": raw_weight,
            "adjusted_weight_kg": adjusted_weight,
            "floor_m2": footprint,
            "adjusted_floor_m2": adjusted_floor,
            "load_metres": load_metres,
            "adjusted_load_metres": adjusted_metres,
            "total_packed_volume_m3": total_volume,
            "adjusted_volume_m3": adjusted_volume,
            "max_height_cm": max_height,
            "max_length_cm": max_length,
            "margins": margins,
            "unknown_dims": unknown_dims,
            "verified_qty": verified_qty,
            "calculated_qty": calculated_qty,
            "estimated_qty": estimated_qty,
            "verified_weight_kg": verified_weight,
            "calculated_weight_kg": calculated_weight,
            "estimated_weight_kg": estimated_weight,
            "estimated_share": (estimated_qty / total_qty) if total_qty else 0.0,
            "calculated_share": (calculated_qty / total_qty) if total_qty else 0.0,
        },
        vehicles,
        override_class=override_class,
    )
    return {
        "total_weight_kg": round(total_weight, 2),
        "raw_weight_kg": round(raw_weight, 2),
        "adjusted_weight_kg": round(adjusted_weight, 2),
        "total_packed_volume_m3": round(total_volume, 4),
        "adjusted_volume_m3": round(adjusted_volume, 4),
        "floor_m2": round(footprint, 3),
        "adjusted_floor_m2": round(adjusted_floor, 3),
        "load_metres": round(load_metres, 3),
        "adjusted_load_metres": round(adjusted_metres, 3),
        "max_height_cm": round(max_height, 1),
        "max_length_cm": round(max_length, 1),
        "margins": margins,
        "unknown_packed_dims": [code for code in unknown_dims if code],
        "weights_not_packed": [code for code in unknown_weights if code],
        "verified_qty": verified_qty,
        "calculated_qty": calculated_qty,
        "estimated_qty": estimated_qty,
        "verified_weight_kg": round(verified_weight, 2),
        "calculated_weight_kg": round(calculated_weight, 2),
        "estimated_weight_kg": round(estimated_weight, 2),
        "estimated_share": round((estimated_qty / total_qty) if total_qty else 0.0, 3),
        "calculated_share": round((calculated_qty / total_qty) if total_qty else 0.0, 3),
        "handling_notes": notes,
        "assumptions": assumptions,
        "recommendation": recommendation,
        "items": rows,
    }


def recommend_vehicle(load: dict, vehicles: list[dict], override_class: str = "") -> dict:
    margins = normalize_margins(load.get("margins"))
    usable = []
    warnings = []
    assumptions = []
    adjusted_weight = _num(load.get("adjusted_weight_kg") or load.get("total_weight_kg"))
    adjusted_floor = _num(load.get("adjusted_floor_m2") or load.get("floor_m2"))
    adjusted_metres = _num(load.get("adjusted_load_metres") or load.get("load_metres"))
    adjusted_volume = _num(load.get("adjusted_volume_m3") or load.get("total_packed_volume_m3"))
    for vehicle in vehicles:
        length = _num(vehicle.get("internal_length_cm"))
        width = _num(vehicle.get("internal_width_cm"))
        height = _num(vehicle.get("internal_height_cm"))
        payload = _num(vehicle.get("payload_kg"))
        reduction = _num(vehicle.get("length_reduction_cm"))
        usable_length = max(0.0, length - reduction) if length else 0.0
        usable_height = max(0.0, height - margins["height_clearance_cm"]) if height else 0.0
        usable_payload = payload * (margins["usable_payload_pct"] / 100.0) if payload else 0.0
        floor = (usable_length / 100.0) * (width / 100.0) if usable_length and width else 0.0
        usable_metres = floor / LOAD_METRE_WIDTH_M if floor else 0.0
        usable_m3 = (usable_length * width * usable_height) / 1_000_000.0 if usable_length and width and usable_height else 0.0
        margin_capacity_m3 = usable_m3 / (1.0 + margins["floor_margin_pct"] / 100.0) if usable_m3 else 0.0
        reasons = []
        unchecked = []
        utilisations = []
        if not length:
            unchecked.append("length")
        if not width:
            unchecked.append("width")
        if reduction:
            assumptions.append(
                f"{vehicle.get('class_name')}: usable length reduced by {reduction:g} cm for wheel arches or bulkhead."
            )
        elif length:
            assumptions.append(
                f"{vehicle.get('class_name')}: no published wheel-arch or bulkhead length reduction, so usable length stays the published internal length."
            )
        if not height:
            unchecked.append("height")
        elif load["max_height_cm"] > usable_height:
            reasons.append(
                f"usable height {usable_height:g} cm is below {load['max_height_cm']:g} cm"
            )
        elif usable_height:
            utilisations.append(load["max_height_cm"] / usable_height)
        if not payload:
            unchecked.append("payload")
        elif adjusted_weight > usable_payload:
            reasons.append(
                f"usable payload {usable_payload:g} kg is below margin-adjusted {adjusted_weight:g} kg"
            )
        elif usable_payload:
            utilisations.append(adjusted_weight / usable_payload)
        if usable_length and load.get("max_length_cm") and load["max_length_cm"] > usable_length:
            reasons.append(
                f"usable length {usable_length:g} cm is below {load['max_length_cm']:g} cm"
            )
        elif usable_length and load.get("max_length_cm"):
            utilisations.append(load["max_length_cm"] / usable_length)
        if floor and adjusted_floor > floor:
            reasons.append(f"usable floor {floor:.2f} m² is below margin-adjusted {adjusted_floor:.2f} m²")
        elif floor:
            utilisations.append(adjusted_floor / floor)
        if usable_metres and adjusted_metres > usable_metres:
            reasons.append(
                f"usable load-metres {usable_metres:.2f} are below margin-adjusted {adjusted_metres:.2f}"
            )
        elif usable_metres:
            utilisations.append(adjusted_metres / usable_metres)
        if usable_m3 and adjusted_volume > usable_m3:
            reasons.append(f"usable volume {usable_m3:.3f} m³ is below margin-adjusted {adjusted_volume:.3f} m³")
        elif usable_m3:
            utilisations.append(adjusted_volume / usable_m3)
        if unchecked:
            assumptions.append(
                f"{vehicle.get('class_name')}: {', '.join(unchecked)} unpublished, so that check was skipped."
            )
        peak = max(utilisations) if utilisations else 0.0
        fits = not reasons and not unchecked
        usable.append(
            {
                **vehicle,
                "fits": fits,
                "reject_reasons": reasons,
                "unchecked_dimensions": unchecked,
                "floor_m2": round(floor, 3),
                "usable_length_cm": round(usable_length, 1),
                "usable_height_cm": round(usable_height, 1),
                "usable_payload_kg": round(usable_payload, 1),
                "usable_m3": round(usable_m3, 3),
                "margin_adjusted_capacity_m3": round(margin_capacity_m3, 3),
                "peak_utilisation": round(peak, 3),
                "class_rank": CLASS_RANK.get(vehicle.get("class_code") or "", 99),
            }
        )
        if reasons:
            warnings.append(f"{vehicle.get('class_name')}: {'; '.join(reasons)}")
        if unchecked:
            warnings.append(f"{vehicle.get('class_name')}: skipped unpublished {', '.join(unchecked)}")
    chosen = None
    stepped_up = False
    if override_class:
        chosen = next((row for row in usable if row.get("class_code") == override_class), None)
    if chosen is None:
        fitting = [row for row in usable if row["fits"]]
        fitting.sort(key=lambda row: (row.get("class_rank") or 99, _num(row.get("internal_length_cm"))))
        chosen = fitting[0] if fitting else None
        near = 1.0 - (margins["near_limit_pct"] / 100.0)
        if chosen and chosen.get("peak_utilisation", 0) >= near:
            larger = [row for row in fitting if (row.get("class_rank") or 99) > (chosen.get("class_rank") or 99)]
            if larger:
                chosen = larger[0]
                stepped_up = True
    if chosen:
        bring = (
            f"{chosen['class_name']} or larger: needs ≥ {adjusted_volume:.3f} m³, "
            f"≥ {adjusted_weight:g} kg usable payload."
        )
    else:
        bring = "No seeded vehicle class fits the margin-adjusted load. Check the company fleet."
    if stepped_up:
        bring += " Stepped up because the smaller class was within the near-limit margin."
    bring += (
        f" Raw load: { _num(load.get('raw_weight_kg') or load.get('total_weight_kg')):g} kg, "
        f"{_num(load.get('floor_m2')):.3f} m², {_num(load.get('load_metres')):.3f} load-metres, "
        f"{_num(load.get('max_height_cm')):g} cm high. "
        f"Margins: floor +{margins['floor_margin_pct']:g}%, load-metres +{margins['load_metre_margin_pct']:g}%, "
        f"weight +{margins['weight_margin_pct']:g}%, usable payload {margins['usable_payload_pct']:g}%, "
        f"height clearance {margins['height_clearance_cm']:g} cm, step up within {margins['near_limit_pct']:g}% of a limit. "
        f"Margin-adjusted load: {adjusted_volume:.3f} m³, {adjusted_weight:g} kg, {adjusted_floor:.3f} m², {adjusted_metres:.3f} load-metres."
    )
    total_share_qty = float(load.get("verified_qty") or 0) + float(load.get("calculated_qty") or 0) + float(load.get("estimated_qty") or 0)
    verified_share = (float(load.get("verified_qty") or 0) / total_share_qty) if total_share_qty else 0.0
    calculated_share = float(load.get("calculated_share") or 0)
    estimated_share = float(load.get("estimated_share") or 0)
    bring += (
        f" Load data: {verified_share:.0%} verified, {calculated_share:.0%} calculated, {estimated_share:.0%} estimated."
    )
    if assumptions:
        bring += " " + " ".join(dict.fromkeys(assumptions))
    return {
        "bring_at_least": bring,
        "vehicle": chosen,
        "override_class": override_class or "",
        "warnings": warnings,
        "assumptions": assumptions,
        "classes": usable,
        "class_rating": bring.split(". ")[0] if chosen else bring,
        "adjusted_volume_m3": round(adjusted_volume, 3),
        "adjusted_weight_kg": round(adjusted_weight, 2),
    }


def _windows_overlap(start_a, end_a, start_b, end_b) -> bool:
    if not start_a or not end_a or not start_b or not end_b:
        return False
    return str(start_a) < str(end_b) and str(start_b) < str(end_a)


def suggest_fleet_vehicles(
    load: dict,
    fleet: list[dict],
    bookings: list[dict],
    window_start,
    window_end,
    current_project: str = "",
) -> dict:
    """Staff-only pick of the smallest free fleet vehicle that fits the margin-adjusted load."""
    margins = normalize_margins(load.get("margins"))
    classes = {row.get("class_code"): row for row in recommend_vehicle(load, list(VEHICLE_CLASSES))["classes"]}
    candidates = []
    for vehicle in fleet:
        if int(vehicle.get("disabled") or 0):
            continue
        plate = vehicle.get("plate") or vehicle.get("name") or ""
        klass = classes.get(vehicle.get("vehicle_class") or "") or {}
        length = _num(vehicle.get("internal_length_cm")) or _num(klass.get("internal_length_cm"))
        width = _num(vehicle.get("internal_width_cm")) or _num(klass.get("internal_width_cm"))
        height = _num(vehicle.get("internal_height_cm")) or _num(klass.get("internal_height_cm"))
        payload = _num(vehicle.get("max_payload_kg")) or _num(klass.get("payload_kg"))
        probe = recommend_vehicle(
            load,
            [
                {
                    "class_code": vehicle.get("vehicle_class") or plate,
                    "class_name": vehicle.get("vehicle_name") or plate,
                    "internal_length_cm": length,
                    "internal_width_cm": width,
                    "internal_height_cm": height,
                    "payload_kg": payload,
                    "length_reduction_cm": vehicle.get("length_reduction_cm") or klass.get("length_reduction_cm") or 0,
                }
            ],
        )
        fitted = probe["classes"][0]
        busy = any(
            (booking.get("fleet_vehicle") or "") == plate
            and (booking.get("rental_project") or "") != current_project
            and _windows_overlap(window_start, window_end, booking.get("start"), booking.get("end"))
            for booking in bookings
        )
        candidates.append(
            {
                "plate": plate,
                "vehicle_name": vehicle.get("vehicle_name") or plate,
                "fits": bool(fitted.get("fits")),
                "free": not busy,
                "usable_m3": fitted.get("usable_m3") or 0,
                "usable_payload_kg": fitted.get("usable_payload_kg") or 0,
                "reject_reasons": fitted.get("reject_reasons") or [],
            }
        )
    fitting_free = [row for row in candidates if row["fits"] and row["free"]]
    fitting_free.sort(key=lambda row: (row["usable_m3"] or 9999, row["usable_payload_kg"] or 9999))
    alternatives = fitting_free[1:3]
    if fitting_free:
        chosen = fitting_free[0]
        summary = (
            f"Fleet suggestion: {chosen['vehicle_name']} ({chosen['plate']}), "
            f"{chosen['usable_m3']:g} m³ usable, {chosen['usable_payload_kg']:g} kg usable payload."
        )
        return {"summary": summary, "vehicle": chosen, "alternatives": alternatives, "pair": [], "external_hire": False}
    fitting = [row for row in candidates if row["fits"]]
    if fitting and not fitting_free:
        reason = "No fitting fleet vehicle is free on the dispatch and return dates."
    elif candidates:
        reason = "No fleet vehicle fits the margin-adjusted load."
    else:
        reason = "No fleet vehicles are recorded."
    pair = []
    free_rows = [row for row in candidates if row["free"]]
    need_m3 = _num(load.get("adjusted_volume_m3"))
    need_kg = _num(load.get("adjusted_weight_kg"))
    for i, left in enumerate(free_rows):
        for right in free_rows[i + 1 :]:
            if (left["usable_m3"] + right["usable_m3"] >= need_m3) and (
                left["usable_payload_kg"] + right["usable_payload_kg"] >= need_kg
            ):
                pair = [left, right]
                break
        if pair:
            break
    if pair:
        summary = (
            f"{reason} Suggest two vehicles: {pair[0]['vehicle_name']} and {pair[1]['vehicle_name']}, "
            "or an external hire."
        )
    else:
        summary = f"{reason} Suggest an external hire."
    return {"summary": summary, "vehicle": None, "alternatives": [], "pair": pair, "external_hire": True}


def pickup_access_allowed(
    *,
    session_user: str,
    session_email: str,
    token: str,
    project_token: str,
    customer_email: str,
    staff: bool,
) -> bool:
    """Customer pickup needs a matching login and token. Staff may open the job without a token."""
    if staff and session_user and session_user != "Guest":
        return True
    email = (session_email or "").strip().lower()
    expected = (customer_email or "").strip().lower()
    return bool(
        session_user
        and session_user != "Guest"
        and token
        and project_token
        and token == project_token
        and email
        and email == expected
    )
