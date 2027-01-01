"""Packed transport data, handling rules, and pickup load estimates.

Packed dimensions and weights are filled only from published manufacturer
sheets. Handling defaults are operational rules and stay editable per product.
"""

from __future__ import annotations

from math import ceil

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
    },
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
    return defaults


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


def item_load_row(line: dict, product: dict | None = None) -> dict:
    product = apply_packing_fields(product or {})
    qty = _num(line.get("qty") or 1)
    packed_l = _num(product.get("packed_length_cm"))
    packed_w = _num(product.get("packed_width_cm"))
    packed_h = _num(product.get("packed_height_cm"))
    packed_weight = _num(product.get("packed_weight_kg"))
    catalogue_weight = _num(product.get("weight_kg") or line.get("unit_weight_kg"))
    weight_each = packed_weight or catalogue_weight
    weight_known = packed_weight > 0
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


def estimate_load(rows: list[dict], vehicles: list[dict] | None = None, override_class: str = "") -> dict:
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
        "Missing packed sizes are left out of volume and footprint and listed as unknown. They are never guessed.",
    ]

    for row in rows:
        qty = _num(row.get("qty") or 0)
        if qty <= 0:
            continue
        weight_each = _num(row.get("weight_kg"))
        total_weight += weight_each * qty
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
    recommendation = recommend_vehicle(
        {
            "total_weight_kg": total_weight,
            "floor_m2": footprint,
            "max_height_cm": max_height,
            "unknown_dims": unknown_dims,
        },
        vehicles,
        override_class=override_class,
    )
    return {
        "total_weight_kg": round(total_weight, 2),
        "total_packed_volume_m3": round(total_volume, 4),
        "floor_m2": round(footprint, 3),
        "load_metres": round(load_metres, 3),
        "max_height_cm": round(max_height, 1),
        "unknown_packed_dims": [code for code in unknown_dims if code],
        "weights_not_packed": [code for code in unknown_weights if code],
        "handling_notes": notes,
        "assumptions": assumptions,
        "recommendation": recommendation,
        "items": rows,
    }


def recommend_vehicle(load: dict, vehicles: list[dict], override_class: str = "") -> dict:
    usable = []
    warnings = []
    for vehicle in vehicles:
        length = _num(vehicle.get("internal_length_cm"))
        width = _num(vehicle.get("internal_width_cm"))
        height = _num(vehicle.get("internal_height_cm"))
        payload = _num(vehicle.get("payload_kg"))
        floor = (length / 100.0) * (width / 100.0) if length and width else 0.0
        reasons = []
        if int(vehicle.get("specs_unverified") or 0) and not (length and width and height and payload):
            reasons.append("internal size or payload is not published")
        if payload and load["total_weight_kg"] > payload:
            reasons.append(f"payload {payload:g} kg is below {load['total_weight_kg']:g} kg")
        if height and load["max_height_cm"] > height:
            reasons.append(f"internal height {height:g} cm is below {load['max_height_cm']:g} cm")
        if floor and load["floor_m2"] > floor:
            reasons.append(f"floor {floor:.2f} m² is below {load['floor_m2']:.2f} m²")
        fits = not reasons and bool(length and width and height and payload)
        usable.append({**vehicle, "fits": fits, "reject_reasons": reasons, "floor_m2": round(floor, 3)})
        if reasons:
            warnings.append(f"{vehicle.get('class_name')}: {'; '.join(reasons)}")
    chosen = None
    if override_class:
        chosen = next((row for row in usable if row.get("class_code") == override_class), None)
    if chosen is None:
        fitting = [row for row in usable if row["fits"]]
        fitting.sort(key=lambda row: (_num(row.get("payload_kg")), _num(row.get("internal_length_cm"))))
        chosen = fitting[0] if fitting else None
    bring = f"Bring at least a {chosen['class_name']}." if chosen else "No seeded vehicle class fits the known load. Check the company fleet."
    if load.get("unknown_dims"):
        bring += " Some packed sizes are unknown, so the recommendation uses only published sizes."
    return {
        "bring_at_least": bring,
        "vehicle": chosen,
        "override_class": override_class or "",
        "warnings": warnings,
        "classes": usable,
    }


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
