"""Structured power-connector vocabulary for cables, distros, adapters, and fixtures.

Connector codes are a closed list. Free-text plug descriptions are not used on
power SKUs. Both ends of a cable or adapter are recorded.
"""

from __future__ import annotations

# code -> label shown in the Select field (code is the stored value)
CONNECTORS: dict[str, str] = {
    "CEE16-3P-230-6H": "CEE / P17 / Ceeform 16A 230V 3-pin blue 6h",
    "CEE16-5P-400-6H": "CEE / P17 / Ceeform 16A 400V 5-pin red 6h",
    "CEE32-3P-230-6H": "CEE / P17 / Ceeform 32A 230V 3-pin blue 6h",
    "CEE32-5P-400-6H": "CEE / P17 / Ceeform 32A 400V 5-pin red 6h",
    "CEE63-5P-400-6H": "CEE / P17 / Ceeform 63A 400V 5-pin red 6h",
    "CEE125-5P-400-6H": "CEE / P17 / Ceeform 125A 400V 5-pin red 6h",
    "MAR-DSN1-20-5P": "Maréchal DSN1 20A 3P+N+E",
    "MAR-DS1-30-5P": "Maréchal DS1 30A 3P+N+E",
    "MAR-DSN3-32-5P": "Maréchal DSN3 32A 3P+N+E",
    "MAR-DS3-50-5P": "Maréchal DS3 50A 3P+N+E",
    "MAR-DSN6-63-5P": "Maréchal DSN6 63A 3P+N+E",
    "MAR-DS6-90-5P": "Maréchal DS6 90A 3P+N+E",
    "MAR-DS9-150-5P": "Maréchal DS9 150A 3P+N+E",
    "MAR-DS2-250-4P": "Maréchal DS2 250A 3P+E",
    "PL400-L1": "Powerlock 400A L1",
    "PL400-L2": "Powerlock 400A L2",
    "PL400-L3": "Powerlock 400A L3",
    "PL400-N": "Powerlock 400A N",
    "PL400-E": "Powerlock 400A E",
    "PL400-SET": "Powerlock 400A L1/L2/L3/N/E set",
    "PL660-SET": "Powerlock 660A L1/L2/L3/N/E set",
    "CAM16-SET": "Camlok 16-series L1/L2/L3/N/E set",
    "SOCA19": "Socapex 19-pin",
    "HARTING-16": "Harting Han 16-pin",
    "POWERCON": "powerCON 20A",
    "TRUE1": "powerCON TRUE1 / TRUE1 TOP",
    "SCHUKO": "Schuko CEE 7/4",
    "CEE75": "French/Belgian CEE 7/5 Type E",
    "BS1363": "UK BS 1363",
    "BS546-15": "BS 546 15A round pin",
    "BS546-5": "BS 546 5A round pin",
    "BATES20": "Bates stage pin 20A",
    "BATES60": "Bates stage pin 60A",
    "BATES100": "Bates stage pin 100A",
    "NEMA-L6-30": "NEMA L6-30",
    "NEMA-L21-30": "NEMA L21-30",
    "NEMA-L14-30": "NEMA L14-30",
    "NEMA-5-20": "NEMA 5-20",
    "WIELAND": "Wieland GST18",
    "HUBBELL": "Hubbell locking",
    "HARDWIRE": "Hard-wired tails / lugs",
    "BUSBAR": "Busbar / bolted lugs",
}

CONNECTOR_LABELS = tuple(CONNECTORS.values())
CONNECTOR_SELECT_OPTIONS = "\n" + "\n".join(CONNECTOR_LABELS)

POWER_CONNECTOR_TYPES = {
    "PW-CABLE",
    "PW-ADAPTER",
    "PW-DISTRO",
    "PW-SOCA",
    "PW-GENERATOR",
    "PW-GRID",
    "PW-GEN-STATION",
}


def connector_label(code: str) -> str:
    return CONNECTORS.get((code or "").strip(), code or "")


def infer_fixture_inlet(product: dict) -> str:
    """Return a connector code only when the catalogue text already names one."""
    blob = " ".join(
        str(product.get(key) or "")
        for key in ("product_name", "key_specs", "mount_standard", "voltage_input", "sensor_or_output")
    ).lower()
    rules = (
        ("true1", "TRUE1"),
        ("powercon", "POWERCON"),
        ("power con", "POWERCON"),
        ("socapex", "SOCA19"),
        ("schuko", "SCHUKO"),
        ("cee 7/5", "CEE75"),
        ("bs 1363", "BS1363"),
        ("stage pin", "BATES20"),
        ("bates", "BATES20"),
        ("l6-30", "NEMA-L6-30"),
        ("l21-30", "NEMA-L21-30"),
        ("wieland", "WIELAND"),
    )
    for token, code in rules:
        if token in blob:
            return code
    return ""


def apply_connector_fields(product: dict, category: str = "") -> dict:
    """Fill structured connector fields without overwriting values already set."""
    row = dict(product)
    if row.get("inlet_connector") or row.get("outlet_connector"):
        return row
    item_type = row.get("item_type") or ""
    if item_type in {"PW-DISTRO", "PW-SOCA", "PW-GEN-STATION", "CAT-GENERATOR-QUIET"}:
        # Existing power SKUs pre-date the structured fields; leave them for the
        # explicit backfill table rather than guessing from the product name.
        return row
    if category == "Lighting" or item_type.startswith("LT-"):
        inlet = infer_fixture_inlet(row)
        if inlet:
            row["inlet_connector"] = connector_label(inlet)
    return row
