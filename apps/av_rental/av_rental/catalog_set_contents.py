"""Rentman-style default contents for combination / kit SKUs.

Each parent set lists catalogue component products and quantities. Hidden
Frankenstein sub-assemblies stay in COMPOSITE_ASSEMBLIES; this table is the
customer-facing / warehouse bill of materials.
"""

from __future__ import annotations


def _line(component_product: str, qty: float = 1, notes: str = "", primary: int = 0) -> dict:
    return {
        "component_product": component_product,
        "qty": qty,
        "is_primary": primary,
        "notes": notes,
    }


SET_CONTENTS: dict[str, tuple[dict, ...]] = {
    "LNS-ARRI-SIGP-SET6": (
        _line("LNS-ARRI-SIGP-18", notes="18mm T1.8", primary=1),
        _line("LNS-ARRI-SIGP-25", notes="25mm T1.8"),
        _line("LNS-ARRI-SIGP-35", notes="35mm T1.8"),
        _line("LNS-ARRI-SIGP-47", notes="47mm T1.8"),
        _line("LNS-ARRI-SIGP-75", notes="75mm T1.8"),
        _line("LNS-ARRI-SIGP-125", notes="125mm T1.8"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-COOKE-S4I-SET6": (
        _line("LNS-COOKE-S4I-18", notes="18mm T2", primary=1),
        _line("LNS-COOKE-S4I-25"),
        _line("LNS-COOKE-S4I-32"),
        _line("LNS-COOKE-S4I-50"),
        _line("LNS-COOKE-S4I-75"),
        _line("LNS-COOKE-S4I-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-ZEISS-SUPREME-SET6": (
        _line("LNS-ZEISS-SUP-21", primary=1),
        _line("LNS-ZEISS-SUP-29"),
        _line("LNS-ZEISS-SUP-35"),
        _line("LNS-ZEISS-SUP-50"),
        _line("LNS-ZEISS-SUP-85"),
        _line("LNS-ZEISS-SUP-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-PRIME-SET6": (
        _line("LNS-LEITZ-PRIME-21", primary=1),
        _line("LNS-LEITZ-PRIME-29"),
        _line("LNS-LEITZ-PRIME-35"),
        _line("LNS-LEITZ-PRIME-50"),
        _line("LNS-LEITZ-PRIME-75"),
        _line("LNS-LEITZ-PRIME-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-DZO-VESPID-SET6": (
        _line("LNS-DZO-VESPID-25", primary=1),
        _line("LNS-DZO-VESPID-35"),
        _line("LNS-DZO-VESPID-50"),
        _line("LNS-DZO-VESPID-75"),
        _line("LNS-DZO-VESPID-100"),
        _line("LNS-DZO-VESPID-125"),
        _line("LOC-PEL-1510", notes="6-lens carry case"),
    ),
    "LNS-SIGMA-FF-SET5": (
        _line("LNS-SIGMA-FF-20", primary=1),
        _line("LNS-SIGMA-FF-24"),
        _line("LNS-SIGMA-FF-35"),
        _line("LNS-SIGMA-FF-50"),
        _line("LNS-SIGMA-FF-85"),
        _line("LOC-SIG-PMC002", notes="Sigma PMC-002 hard case"),
    ),
    "LNS-ATLAS-ORION-SET3": (
        _line("LNS-ATLAS-ORION-40", primary=1),
        _line("LNS-ATLAS-ORION-65"),
        _line("LNS-ATLAS-ORION-100"),
        _line("LOC-PEL-1650", notes="3-lens flightcase"),
    ),
    "LNS-ATLAS-ORION-WT": (
        _line("LNS-ATLAS-ORION-21", primary=1),
        _line("LNS-ATLAS-ORION-100"),
        _line("LOC-PEL-1510", notes="2-lens case"),
    ),
    "LNS-ATLAS-MERC-SET3": (
        _line("LNS-ATLAS-MERC-36", primary=1),
        _line("LNS-ATLAS-MERC-42"),
        _line("LNS-ATLAS-MERC-72"),
        _line("LOC-PEL-1510", notes="3-lens case"),
    ),
    "LNS-ZEISS-CP3-SET5": (
        _line("LNS-ZEISS-CP3-25", primary=1),
        _line("LNS-ZEISS-CP3-35"),
        _line("LNS-ZEISS-CP3-50"),
        _line("LNS-ZEISS-CP3-85"),
        _line("LNS-ZEISS-CP3-100"),
        _line("LOC-PEL-1510", notes="5-lens case"),
    ),
    "LNS-COOKE-S8I-SET5": (
        _line("LNS-COOKE-S8I-25", primary=1),
        _line("LNS-COOKE-S8I-32"),
        _line("LNS-COOKE-S8I-50"),
        _line("LNS-COOKE-S8I-75"),
        _line("LNS-COOKE-S8I-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-COOKE-PANCHRO-SET6": (
        _line("LNS-COOKE-PANCHRO-18", primary=1),
        _line("LNS-COOKE-PANCHRO-25"),
        _line("LNS-COOKE-PANCHRO-32"),
        _line("LNS-COOKE-PANCHRO-50"),
        _line("LNS-COOKE-PANCHRO-75"),
        _line("LNS-COOKE-PANCHRO-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-ARRI-MA-SET5": (
        _line("LNS-ARRI-MA-35", primary=1),
        _line("LNS-ARRI-MA-40"),
        _line("LNS-ARRI-MA-50"),
        _line("LNS-ARRI-MA-75"),
        _line("LNS-ARRI-MA-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-COOKE-ANA-SET5": (
        _line("LNS-COOKE-ANA-32", primary=1),
        _line("LNS-COOKE-ANA-40"),
        _line("LNS-COOKE-ANA-50"),
        _line("LNS-COOKE-ANA-75"),
        _line("LNS-COOKE-ANA-100"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-CAN-SUMIRE-SET5": (
        _line("LNS-CAN-SUMIRE-20", primary=1),
        _line("LNS-CAN-SUMIRE-24"),
        _line("LNS-CAN-SUMIRE-35"),
        _line("LNS-CAN-SUMIRE-50"),
        _line("LNS-CAN-SUMIRE-85"),
        _line("LOC-PEL-1650", notes="5-lens flightcase"),
    ),
    "LNS-ZEISS-RADIANCE-SET6": (
        _line("LNS-ZEISS-RAD-21", primary=1),
        _line("LNS-ZEISS-RAD-29"),
        _line("LNS-ZEISS-RAD-35"),
        _line("LNS-ZEISS-RAD-50"),
        _line("LNS-ZEISS-RAD-85"),
        _line("LNS-ZEISS-RAD-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-SLUX-SET6": (
        _line("LNS-LEITZ-SLUX-18", primary=1),
        _line("LNS-LEITZ-SLUX-25"),
        _line("LNS-LEITZ-SLUX-35"),
        _line("LNS-LEITZ-SLUX-50"),
        _line("LNS-LEITZ-SLUX-75"),
        _line("LNS-LEITZ-SLUX-100"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LNS-LEITZ-THALIA-SET6": (
        _line("LNS-LEITZ-THALIA-24", primary=1),
        _line("LNS-LEITZ-THALIA-30"),
        _line("LNS-LEITZ-THALIA-45"),
        _line("LNS-LEITZ-THALIA-70"),
        _line("LNS-LEITZ-THALIA-100"),
        _line("LNS-LEITZ-THALIA-180"),
        _line("LOC-PEL-1650", notes="6-lens flightcase"),
    ),
    "LT-AST-TITAN-KIT8": (
        _line("LT-AST-TITAN-FP1", qty=8, primary=1, notes="Titan Tube FP1"),
    ),
    "PW-AB-DIONICXT-KIT": (
        _line("PW-AB-XT150V", qty=4, primary=1, notes="Dionic XT 150 V-Mount"),
        _line("PW-AB-LP4VM", notes="LP4 quad charger"),
    ),
}


def set_contents_for(product_code: str) -> list[dict]:
    return [dict(row) for row in SET_CONTENTS.get((product_code or "").strip().upper(), ())]
