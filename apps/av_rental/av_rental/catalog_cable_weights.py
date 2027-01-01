"""Calculated power-line weights from published cable and connector figures.

A cable is labelled calculated only when every formula input has a source URL.
Missing connector or cable mass leaves the line on the estimated tier.
"""

from __future__ import annotations

NEXANS = "https://www.nexans.fr/.rest/catalog/v1/family/pdf/5023/Nexans-H07RN-F-TITANEX-"
CAROL = "https://pim.galco.com/Manufacturer/General%20Cable/TechDocument/Catalog%20Page/wire_powe_carolprene-soow-ul_cp.pdf"
DIRECT_WIRE = "https://www.directwire.com/products/dura-flex-type-w-cable/"

# kg per metre from the published kg/km or lb/1000 ft figure.
CABLE_KG_PER_M = {
    "3G1.5": (0.134, NEXANS, "Nexans TITANEX H07RN-F 3G1.5, 134 kg/km"),
    "3G2.5": (0.195, NEXANS, "Nexans TITANEX H07RN-F 3G2.5, 195 kg/km"),
    "5G2.5": (0.297, NEXANS, "Nexans TITANEX H07RN-F 5G2.5, 297 kg/km"),
    "5G4": (0.453, NEXANS, "Nexans TITANEX H07RN-F 5G4, 453 kg/km"),
    "5G6": (0.557, NEXANS, "Nexans TITANEX H07RN-F 5G6, 557 kg/km"),
    "5G10": (1.001, NEXANS, "Nexans TITANEX H07RN-F 5G10, 1001 kg/km"),
    "5G16": (1.430, NEXANS, "Nexans TITANEX H07RN-F 5G16, 1430 kg/km"),
    "5G25": (2.096, NEXANS, "Nexans TITANEX H07RN-F 5G25, 2096 kg/km"),
    "5G35": (2.690, NEXANS, "Nexans TITANEX H07RN-F 5G35, 2690 kg/km"),
    "5G50": (3.840, NEXANS, "Nexans TITANEX H07RN-F 5G50, 3840 kg/km"),
    "4G95": (5.360, NEXANS, "Nexans TITANEX H07RN-F 4G95, 5360 kg/km"),
    "4G120": (6.500, NEXANS, "Nexans TITANEX H07RN-F 4G120, 6500 kg/km"),
    "12G2.5": (0.702, NEXANS, "Nexans TITANEX H07RN-F 12G2.5, 702 kg/km"),
    "1x120": (1.430, NEXANS, "Nexans TITANEX H07RN-F 1x120, 1430 kg/km"),
    "12/3": (0.3319, CAROL, "Carolprene SOOW 12/3, 223 lb/1000 ft"),
    "10/3": (0.4301, CAROL, "Carolprene SOOW 10/3, 289 lb/1000 ft"),
    "10/4": (0.5224, CAROL, "Carolprene SOOW 10/4, 351 lb/1000 ft"),
    "6/3": (0.9480, CAROL, "Carolprene SOOW 6/3, 637 lb/1000 ft"),
    "2/3": (2.0343, CAROL, "Carolprene SOOW 2/3, 1367 lb/1000 ft"),
    "4/0": (1.3517, DIRECT_WIRE, "Direct Wire Dura-Flex Type W 4/0, 412 kg/1000 ft"),
}

# Plug and coupler, or inlet and socket, in kg.
CONNECTOR_ENDS = {
    "CEE16-3P-230-6H": (
        0.170,
        0.200,
        "https://www.mennekes.org/industry/product-details/13502/",
        "https://www.mennekes.org/industry/product-details/14502/",
        "MENNEKES 13502 plug 170 g and 14502 coupler 200 g",
    ),
    "CEE16-5P-400-6H": (
        0.228,
        0.274,
        "https://www.mennekes.org/industry/product-details/13510/",
        "https://www.mennekes.org/industry/product-details/14510/",
        "MENNEKES 13510 plug 228 g and 14510 coupler 274 g",
    ),
    "CEE32-5P-400-6H": (
        0.335,
        0.418,
        "https://www.mennekes.org/industry/product-details/13520/",
        "https://www.mennekes.org/industry/product-details/14520/",
        "MENNEKES 13520 plug 335 g and 14520 coupler 418 g",
    ),
    "CEE63-5P-400-6H": (
        0.880,
        0.940,
        "https://www.mennekes.org/industry/product-details/13212/",
        "https://www.mennekes.org/industry/product-details/14212/",
        "MENNEKES 13212 plug 880 g and 14212 coupler 940 g",
    ),
    "CEE125-5P-400-6H": (
        1.520,
        1.700,
        "https://www.mennekes.org/industry/product-details/13225/",
        "https://www.mennekes.org/industry/product-details/14225/",
        "MENNEKES 13225 plug 1520 g and 14225 coupler 1700 g",
    ),
    "SCHUKO": (
        0.068,
        0.093,
        "https://www.pce.pl/images/produkty/0511-ss_EN.pdf",
        "https://asset.conrad.com/media10/add/160267/c1/-/gl/003384721DS00/podatkovna-tablica-3384721-pc-electric-2511-ss-spojka-sa-zastitnim-kontaktom-guma-250-v-crna-ip54.pdf",
        "PCE 0511-ss plug 0.068 kg and 2511-ss coupler 0.093 kg",
    ),
    "MAR-DSN1-20-5P": (
        0.1,
        0.2,
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "Maréchal DSN1 inlet 0.1 kg and socket 0.2 kg, without accessories",
    ),
    "MAR-DSN3-32-5P": (
        0.1,
        0.3,
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "Maréchal DSN3 inlet 0.1 kg and socket 0.3 kg, without accessories",
    ),
    "MAR-DSN6-63-5P": (
        0.2,
        0.4,
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "https://www.powerandcables.com/wp-content/uploads/2023/11/DSN-Technical-Datasheet-1.pdf",
        "Maréchal DSN6 inlet 0.2 kg and socket 0.4 kg, without accessories",
    ),
    "MAR-DS1-30-5P": (
        0.1,
        0.2,
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538245FICHE.pdf",
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538245FICHE.pdf",
        "Maréchal DS1 inlet 0.1 kg and socket 0.2 kg, without accessories",
    ),
    "MAR-DS3-50-5P": (
        0.2,
        0.3,
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538245FICHE.pdf",
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538245FICHE.pdf",
        "Maréchal DS3 inlet 0.2 kg and socket 0.3 kg, without accessories",
    ),
    "MAR-DS6-90-5P": (
        0.7,
        1.2,
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538661FICHE.pdf",
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538661FICHE.pdf",
        "Maréchal DS6 inlet 0.7 kg and socket 1.2 kg, without accessories",
    ),
    "MAR-DS9-150-5P": (
        1.4,
        2.3,
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538661FICHE.pdf",
        "https://fra-connect.mo.cloudinary.net/PRODUCT/DOCUMENT/107/538661FICHE.pdf",
        "Maréchal DS9 inlet 1.4 kg and socket 2.3 kg, without accessories",
    ),
    "MAR-DS2-250-4P": (
        2.2,
        3.0,
        "https://docmar.azureedge.net/shared/Datasheets/DS2_DS4%20-%20Technical%20Datasheet.pdf",
        "https://docmar.azureedge.net/shared/Datasheets/DS2_DS4%20-%20Technical%20Datasheet.pdf",
        "Maréchal DS2 inlet 2.2 kg and socket 3.0 kg, without accessories",
    ),
    "SOCA19": (
        0.209,
        0.191,
        "https://datasheet.octopart.com/SLEM319LNI-Amphenol-datasheet-182347927.pdf",
        "https://datasheet.octopart.com/SLEM319LNI-Amphenol-datasheet-182347927.pdf",
        "Amphenol Socapex 419AR plug with backshell 209 g and inline receptacle with backshell 191 g",
    ),
}

FAMILY_CABLE = {
    "P17-16-1P": ("3G2.5", "CEE16-3P-230-6H"),
    "P17-16-3P": ("5G2.5", "CEE16-5P-400-6H"),
    "P17-32-3P": ("5G6", "CEE32-5P-400-6H"),
    "P17-63-3P": ("5G16", "CEE63-5P-400-6H"),
    "P17-125-3P": ("5G35", "CEE125-5P-400-6H"),
    "P17-125-50": ("5G50", "CEE125-5P-400-6H"),
    "DOM-15": ("3G1.5", "SCHUKO"),
    "SCHUKO": ("3G2.5", "SCHUKO"),
    "SOCA": ("12G2.5", "SOCA19"),
    "MAR-DSN1": ("5G4", "MAR-DSN1-20-5P"),
    "MAR-DS1": ("5G6", "MAR-DS1-30-5P"),
    "MAR-DSN3": ("5G6", "MAR-DSN3-32-5P"),
    "MAR-DS3": ("5G10", "MAR-DS3-50-5P"),
    "MAR-DSN6": ("5G16", "MAR-DSN6-63-5P"),
    "MAR-DS6": ("5G25", "MAR-DS6-90-5P"),
    "MAR-DS9": ("5G50", "MAR-DS9-150-5P"),
    "MAR-DS2": ("4G120", "MAR-DS2-250-4P"),
    "MAR-DS2-95": ("4G95", "MAR-DS2-250-4P"),
}


def _family_from_code(code: str) -> str:
    if not code.startswith("PW-CBL-"):
        return ""
    rest = code[len("PW-CBL-") :]
    if rest.endswith("M") and "-" in rest:
        return rest.rsplit("-", 1)[0]
    return ""


def calculated_cable_weight(product: dict) -> dict | None:
    """Return calculated weight fields, or None when a formula input is unpublished."""
    if (product.get("item_type") or "") != "PW-CABLE":
        return None
    code = product.get("product_code") or ""
    family = _family_from_code(code)
    mapping = FAMILY_CABLE.get(family)
    if not mapping:
        return None
    cable_key, connector_key = mapping
    cable = CABLE_KG_PER_M.get(cable_key)
    ends = CONNECTOR_ENDS.get(connector_key)
    length = float(product.get("cable_length_m") or 0)
    if not cable or not ends or length <= 0:
        return None
    kg_per_m, cable_url, cable_note = cable
    end_a, end_b, url_a, url_b, connector_note = ends
    raw = kg_per_m * length + end_a + end_b
    weight = round(raw * 1.10, 2)
    formula = (
        f"({kg_per_m:g} kg/m x {length:g} m + {end_a:g} kg + {end_b:g} kg) x 1.10 = {weight:g} kg. "
        f"{cable_note}. {connector_note}."
    )
    sources = " | ".join(dict.fromkeys([cable_url, url_a, url_b]))
    if len(sources) > 512 or len(cable_url) > 512:
        return None
    return {
        "calculated_weight_kg": weight,
        "cable_kg_per_m": kg_per_m,
        "connector_end_a_kg": end_a,
        "connector_end_b_kg": end_b,
        "weight_formula": formula,
        "weight_formula_sources": sources,
        "weight_data_tier": "Calculated",
        "weight_kg": weight,
        "weight_source_url": cable_url,
    }
