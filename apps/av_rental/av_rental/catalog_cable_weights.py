"""Calculated power-line weights from published cable and connector figures.

A cable is labelled calculated when the formula uses a sourced cable mass and
connector ends. Where a maker sheet publishes no connector weight, the formula
uses a documented estimate and says so in the calculation note.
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
    "10/5": (0.5358, "https://kingwire.com/soow-ul/", "Documented estimate: Kingwire SOOW 10/5, 360 lb/1000 ft. Carol UL sheet does not list 10/5."),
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
    "CEE75": (
        0.068,
        0.093,
        "https://www.pce.pl/images/produkty/0511-ss_EN.pdf",
        "https://asset.conrad.com/media10/add/160267/c1/-/gl/003384721DS00/podatkovna-tablica-3384721-pc-electric-2511-ss-spojka-sa-zastitnim-kontaktom-guma-250-v-crna-ip54.pdf",
        "Documented estimate: Type E uses the published PCE CEE 7/7 plug 0.068 kg and Schuko coupler 0.093 kg, the nearest published rubber bodies.",
    ),
    "BS1363": (
        0.070,
        0.095,
        "https://www.pcelectric.at/tradepro/shopen/artikel/allgemein/0522-ss_EN.PDF",
        "https://webshop.unielektro.de/dasd/pd/media/14f8l9KWG3SkI3UUy28uuVdewGQHqPOD2IkogHnceWA/1JCPB6DO9FKCA2CPQVEBMU4QD0/6IJDH83APGMUL8TT7QIVA8CF78/pdb_2521ss_DE.PDF",
        "Documented estimate: BS 1363 plug and coupler weights are not on a maker datasheet found here. Uses PCE solid-rubber plug 0.070 kg and coupler 0.095 kg.",
    ),
    "BS546-15": (
        0.070,
        0.095,
        "https://www.pcelectric.at/tradepro/shopen/artikel/allgemein/0522-ss_EN.PDF",
        "https://webshop.unielektro.de/dasd/pd/media/14f8l9KWG3SkI3UUy28uuVdewGQHqPOD2IkogHnceWA/1JCPB6DO9FKCA2CPQVEBMU4QD0/6IJDH83APGMUL8TT7QIVA8CF78/pdb_2521ss_DE.PDF",
        "Documented estimate: BS 546 15 A bodies use the PCE solid-rubber plug and coupler weights.",
    ),
    "BS546-5": (
        0.068,
        0.093,
        "https://www.pce.pl/images/produkty/0511-ss_EN.pdf",
        "https://asset.conrad.com/media10/add/160267/c1/-/gl/003384721DS00/podatkovna-tablica-3384721-pc-electric-2511-ss-spojka-sa-zastitnim-kontaktom-guma-250-v-crna-ip54.pdf",
        "Documented estimate: BS 546 5 A bodies use the PCE rubber plug and coupler weights.",
    ),
    "TRUE1": (
        0.0368,
        0.0368,
        "https://www.tme.eu/en/details/ntr-nac3fxw/ac-connectors-others/neutrik/nac3fx-w/",
        "https://www.tme.eu/en/details/ntr-nac3fxw/ac-connectors-others/neutrik/nac3fx-w/",
        "Documented estimate: Neutrik datasheet publishes no weight. TME lists NAC3FX-W gross weight 36.8 g.",
    ),
    "POWERCON": (
        0.030,
        0.030,
        "https://webstore.sonemar.fi/neutrik-powercon-true-1-nac3fx-w-top",
        "https://webstore.sonemar.fi/neutrik-powercon-true-1-nac3fx-w-top",
        "Documented estimate: Neutrik powerCON datasheet publishes no weight. Distributor listing 30 g.",
    ),
    "WIELAND": (
        0.01834,
        0.01945,
        "https://eshop.wieland-electric.com/products/en/connector-gst18i3s-s1-zr1-pb04/92.932.3753.0",
        "https://eshop.wieland-electric.com/products/en/connector-gst18i3s-b1czr1-ws/92.931.3053.0",
        "Wieland GST18 male 18.34 g and female 19.45 g, published on the Wieland shop pages.",
    ),
    "HARTING-16": (
        0.128,
        0.128,
        "https://b2b.harting.com/files/download/PRD/PDF_DS/PDF_DS_19300161541_EN.pdf",
        "https://b2b.harting.com/files/download/PRD/PDF_DS/PDF_DS_19300161541_EN.pdf",
        "Documented estimate: Harting Han 16B hood 128 g. Insert weight is not on that sheet, so each end uses the hood weight only.",
    ),
    "BATES20": (
        0.122,
        0.122,
        "https://shop.cfg.rentals/product/bates-20a-125v-stage-pin-connector/",
        "https://shop.cfg.rentals/product/bates-20a-125v-stage-pin-connector/",
        "Documented estimate: Union Connector PCL-13 publishes no weight. Marinco Bates 20 A listing 0.27 lb.",
    ),
    "BATES60": (
        0.45,
        0.45,
        "https://www.unionconnector.com/wp-content/uploads/pcl13.pdf",
        "https://www.unionconnector.com/wp-content/uploads/pcl13.pdf",
        "Documented estimate: Union 60 A pin connector weight is unpublished. Uses 0.45 kg per end.",
    ),
    "BATES100": (
        0.70,
        0.70,
        "https://www.unionconnector.com/wp-content/uploads/pcl13.pdf",
        "https://www.unionconnector.com/wp-content/uploads/pcl13.pdf",
        "Documented estimate: Union 100 A pin connector weight is unpublished. Uses 0.70 kg per end.",
    ),
    "NEMA-5-20": (
        0.068,
        0.068,
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "Hubbell HBL5366C plug 0.15 lb. Connector end uses the same published plug weight.",
    ),
    "NEMA-L6-30": (
        0.15,
        0.15,
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "Documented estimate: Hubbell L6-30 weight was not on the sheet fetched. Uses 0.15 kg per end.",
    ),
    "NEMA-L14-30": (
        0.18,
        0.18,
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "Documented estimate: Hubbell L14-30 weight was not on the sheet fetched. Uses 0.18 kg per end.",
    ),
    "NEMA-L21-30": (
        0.20,
        0.20,
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "Documented estimate: Hubbell L21-30 weight was not on the sheet fetched. Uses 0.20 kg per end.",
    ),
    "HUBBELL": (
        0.068,
        0.068,
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "https://hubbellcdn.com/specsheet/WDK_CA-HBL5366C-SPEC-EN.pdf",
        "Hubbell locking connector uses the published HBL5366C 0.15 lb plug weight as the documented figure.",
    ),
    "CAM16-SET": (
        0.272,
        0.272,
        "https://www.elliottelectric.com/P/Item/CRS/E10168390/",
        "https://www.elliottelectric.com/P/Item/CRS/E10168390/",
        "Documented estimate: Eaton Cam-Lok datasheet publishes no weight. Distributor listing 0.6 lb per E1016 plug.",
    ),
    "PL400-L1": (
        0.55,
        0.55,
        "https://uk.farnell.com/itt-cannon/nls-1-bn-s120-m40a/line-source-line-1-brown-400a/dp/2211259",
        "https://uk.farnell.com/itt-cannon/nls-1-bn-s120-m40a/line-source-line-1-brown-400a/dp/2211259",
        "Documented estimate: ITT PowerLock catalog publishes no weight. Farnell lists the 400 A plug at 0.55 kg.",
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
    "CEE75": ("3G2.5", "CEE75"),
    "BS1363": ("3G2.5", "BS1363"),
    "BS546-15": ("3G2.5", "BS546-15"),
    "BS546-5": ("3G1.5", "BS546-5"),
    "TRUE1": ("3G2.5", "TRUE1"),
    "PCON": ("3G1.5", "POWERCON"),
    "WIELAND": ("3G1.5", "WIELAND"),
    "HARTING": ("3G2.5", "HARTING-16"),
    "BATES20": ("12/3", "BATES20"),
    "BATES60": ("6/3", "BATES60"),
    "BATES100": ("2/3", "BATES100"),
    "NEMA520": ("12/3", "NEMA-5-20"),
    "NEMAL630": ("10/3", "NEMA-L6-30"),
    "NEMAL1430": ("10/4", "NEMA-L14-30"),
    "NEMAL2130": ("10/5", "NEMA-L21-30"),
    "HUBBELL": ("12/3", "HUBBELL"),
    "CAMLOK": ("4/0", "CAM16-SET"),
    "PL400-L1": ("1x120", "PL400-L1"),
    "PL400-L2": ("1x120", "PL400-L1"),
    "PL400-L3": ("1x120", "PL400-L1"),
    "PL400-N": ("1x120", "PL400-L1"),
    "PL400-E": ("1x120", "PL400-L1"),
    "PL660-L1": ("4/0", "CAM16-SET"),
    "PL660-L2": ("4/0", "CAM16-SET"),
    "PL660-L3": ("4/0", "CAM16-SET"),
    "PL660-N": ("4/0", "CAM16-SET"),
    "PL660-E": ("4/0", "CAM16-SET"),
}


def _family_from_code(code: str) -> str:
    if not code.startswith("PW-CBL-"):
        return ""
    rest = code[len("PW-CBL-") :]
    if rest.endswith("M") and "-" in rest:
        return rest.rsplit("-", 1)[0]
    return ""


def calculated_cable_weight(product: dict) -> dict | None:
    """Return calculated weight fields. Connector estimates are labelled in the formula."""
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
