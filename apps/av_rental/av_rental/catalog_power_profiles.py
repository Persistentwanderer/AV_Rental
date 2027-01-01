"""Power-standard profiles, load bands, and generator grounding checks.

Pure Python. Settings and the catalogue seed both use these defaults.
Thresholds are editable; the values below are the first-install defaults.
"""

from __future__ import annotations

from av_rental.catalog_connectors import connector_label

# France/EU first-install default. Domestic ceiling is the owner's ~2.3 kW band.
DEFAULT_PROFILE = "France/EU"

PROFILES = {
    "France/EU": {
        "voltage": 230,
        "domestic": "SCHUKO",
        "domestic_alt": "CEE75",
        "band_16": "CEE16-3P-230-6H",
        "band_32": "CEE32-5P-400-6H",
        "band_63": "CEE63-5P-400-6H",
        "long_run_32": "MAR-DSN3-32-5P",
        "long_run_63": "MAR-DSN6-63-5P",
        "cable_16": "PW-CBL-P17-16-1P-25M",
        "cable_domestic": "PW-CBL-SCHUKO-25M",
        "cable_32": "PW-CBL-P17-32-3P-25M",
        "cable_63": "PW-CBL-P17-63-3P-25M",
        "cable_long_32": "PW-CBL-MAR-DSN3-25M",
        "cable_long_63": "PW-CBL-MAR-DSN6-25M",
    },
    "Ireland/UK": {
        "voltage": 230,
        "domestic": "BS1363",
        "domestic_alt": "BS546-15",
        "band_16": "CEE16-3P-230-6H",
        "band_32": "CEE32-5P-400-6H",
        "band_63": "CEE63-5P-400-6H",
        "long_run_32": "CEE32-5P-400-6H",
        "long_run_63": "CEE63-5P-400-6H",
        "cable_16": "PW-CBL-P17-16-1P-25M",
        "cable_domestic": "PW-CBL-BS1363-25M",
        "cable_32": "PW-CBL-P17-32-3P-25M",
        "cable_63": "PW-CBL-P17-63-3P-25M",
        "cable_long_32": "PW-CBL-P17-32-3P-25M",
        "cable_long_63": "PW-CBL-P17-63-3P-25M",
    },
    "US": {
        "voltage": 120,
        "domestic": "NEMA-5-20",
        "domestic_alt": "NEMA-5-20",
        "band_16": "BATES20",
        "band_32": "BATES20",
        "band_63": "CAM16-SET",
        "long_run_32": "BATES20",
        "long_run_63": "CAM16-SET",
        "cable_16": "PW-CBL-BATES20-25M",
        "cable_domestic": "PW-CBL-NEMA520-25M",
        "cable_32": "PW-CBL-BATES20-25M",
        "cable_63": "PW-CBL-CAMLOK-25M",
        "cable_long_32": "PW-CBL-BATES20-25M",
        "cable_long_63": "PW-CBL-CAMLOK-25M",
    },
}

DEFAULT_BANDS = {
    "domestic_max_watts": 2300.0,
    "band_16_max_watts": 3680.0,
    "band_32_max_watts": 7360.0,
}

# Portable inverter generators whose manuals require a ground terminal connection
# and, where stated, say the system ground is not bonded to the AC neutral.
GROUNDING_GENERATORS = {
    "PW-HND-EU22I": {
        "manual_url": "https://www.honda.co.jp/ownersmanual/pdf/power/generator/36Z4460A_web.pdf",
        "note": "EU22i manual: ground the terminal when the appliance is grounded; system ground is not connected to the AC neutral.",
    },
    "PW-HND-EU30IS": {
        "manual_url": "https://cf.hondappsv.com/files/OM/OM001312PHL/3QZS9603_web.pdf",
        "note": "EU30is manual: ground the terminal when the connected appliance is grounded, using copper wire of the same or larger diameter than the appliance cord.",
    },
    "PW-HND-EU70IS": {
        "manual_url": "https://www.honda.co.jp/ownersmanual/pdf/power/generator/36Z376051_web.pdf",
        "note": "EU70is manual: ground the terminal when the appliance is grounded; system ground is not connected to the AC neutral.",
    },
    "CAT-HND-EU2200I": {
        "manual_url": "https://powerequipment.honda.com/generators/models/eu2200i",
        "note": "Portable Honda inverter. Ground the frame terminal when the connected equipment is grounded.",
    },
    "CAT-HND-EU3200I": {
        "manual_url": "https://powerequipment.honda.com/generators/models/eu3200i",
        "note": "Portable Honda inverter. Ground the frame terminal when the connected equipment is grounded.",
    },
    "CAT-HND-EU7000IS": {
        "manual_url": "https://powerequipment.honda.com/generators/models/eu7000is",
        "note": "Portable Honda inverter. Ground the frame terminal when the connected equipment is grounded.",
    },
}

GROUNDING_KIT = ("PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP")

M18_DATASHEET = "https://www.arri.com/resource/blob/31486/159a5bdb453bde6aa20d8cdb132e196e/arri-m-series-m18-data-sheet-en-data.pdf"


def profile_or_default(name: str | None) -> dict:
    return PROFILES.get((name or "").strip() or DEFAULT_PROFILE, PROFILES[DEFAULT_PROFILE])


def connector_for_watts(
    watts: float,
    profile_name: str = DEFAULT_PROFILE,
    long_run: bool = False,
    bands: dict | None = None,
    domestic_connector: str = "",
) -> str:
    """Return the default connector code for a published load."""
    profile = profile_or_default(profile_name)
    limits = dict(DEFAULT_BANDS)
    if bands:
        limits.update({k: float(bands[k]) for k in DEFAULT_BANDS if bands.get(k) not in (None, "")})
    load = float(watts or 0)
    if load <= 0:
        return ""
    if load <= limits["domestic_max_watts"]:
        code = domestic_connector or profile["domestic"]
    elif load <= limits["band_16_max_watts"]:
        code = profile["band_16"]
    elif load <= limits["band_32_max_watts"]:
        code = profile["long_run_32"] if long_run else profile["band_32"]
    else:
        code = profile["long_run_63"] if long_run else profile["band_63"]
    return code


def feeder_for_watts(
    watts: float,
    profile_name: str = DEFAULT_PROFILE,
    long_run: bool = False,
    bands: dict | None = None,
) -> str:
    profile = profile_or_default(profile_name)
    limits = dict(DEFAULT_BANDS)
    if bands:
        limits.update({k: float(bands[k]) for k in DEFAULT_BANDS if bands.get(k) not in (None, "")})
    load = float(watts or 0)
    if load <= 0:
        return ""
    if load <= limits["domestic_max_watts"]:
        return profile["cable_domestic"]
    if load <= limits["band_16_max_watts"]:
        return profile["cable_16"]
    if load <= limits["band_32_max_watts"]:
        return profile["cable_long_32"] if long_run else profile["cable_32"]
    return profile["cable_long_63"] if long_run else profile["cable_63"]


def apply_fixture_power_defaults(product: dict, category: str = "") -> dict:
    """Fill derived inlet, feeder, and calculated currents for lighting fixtures."""
    row = dict(product)
    if category != "Lighting" and not str(row.get("item_type") or "").startswith("LT-"):
        return row
    watts = float(row.get("power_watts") or 0)
    if watts <= 0:
        return row
    row.setdefault("current_230v_a", round(watts / 230.0, 2))
    row.setdefault("current_120v_a", round(watts / 120.0, 2))
    if not (row.get("power_draw_source_url") or "").strip():
        url = (row.get("product_url") or "").strip()
        if url.startswith("https://"):
            row["power_draw_source_url"] = url
    if row.get("product_code") == "LT-ARRI-M18":
        # ARRI datasheet: less than 13 A at 230 V and less than 20 A at 120 V.
        row["current_230v_a"] = 13.0
        row["current_120v_a"] = 20.0
        row["power_draw_source_url"] = M18_DATASHEET
        row["power_watts"] = 1800.0
    override = (row.get("inlet_connector_override") or "").strip()
    derived = connector_label(connector_for_watts(watts, DEFAULT_PROFILE))
    row["default_inlet_connector"] = derived
    row["default_feeder_cable"] = feeder_for_watts(watts, DEFAULT_PROFILE)
    if override:
        row["inlet_connector"] = override
    elif not (row.get("inlet_connector") or "").strip():
        row["inlet_connector"] = derived
    return row


def grounding_kit_warnings(booked_codes: list[str] | tuple[str, ...]) -> list[str]:
    """Warn when a floating-neutral portable generator is booked without its earth kit."""
    booked = {(code or "").strip().upper() for code in booked_codes}
    warnings = []
    missing = [code for code in GROUNDING_KIT if code not in booked]
    if not missing:
        return warnings
    for code in sorted(booked):
        if code in GROUNDING_GENERATORS:
            warnings.append(
                f"{code} is booked without {', '.join(missing)}. "
                f"{GROUNDING_GENERATORS[code]['note']}"
            )
    return warnings


def grounding_set_contents() -> dict[str, tuple[dict, ...]]:
    rows = (
        {"component_product": "PW-ETH-ROD", "qty": 1, "is_primary": 0, "notes": "Earth rod"},
        {"component_product": "PW-ETH-LEAD", "qty": 1, "is_primary": 0, "notes": "6 mm2 copper earth lead, 5 m"},
        {"component_product": "PW-ETH-CLAMP", "qty": 1, "is_primary": 0, "notes": "Earth clamp"},
    )
    return {code: rows for code in GROUNDING_GENERATORS}
