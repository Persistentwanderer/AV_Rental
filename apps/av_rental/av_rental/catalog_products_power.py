"""Electrical and power-department catalogue: sources, distro, cables, adapters, kits.

House-built cables and adapters have no manufacturer order code, so
`manufacturer_part_no` stays blank and `part_number_unverified` is 1.
Connector bodies and generators use a manufacturer identifier only when a
source page publishes it.
"""

from __future__ import annotations

from av_rental.catalog_connectors import connector_label

LENGTHS_M = (5, 10, 15, 20, 25, 50, 100)

# Typical H07RN-F mass used only as a rental planning weight, not a certified figure.
_KG_PER_M = {
    1.5: 0.16,
    2.5: 0.24,
    4.0: 0.38,
    6.0: 0.55,
    10.0: 0.85,
    16.0: 1.25,
    25.0: 1.85,
    35.0: 2.40,
    50.0: 3.10,
    95.0: 5.40,
    120.0: 6.60,
}

MARECHAL_CATALOG = "https://assets.usesi.com/product-media/catalogs/USESI_317471_catalog.pdf"
POWERLOCK_CATALOG = "https://www.mouser.com/datasheet/2/578/ITT_Cannon_VEAM_PowerLock_and_SnapLock_Catalog-1381469.pdf"


def _base(**kwargs) -> dict:
    row = {
        "manual_url": "",
        "default_item_group": "Power & Distribution",
        "mount_standard": "",
        "weight_kg": 0.0,
        "power_watts": 0.0,
        "voltage_input": "",
        "dimensions_cm": "",
        "sensor_or_output": "",
        "max_payload_kg": 0.0,
        "max_height_cm": 0.0,
        "color_temp_range": "",
        "is_consumable": 0,
        "companions": (),
        "part_number_unverified": 0,
        "part_number_source_url": "",
        "inlet_connector": "",
        "outlet_connector": "",
        "cable_length_m": 0.0,
        "conductor_section_mm2": 0.0,
        "conductor_awg": "",
        "current_rating_a": 0.0,
        "breaker_rating_a": 0.0,
    }
    row.update(kwargs)
    if row.get("inlet_connector") and row["inlet_connector"] in _CODES:
        row["inlet_connector"] = connector_label(row["inlet_connector"])
    if row.get("outlet_connector") and row["outlet_connector"] in _CODES:
        row["outlet_connector"] = connector_label(row["outlet_connector"])
    return row


_CODES = {
    "CEE16-3P-230-6H",
    "CEE16-5P-400-6H",
    "CEE32-3P-230-6H",
    "CEE32-5P-400-6H",
    "CEE63-5P-400-6H",
    "CEE125-5P-400-6H",
    "MAR-DSN1-20-5P",
    "MAR-DS1-30-5P",
    "MAR-DSN3-32-5P",
    "MAR-DS3-50-5P",
    "MAR-DSN6-63-5P",
    "MAR-DS6-90-5P",
    "MAR-DS9-150-5P",
    "MAR-DS2-250-4P",
    "PL400-L1",
    "PL400-L2",
    "PL400-L3",
    "PL400-N",
    "PL400-E",
    "PL400-SET",
    "PL660-SET",
    "CAM16-SET",
    "SOCA19",
    "HARTING-16",
    "POWERCON",
    "TRUE1",
    "SCHUKO",
    "CEE75",
    "BS1363",
    "BS546-15",
    "BS546-5",
    "BATES20",
    "BATES60",
    "BATES100",
    "NEMA-L6-30",
    "NEMA-L21-30",
    "NEMA-L14-30",
    "NEMA-5-20",
    "WIELAND",
    "HUBBELL",
    "HARDWIRE",
    "BUSBAR",
}


def _unverified(row: dict) -> dict:
    row["manufacturer_part_no"] = ""
    row["part_number_unverified"] = 1
    row["part_number_source_url"] = ""
    return row


# family, connector code, section mm2, awg, amps, breaker, cores note, brand, url
CABLE_FAMILIES = (
    ("P17-16-1P", "CEE16-3P-230-6H", 2.5, "", 16, 16, "3G2.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("P17-16-3P", "CEE16-5P-400-6H", 2.5, "", 16, 16, "5G2.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("P17-32-3P", "CEE32-5P-400-6H", 6.0, "", 32, 32, "5G6 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("P17-63-3P", "CEE63-5P-400-6H", 16.0, "", 63, 63, "5G16 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("P17-125-3P", "CEE125-5P-400-6H", 35.0, "", 125, 125, "5G35 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("P17-125-50", "CEE125-5P-400-6H", 50.0, "", 125, 125, "5G50 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("DOM-15", "SCHUKO", 1.5, "", 16, 16, "3G1.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("SCHUKO", "SCHUKO", 2.5, "", 16, 16, "3G2.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("CEE75", "CEE75", 2.5, "", 16, 16, "3G2.5 H07RN-F", "House Power", "https://www.legrand.fr"),
    ("BS1363", "BS1363", 2.5, "", 13, 13, "3G2.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("BS546-15", "BS546-15", 2.5, "", 15, 15, "3G2.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("BS546-5", "BS546-5", 1.5, "", 5, 5, "3G1.5 H07RN-F", "House Power", "https://www.mennekes.org"),
    ("TRUE1", "TRUE1", 2.5, "", 16, 16, "3G2.5 H07RN-F", "House Power", "https://www.neutrik.com/en/product/nac3fx-w-top"),
    ("PCON", "POWERCON", 1.5, "", 20, 16, "3G1.5 H07RN-F", "House Power", "https://www.neutrik.com"),
    ("WIELAND", "WIELAND", 1.5, "", 16, 16, "3G1.5", "House Power", "https://www.wieland-electric.com"),
    ("HARTING", "HARTING-16", 2.5, "", 16, 16, "16-way 2.5 mm2", "House Power", "https://www.harting.com"),
    ("SOCA", "SOCA19", 2.5, "", 16, 16, "12G2.5 Socapex", "House Power", "https://www.lexproducts.com"),
    ("MAR-DSN1", "MAR-DSN1-20-5P", 4.0, "", 20, 20, "5G4 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS1", "MAR-DS1-30-5P", 6.0, "", 30, 32, "5G6 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DSN3", "MAR-DSN3-32-5P", 6.0, "", 32, 32, "5G6 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS3", "MAR-DS3-50-5P", 10.0, "", 50, 50, "5G10 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DSN6", "MAR-DSN6-63-5P", 16.0, "", 63, 63, "5G16 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS6", "MAR-DS6-90-5P", 25.0, "", 90, 100, "5G25 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS9", "MAR-DS9-150-5P", 50.0, "", 150, 160, "5G50 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS2", "MAR-DS2-250-4P", 120.0, "", 250, 250, "4G120 H07RN-F", "House Power", "https://marechal.com"),
    ("MAR-DS2-95", "MAR-DS2-250-4P", 95.0, "", 200, 200, "4G95 H07RN-F derated feeder", "House Power", "https://marechal.com"),
    ("BATES20", "BATES20", 0.0, "12/3", 20, 20, "12/3 SOOW", "House Power", "https://www.unionconnector.com"),
    ("BATES60", "BATES60", 0.0, "6/3", 60, 60, "6/3 SOOW", "House Power", "https://www.unionconnector.com"),
    ("BATES100", "BATES100", 0.0, "2/3", 100, 100, "2/3 SOOW", "House Power", "https://www.unionconnector.com"),
    ("NEMA520", "NEMA-5-20", 0.0, "12/3", 20, 20, "12/3 SOOW", "House Power", "https://www.hubbell.com"),
    ("NEMAL630", "NEMA-L6-30", 0.0, "10/3", 30, 30, "10/3 SOOW", "House Power", "https://www.hubbell.com"),
    ("NEMAL1430", "NEMA-L14-30", 0.0, "10/4", 30, 30, "10/4 SOOW", "House Power", "https://www.hubbell.com"),
    ("NEMAL2130", "NEMA-L21-30", 0.0, "10/5", 30, 30, "10/5 SOOW", "House Power", "https://www.hubbell.com"),
    ("HUBBELL", "HUBBELL", 0.0, "12/3", 20, 20, "12/3 locking", "House Power", "https://www.hubbell.com"),
    ("CAMLOK", "CAM16-SET", 0.0, "4/0", 400, 400, "4/0 banded Camlok feeder", "House Power", "https://www.hubbell.com"),
)


def _cable_products() -> list[dict]:
    rows = []
    for family, connector, section, awg, amps, breaker, cores, brand, url in CABLE_FAMILIES:
        for length in LENGTHS_M:
            if awg == "4/0" and length == 100:
                # 100 m 4/0 banded sets are not a normal rental length.
                continue
            mass = _KG_PER_M.get(section, 0.45 if awg.startswith("12") else 1.1)
            if awg == "4/0":
                mass = 8.5
            elif awg == "6/3":
                mass = 1.4
            elif awg == "2/3":
                mass = 2.2
            elif awg.startswith("10"):
                mass = 0.7
            weight = round(mass * length + 0.6, 1)
            code = f"PW-CBL-{family}-{length}M"
            label = "Camlok 16-series five-pole" if connector == "CAM16-SET" else connector_label(connector)
            rows.append(
                _unverified(
                    _base(
                        product_code=code,
                        product_name=f"{label} power line {length} m {cores}",
                        brand=brand,
                        item_type="PW-CABLE",
                        product_url=url,
                        mount_standard=label,
                        weight_kg=weight,
                        voltage_input=f"{amps} A",
                        sensor_or_output=cores,
                        key_specs=(
                            f"Extension line, both ends {label}. {cores}. "
                            f"Planning weight uses typical cable mass, not a certified weigh-in. "
                            f"Breaker {breaker} A."
                        ),
                        daily_rate=round(4 + length * 0.15 + amps * 0.04, 2),
                        replacement_value=round(40 + weight * 8, 2),
                        inlet_connector=connector,
                        outlet_connector=connector,
                        cable_length_m=float(length),
                        conductor_section_mm2=float(section),
                        conductor_awg=awg,
                        current_rating_a=float(amps),
                        breaker_rating_a=float(breaker),
                    )
                )
            )
    # Powerlock single-pole tails, European colour convention.
    colours = (
        ("L1", "PL400-L1", "brown"),
        ("L2", "PL400-L2", "black"),
        ("L3", "PL400-L3", "grey"),
        ("N", "PL400-N", "blue"),
        ("E", "PL400-E", "green"),
    )
    for rating, section, awg in ((400, 120.0, ""), (660, 0.0, "4/0")):
        for pole, connector, colour in colours:
            for length in (5, 10, 15, 25, 50):
                weight = round((6.6 if section else 8.5) * length + 1.2, 1)
                code = f"PW-CBL-PL{rating}-{pole}-{length}M"
                label = connector_label(connector if rating == 400 else "PL660-SET")
                if rating == 660:
                    label = f"Powerlock 660A {pole}"
                rows.append(
                    _unverified(
                        _base(
                            product_code=code,
                            product_name=f"Powerlock {rating}A {pole} {colour} tail {length} m",
                            brand="House Power",
                            item_type="PW-CABLE",
                            product_url=POWERLOCK_CATALOG,
                            mount_standard=label,
                            weight_kg=weight,
                            voltage_input=f"{rating} A",
                            key_specs=(
                                f"Single-pole Powerlock tail, line source to line drain, {pole} {colour}. "
                                f"European colour convention. Planning weight only."
                            ),
                            daily_rate=round(12 + length * 0.4, 2),
                            replacement_value=round(80 + weight * 6, 2),
                            inlet_connector="PL400-SET" if rating == 400 else "PL660-SET",
                            outlet_connector="PL400-SET" if rating == 400 else "PL660-SET",
                            cable_length_m=float(length),
                            conductor_section_mm2=float(section),
                            conductor_awg=awg,
                            current_rating_a=float(rating),
                            breaker_rating_a=float(rating),
                        )
                    )
                )
                # Record the pole on the name; structured ends stay the set code
                # because a tail is one pole of the set. Override inlet to the pole
                # for 400 A so filters can find L1/L2/L3/N/E.
                if rating == 400:
                    rows[-1]["inlet_connector"] = connector_label(connector)
                    rows[-1]["outlet_connector"] = connector_label(connector)
    return rows


def _source_products() -> list[dict]:
    rows = []

    def add(**kwargs):
        rows.append(_base(**kwargs))

    add(
        product_code="PW-HND-EU22I",
        product_name="Honda EU22i 2.2 kW inverter generator",
        brand="Honda Power",
        item_type="PW-GENERATOR",
        manufacturer_part_no="EU22i",
        part_number_source_url="https://www.honda.co.uk/industrial/products/generators/inverter/specifications.html",
        product_url="https://store.honda.co.uk/p/eu22i-2200w-portable-generator/11655251/",
        weight_kg=21.1,
        voltage_input="230 V single phase, 1800 W rated",
        key_specs="European EU22i inverter generator, 2.2 kW max, GXR120.",
        daily_rate=55.0,
        replacement_value=1095.0,
        inlet_connector="HARDWIRE",
        outlet_connector="SCHUKO",
        current_rating_a=7.8,
        breaker_rating_a=8.0,
    )
    add(
        product_code="PW-HND-EU30IS",
        product_name="Honda EU30iS 3.0 kW inverter generator",
        brand="Honda Power",
        item_type="PW-GENERATOR",
        manufacturer_part_no="EU30iS",
        part_number_source_url="https://store.honda.co.uk/p/eu30is-3000w-generator/11702825/",
        product_url="https://store.honda.co.uk/p/eu30is-3000w-generator/11702825/",
        weight_kg=61.2,
        voltage_input="230 V single phase, 2800 W rated",
        key_specs="European EU30iS inverter generator, electric start, GX200.",
        daily_rate=75.0,
        replacement_value=2880.0,
        inlet_connector="HARDWIRE",
        outlet_connector="CEE16-3P-230-6H",
        current_rating_a=12.2,
        breaker_rating_a=16.0,
    )
    add(
        product_code="PW-HND-EU70IS",
        product_name="Honda EU70iS 7.0 kW inverter generator",
        brand="Honda Power",
        item_type="PW-GENERATOR",
        manufacturer_part_no="EU70iS",
        part_number_source_url="https://store.honda.co.uk/p/eu70is-7000w-generator/11702826/",
        product_url="https://store.honda.co.uk/p/eu70is-7000w-generator/11702826/",
        weight_kg=118.1,
        voltage_input="230 V single phase, 5500 W rated",
        key_specs="European EU70iS inverter generator, GX390, electric start.",
        daily_rate=140.0,
        replacement_value=5810.0,
        inlet_connector="HARDWIRE",
        outlet_connector="CEE32-3P-230-6H",
        current_rating_a=23.9,
        breaker_rating_a=32.0,
    )

    gens = (
        ("PW-AGG-60KVA", "Aggreko 60 kVA Stage V silent generator", "Aggreko", "https://www.aggreko.com/en-gb/products/generators", 60, "CEE63-5P-400-6H", 1800),
        ("PW-AGG-100KVA", "Aggreko 100 kVA Stage V silent generator", "Aggreko", "https://www.aggreko.com/en-sg/products/generators/diesel/stage-v-generator-100-kva", 100, "PL400-SET", 2400),
        ("PW-AGG-200KVA", "Aggreko 200 kVA silent generator", "Aggreko", "https://www.aggreko.com/en-gb/products/generators", 200, "PL400-SET", 4200),
        ("PW-AGG-500KVA", "Aggreko 500 kVA silent generator", "Aggreko", "https://www.aggreko.com/en-gb/products/generators", 500, "PL660-SET", 9000),
        ("PW-AGG-1000KVA", "Aggreko 1000 kVA containerised generator", "Aggreko", "https://www.aggreko.com/en-gb/products/generators", 1000, "PL660-SET", 16000),
        ("PW-BRD-60KVA", "Bredenoord 60 kVA silent generator", "Bredenoord", "https://www.bredenoord.com/en/rental/generators/60-kva/", 60, "CEE63-5P-400-6H", 2100),
        ("PW-BRD-100KVA", "Bredenoord 100 kVA silent generator", "Bredenoord", "https://www.bredenoord.com/en/rental/generators/", 100, "PL400-SET", 2800),
        ("PW-BRD-200KVA", "Bredenoord 200 kVA silent generator", "Bredenoord", "https://www.bredenoord.com/en/rental/generators/", 200, "PL400-SET", 4200),
        ("PW-SDMO-R110", "Kohler-SDMO R110C5 110 kVA silent generator", "Kohler-SDMO", "https://www.kohler-sdmo.com", 110, "PL400-SET", 2600),
        ("PW-SDMO-R220", "Kohler-SDMO R220C5 220 kVA silent generator", "Kohler-SDMO", "https://www.kohler-sdmo.com", 220, "PL400-SET", 4100),
        ("PW-SDMO-R50", "Kohler-SDMO R50C5 50 kVA silent generator", "Kohler-SDMO", "https://www.kohler-sdmo.com", 50, "CEE63-5P-400-6H", 1600),
        ("PW-PRM-GPW", "Pramac GPW silent rental generator 100 kVA class", "Pramac", "https://www.pramac.com", 100, "CEE125-5P-400-6H", 2500),
        ("PW-PRM-60", "Pramac 60 kVA silent rental generator", "Pramac", "https://www.pramac.com", 60, "CEE63-5P-400-6H", 1900),
        ("PW-PRM-200", "Pramac 200 kVA silent rental generator", "Pramac", "https://www.pramac.com", 200, "PL400-SET", 4000),
        ("PW-ATC-QAS100", "Atlas Copco QAS 100 kVA silent generator", "Atlas Copco", "https://www.atlascopco.com/en-au/rental/promotions/power-generators", 100, "PL400-SET", 2700),
        ("PW-ATC-QAS200", "Atlas Copco QAS 200 kVA silent generator", "Atlas Copco", "https://www.atlascopco.com/en-au/rental/promotions/power-generators", 200, "PL400-SET", 4300),
        ("PW-ATC-QAS60", "Atlas Copco QAS 60 kVA silent generator", "Atlas Copco", "https://www.atlascopco.com/en-au/rental/promotions/power-generators", 60, "CEE63-5P-400-6H", 1900),
        ("PW-FGW-P110", "FG Wilson P110 110 kVA silent generator", "FG Wilson", "https://www.fgwilson.com", 110, "CEE125-5P-400-6H", 2550),
        ("PW-FGW-P60", "FG Wilson 60 kVA silent generator", "FG Wilson", "https://www.fgwilson.com", 60, "CEE63-5P-400-6H", 1850),
        ("PW-FGW-P200", "FG Wilson 200 kVA silent generator", "FG Wilson", "https://www.fgwilson.com", 200, "PL400-SET", 4100),
        ("PW-CUM-C150", "Cummins C150D6 150 kVA silent generator", "Cummins", "https://www.cummins.com", 150, "PL400-SET", 3400),
        ("PW-CUM-C500", "Cummins 500 kVA silent generator", "Cummins", "https://www.cummins.com", 500, "PL660-SET", 8800),
        ("PW-CUM-C60", "Cummins 60 kVA silent generator", "Cummins", "https://www.cummins.com", 60, "CEE63-5P-400-6H", 1850),
    )
    for code, name, brand, url, kva, outlet, weight in gens:
        add(
            **_unverified(
                dict(
                    product_code=code,
                    product_name=name,
                    brand=brand,
                    item_type="PW-GENERATOR",
                    product_url=url,
                    weight_kg=float(weight),
                    voltage_input=f"{kva} kVA 400 V three phase",
                    key_specs=f"Silenced rental genset, {kva} kVA class. Outlet recorded as the usual film tie-in; confirm the unit's panel on the job.",
                    daily_rate=round(80 + kva * 1.6, 2),
                    replacement_value=round(kva * 180, 2),
                    inlet_connector="HARDWIRE",
                    outlet_connector=outlet,
                    current_rating_a=round(kva * 1.44, 1),
                    breaker_rating_a=round(kva * 1.44, 1),
                )
            )
        )

    add(
        **_unverified(
            dict(
                product_code="PW-BLU-AC300",
                product_name="Bluetti AC300 + B300 battery power station",
                brand="Bluetti",
                item_type="PW-GEN-STATION",
                product_url="https://www.bluettipower.com/products/bluetti-ac300-b300",
                weight_kg=36.0,
                voltage_input="230 V, 3000 W, 3072 Wh",
                key_specs="Modular battery station for silent location power.",
                daily_rate=85.0,
                replacement_value=1699.0,
                inlet_connector="SCHUKO",
                outlet_connector="SCHUKO",
                current_rating_a=13.0,
                breaker_rating_a=16.0,
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-BLU-AC200L",
                product_name="Bluetti AC200L battery power station",
                brand="Bluetti",
                item_type="PW-GEN-STATION",
                product_url="https://www.bluettipower.com/products/ac200l-portable-power-station",
                weight_kg=28.0,
                voltage_input="2400 W, 2048 Wh",
                key_specs="Portable battery station.",
                daily_rate=55.0,
                replacement_value=1499.0,
                inlet_connector="SCHUKO",
                outlet_connector="SCHUKO",
                current_rating_a=10.0,
                breaker_rating_a=16.0,
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-BLU-EP500PRO",
                product_name="Bluetti EP500Pro battery power station",
                brand="Bluetti",
                item_type="PW-GEN-STATION",
                product_url="https://www.bluettipower.com/pages/ep500pro",
                weight_kg=83.0,
                voltage_input="3000 W, 5120 Wh",
                key_specs="Home-backup class battery station used for silent location power.",
                daily_rate=95.0,
                replacement_value=5499.0,
                inlet_connector="SCHUKO",
                outlet_connector="SCHUKO",
                current_rating_a=13.0,
                breaker_rating_a=16.0,
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-AGG-BESS45",
                product_name="Aggreko 45 kVA battery energy storage unit",
                brand="Aggreko",
                item_type="PW-GEN-STATION",
                product_url="https://www.aggreko.com/en-gb/products/energy-storage",
                weight_kg=1800.0,
                voltage_input="45 kVA battery storage",
                key_specs="Aggreko hire BESS, 45 kVA class, for silent or hybrid generator support.",
                daily_rate=220.0,
                replacement_value=45000.0,
                inlet_connector="CEE63-5P-400-6H",
                outlet_connector="CEE63-5P-400-6H",
                current_rating_a=63.0,
                breaker_rating_a=63.0,
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-PIX-POWERBASE",
                product_name="Pixii PowerBase battery storage unit",
                brand="Pixii",
                item_type="PW-GEN-STATION",
                product_url="https://www.pixii.com/products-landing-page/",
                weight_kg=8000.0,
                voltage_input="Modular BESS, container footprint",
                key_specs="Pixii PowerBase modular battery. Hired on some European jobs as silent site power.",
                daily_rate=650.0,
                replacement_value=180000.0,
                inlet_connector="BUSBAR",
                outlet_connector="BUSBAR",
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-PIX-POWERSHAPER",
                product_name="Pixii PowerShaper battery cabinet",
                brand="Pixii",
                item_type="PW-GEN-STATION",
                product_url="https://www.pixii.com/products-landing-page/",
                weight_kg=1200.0,
                voltage_input="Modular BESS cabinet",
                key_specs="Pixii PowerShaper modular battery cabinet.",
                daily_rate=280.0,
                replacement_value=60000.0,
                inlet_connector="BUSBAR",
                outlet_connector="BUSBAR",
            )
        )
    )
    add(
        **_unverified(
            dict(
                product_code="PW-PIX-HOME",
                product_name="Pixii Home battery unit",
                brand="Pixii",
                item_type="PW-GEN-STATION",
                product_url="https://www.pixii.com/products-landing-page/",
                weight_kg=90.0,
                voltage_input="Modular battery",
                key_specs="Pixii Home battery unit.",
                daily_rate=40.0,
                replacement_value=4000.0,
                inlet_connector="SCHUKO",
                outlet_connector="SCHUKO",
            )
        )
    )

    grids = (
        ("PW-GRD-COFFRET-MONO", "Coffret de chantier monophase Enedis", "Coffret de chantier", "https://coffretdechantier.pro/location-coffret-de-chantier/8-location-coffret-monophase-3-6-9-12-kva-location-compteur-de-chantier-monophase-pour-des-installations-de-faibles-a-moyennes-pui.html", "SCHUKO", 16, 18),
        ("PW-GRD-COFFRET-TRI", "Coffret de chantier triphase 18-36 kVA Enedis", "Coffret de chantier", "https://coffretdechantier.pro/location-coffret-de-chantier-enedis-triphase/10-location-coffret-triphase-18-24-36-kva-location-coffret-de-chantier-triphase-complet-et-pret-a-etre-raccorde-coffret-dune-puissa.html", "CEE63-5P-400-6H", 63, 42),
        ("PW-GRD-FORAIN-63", "Coffret forain 63 A for temporary Enedis supply", "Coffret de chantier", "https://www.loxam.fr/p/armoire-de-comptage/039-0025-010617", "MAR-DSN6-63-5P", 63, 85),
        ("PW-GRD-FORAIN-125", "Armoire foraine 125 A / tarif jaune", "Coffret de chantier", "https://www.loxam.fr/p/armoire-de-comptage/039-0025-010617", "CEE125-5P-400-6H", 125, 140),
        ("PW-GRD-ESB-TBC", "ESB Networks temporary builders supply cabinet", "ESB Networks", "https://www.esbnetworks.ie/docs/default-source/publications/basis-of-charges-for-connection-to-the-distribution-system.pdf", "CEE32-5P-400-6H", 32, 35),
        ("PW-GRD-UK-TIE", "UK building tie-in distro", "House Power", "https://www.lexproducts.com", "CEE125-5P-400-6H", 125, 28),
        ("PW-GRD-US-TIE", "US building tie-in Camlok tails", "House Power", "https://www.lexproducts.com", "CAM16-SET", 400, 40),
        ("PW-GRD-ESB-63", "ESB Networks 63 A temporary site cabinet", "ESB Networks", "https://www.esbnetworks.ie/docs/default-source/publications/basis-of-charges-for-connection-to-the-distribution-system.pdf", "CEE63-5P-400-6H", 63, 48),
        ("PW-GRD-ESB-BOARD", "ESB Networks temporary site distribution board", "ESB Networks", "https://www.esbnetworks.ie/docs/default-source/publications/electrical-services-guidebook-for-housing-schemes96bf505f-4d12-4287-9c6d-ce0fa35a5b46.pdf", "CEE32-5P-400-6H", 32, 22),
    )
    for code, name, brand, url, outlet, amps, weight in grids:
        add(
            **_unverified(
                dict(
                    product_code=code,
                    product_name=name,
                    brand=brand,
                    item_type="PW-GRID",
                    product_url=url,
                    weight_kg=float(weight),
                    voltage_input=f"{amps} A temporary supply",
                    key_specs="Temporary grid connection equipment. The utility meter or connection itself is arranged with the network operator.",
                    daily_rate=round(25 + amps * 0.4, 2),
                    replacement_value=round(400 + amps * 12, 2),
                    inlet_connector="HARDWIRE",
                    outlet_connector=outlet,
                    current_rating_a=float(amps),
                    breaker_rating_a=float(amps),
                )
            )
        )
    return rows


def _distro_products() -> list[dict]:
    specs = (
        ("PW-DST-63-P17", "63 A distro, P17 in, RCD outlets", "CEE63-5P-400-6H", "CEE16-3P-230-6H", 63, 22),
        ("PW-DST-63-MAR", "63 A distro, Marechal DSN6 in, RCD outlets", "MAR-DSN6-63-5P", "CEE16-3P-230-6H", 63, 24),
        ("PW-DST-125-P17", "125 A distro, P17 in, RCBO outlets", "CEE125-5P-400-6H", "CEE32-5P-400-6H", 125, 38),
        ("PW-DST-125-PL", "125 A distro, Powerlock in, P17 outlets", "PL400-SET", "CEE125-5P-400-6H", 125, 48),
        ("PW-DST-250", "250 A distro, Powerlock in, 125 A outlets", "PL400-SET", "CEE125-5P-400-6H", 250, 72),
        ("PW-DST-400", "400 A distro, Powerlock in, 250 A and 125 A outlets", "PL400-SET", "PL400-SET", 400, 110),
        ("PW-DST-SPIDER", "Spider box, 32 A P17 in, RCD socket outlets", "CEE32-5P-400-6H", "SCHUKO", 32, 9),
        ("PW-DST-LUNCH", "Lunch-box distro, 63 A P17 in, 16 A outlets", "CEE63-5P-400-6H", "CEE16-3P-230-6H", 63, 14),
        ("PW-DST-MILK", "Milk-crate distro, 32 A in, Schuko and P17 16 A", "CEE32-5P-400-6H", "SCHUKO", 32, 11),
        ("PW-DST-US-CAM", "US Camlok distro, Bates and NEMA outlets", "CAM16-SET", "BATES20", 400, 95),
    )
    rows = []
    for code, name, inlet, outlet, amps, weight in specs:
        rows.append(
            _unverified(
                _base(
                    product_code=code,
                    product_name=name,
                    brand="House Power",
                    item_type="PW-DISTRO",
                    product_url="https://www.lexproducts.com",
                    weight_kg=float(weight),
                    voltage_input=f"{amps} A",
                    key_specs=f"Distribution with RCD or RCBO protection. Inlet and outlet connectors are structured fields.",
                    daily_rate=round(20 + amps * 0.25, 2),
                    replacement_value=round(600 + amps * 8, 2),
                    inlet_connector=inlet,
                    outlet_connector=outlet,
                    current_rating_a=float(amps),
                    breaker_rating_a=float(amps),
                )
            )
        )
    extras = (
        ("PW-ETH-ROD", "Earth rod", "PW-EARTH", 4.5, "HARDWIRE", "HARDWIRE"),
        ("PW-ETH-LEAD", "Earth lead 6 mm2 5 m", "PW-EARTH", 1.4, "HARDWIRE", "HARDWIRE"),
        ("PW-ETH-CLAMP", "Earth rod clamp", "PW-EARTH", 0.3, "HARDWIRE", "HARDWIRE"),
        ("PW-ETH-BOND", "Equipotential bonding leads", "PW-EARTH", 4.0, "HARDWIRE", "HARDWIRE"),
        ("PW-TST-PHASE", "Phase rotation tester", "PW-TEST", 0.6, "CEE16-5P-400-6H", "CEE16-5P-400-6H"),
        ("PW-TST-METER", "Three-phase power meter", "PW-TEST", 2.4, "HARDWIRE", "HARDWIRE"),
        ("PW-TST-LINE", "Line tester and proving unit", "PW-TEST", 0.8, "SCHUKO", "SCHUKO"),
        ("PW-RMP-CROSS", "Cable crossover protector", "PW-EARTH", 12.0, "HARDWIRE", "HARDWIRE"),
    )
    for code, name, itype, weight, inlet, outlet in extras:
        rows.append(
            _unverified(
                _base(
                    product_code=code,
                    product_name=name,
                    brand="House Power",
                    item_type=itype,
                    product_url="https://www.lexproducts.com",
                    weight_kg=weight,
                    key_specs=name,
                    daily_rate=12.0,
                    replacement_value=180.0,
                    inlet_connector=inlet,
                    outlet_connector=outlet,
                )
            )
        )
        if code == "PW-ETH-LEAD":
            rows[-1]["cable_length_m"] = 5.0
            rows[-1]["conductor_section_mm2"] = 6.0
            rows[-1]["key_specs"] = (
                "Copper earth lead, 6 mm2, 5 m. Honda manuals ask for copper of the same or larger "
                "diameter than the appliance cord; they do not specify a rod length."
            )
    return rows


ADAPTERS = (
    ("PW-ADP-MAR63-P17", "Marechal DSN6 63 A to P17 63 A adapter", "MAR-DSN6-63-5P", "CEE63-5P-400-6H", 63),
    ("PW-ADP-P17-MAR63", "P17 63 A to Marechal DSN6 63 A adapter", "CEE63-5P-400-6H", "MAR-DSN6-63-5P", 63),
    ("PW-ADP-P1732-3X16", "P17 32 A three-phase to 3x 16 A single-phase", "CEE32-5P-400-6H", "CEE16-3P-230-6H", 32),
    ("PW-ADP-PL-P17125", "Powerlock 400 A to P17 125 A adapter", "PL400-SET", "CEE125-5P-400-6H", 125),
    ("PW-ADP-SOCA-T1", "Socapex 19-pin to 6x TRUE1 breakout", "SOCA19", "TRUE1", 16),
    ("PW-ADP-SOCA-SCH", "Socapex 19-pin to 6x Schuko breakout", "SOCA19", "SCHUKO", 16),
    ("PW-ADP-CAM-BATES", "Camlok to Bates 20 A breakout", "CAM16-SET", "BATES20", 100),
    ("PW-ADP-CAM-L2130", "Camlok to NEMA L21-30 breakout", "CAM16-SET", "NEMA-L21-30", 30),
    ("PW-ADP-P17-SCH", "P17 16 A to Schuko adapter", "CEE16-3P-230-6H", "SCHUKO", 16),
    ("PW-ADP-P17-E", "P17 16 A to CEE 7/5 Type E adapter", "CEE16-3P-230-6H", "CEE75", 16),
    ("PW-ADP-P17-UK", "P17 16 A to BS 1363 adapter", "CEE16-3P-230-6H", "BS1363", 13),
    ("PW-ADP-P17-546", "P17 16 A to BS 546 15 A adapter", "CEE16-3P-230-6H", "BS546-15", 15),
    ("PW-ADP-T1-SCH", "TRUE1 to Schuko adapter", "TRUE1", "SCHUKO", 16),
    ("PW-ADP-T1-PCON", "TRUE1 to powerCON adapter", "TRUE1", "POWERCON", 16),
    ("PW-ADP-MAR32-P17", "Marechal DSN3 32 A to P17 32 A adapter", "MAR-DSN3-32-5P", "CEE32-5P-400-6H", 32),
    ("PW-ADP-P17125-63", "P17 125 A to P17 63 A adapter", "CEE125-5P-400-6H", "CEE63-5P-400-6H", 63),
    ("PW-ADP-HART-SOCA", "Harting 16-pin to Socapex adapter", "HARTING-16", "SOCA19", 16),
    ("PW-ADP-WIE-SCH", "Wieland GST18 to Schuko adapter", "WIELAND", "SCHUKO", 16),
    ("PW-ADP-HUB-L630", "Hubbell locking to NEMA L6-30 adapter", "HUBBELL", "NEMA-L6-30", 30),
    ("PW-ADP-BATES60", "Bates 60 A to Bates 20 A breakout", "BATES60", "BATES20", 60),
    ("PW-ADP-BATES100", "Bates 100 A to Bates 60 A adapter", "BATES100", "BATES60", 100),
    ("PW-ADP-L1430", "NEMA L14-30 to 2x NEMA 5-20", "NEMA-L14-30", "NEMA-5-20", 30),
    ("PW-ADP-546-5", "BS 546 15 A to BS 546 5 A adapter", "BS546-15", "BS546-5", 5),
    ("PW-ADP-P1732-1P", "P17 32 A 230 V to P17 16 A adapter", "CEE32-3P-230-6H", "CEE16-3P-230-6H", 16),
)


def _adapter_products() -> list[dict]:
    rows = []
    for code, name, inlet, outlet, amps in ADAPTERS:
        rows.append(
            _unverified(
                _base(
                    product_code=code,
                    product_name=name,
                    brand="House Power",
                    item_type="PW-ADAPTER",
                    product_url="https://marechal.com" if "MAR" in inlet or "Marechal" in name else "https://www.mennekes.org",
                    weight_kg=1.8,
                    voltage_input=f"{amps} A",
                    key_specs=f"Adapter or breakout. Inlet {connector_label(inlet)}; outlet {connector_label(outlet)}.",
                    daily_rate=8.0,
                    replacement_value=140.0,
                    inlet_connector=inlet,
                    outlet_connector=outlet,
                    current_rating_a=float(amps),
                    breaker_rating_a=float(amps),
                )
            )
        )
    return rows


CONNECTOR_BODIES = (
    ("PW-MAR-DSN1-SKT", "Maréchal DSN1 20 A socket-outlet 3P+N+E", "6114017", "MAR-DSN1-20-5P", "https://marechal.com"),
    ("PW-MAR-DSN3-SKT", "Maréchal DSN3 32 A socket-outlet 3P+N+E", "6134017", "MAR-DSN3-32-5P", "https://marechal.com"),
    ("PW-MAR-DSN6-SKT", "Maréchal DSN6 63 A socket-outlet 3P+N+E", "6164017", "MAR-DSN6-63-5P", "https://marechal.com/en/product/decontactor-63-a-1000-v-watertight-ip66-ip67-ip69-robust-ik09-ik10-poly-metal/"),
    ("PW-MAR-DSN6-INL", "Maréchal DSN6 63 A inlet 3P+N+E", "6168017", "MAR-DSN6-63-5P", "https://marechal.com/en/product/decontactor-63-a-1000-v-watertight-ip66-ip67-ip69-robust-ik09-ik10-poly-metal/"),
    ("PW-MAR-DS6-SKT", "Maréchal DS6 90 A socket-outlet 3P+N+E", "3164017", "MAR-DS6-90-5P", "https://marechal.com/en/product/decontactor-90-a-1000-v-watertight-ip66-ip67-robust-ik09-poly-metal/"),
    ("PW-MAR-DS9-SKT", "Maréchal DS9 150 A socket-outlet 3P+N+E", "3194017", "MAR-DS9-150-5P", "https://marechal.com/en/product/decontactor-150-a-1000-v-watertight-ip66-ip67-ip69-robust-ik09-poly-metal/"),
    ("PW-MAR-DS2-SKT", "Maréchal DS2 250 A socket-outlet", "3924017", "MAR-DS2-250-4P", "https://marechal.com/en/product/decontactor-250-a-1000-v-watertight-ip66-ip67-robust-ik10-metal/"),
    ("PW-NEU-TRUE1", "Neutrik powerCON TRUE1 TOP female NAC3FX-W-TOP", "NAC3FX-W-TOP", "TRUE1", "https://www.neutrik.com/en/product/nac3fx-w-top"),
    ("PW-NEU-TRUE1M", "Neutrik powerCON TRUE1 TOP male NAC3MX-W-TOP", "NAC3MX-W-TOP", "TRUE1", "https://www.neutrik.com/en/product/nac3mx-w-top"),
    ("PW-NEU-PCON", "Neutrik powerCON female NAC3FCA", "NAC3FCA", "POWERCON", "https://www.neutrik.com/en/product/nac3fca"),
)


def _connector_products() -> list[dict]:
    rows = []
    for code, name, mpn, connector, url in CONNECTOR_BODIES:
        source = MARECHAL_CATALOG if mpn.isdigit() else url
        rows.append(
            _base(
                product_code=code,
                product_name=name,
                brand="Maréchal Electric" if code.startswith("PW-MAR") else "Neutrik",
                item_type="PW-ADAPTER",
                manufacturer_part_no=mpn,
                part_number_source_url=source,
                product_url=url,
                weight_kg=0.8,
                key_specs=f"Connector body. Order code {mpn}.",
                daily_rate=4.0,
                replacement_value=90.0,
                inlet_connector=connector,
                outlet_connector=connector,
            )
        )
    rows.append(
        _unverified(
            _base(
                product_code="PW-PL-400-L1",
                product_name="ITT Cannon Powerlock 400 A line source L1",
                brand="ITT Cannon",
                item_type="PW-ADAPTER",
                product_url=POWERLOCK_CATALOG,
                weight_kg=0.7,
                key_specs="Powerlock 400 A single-pole connector. Catalogue shows the ordering scheme; a job-specific order code is not assumed.",
                daily_rate=6.0,
                replacement_value=85.0,
                inlet_connector="PL400-L1",
                outlet_connector="PL400-L1",
                current_rating_a=400.0,
            )
        )
    )
    rows.append(
        _unverified(
            _base(
                product_code="PW-PL-400-N",
                product_name="ITT Cannon Powerlock 400 A line source neutral",
                brand="ITT Cannon",
                item_type="PW-ADAPTER",
                product_url=POWERLOCK_CATALOG,
                weight_kg=0.7,
                key_specs="Powerlock 400 A neutral connector. Order code depends on gland and contact.",
                daily_rate=6.0,
                replacement_value=85.0,
                inlet_connector="PL400-N",
                outlet_connector="PL400-N",
                current_rating_a=400.0,
            )
        )
    )
    rows.append(
        _unverified(
            _base(
                product_code="PW-PL-660-L1",
                product_name="ITT Cannon Powerlock 660 A line source L1",
                brand="ITT Cannon",
                item_type="PW-ADAPTER",
                product_url=POWERLOCK_CATALOG,
                weight_kg=0.9,
                key_specs="Powerlock 660 A single-pole connector.",
                daily_rate=8.0,
                replacement_value=110.0,
                inlet_connector="PL660-SET",
                outlet_connector="PL660-SET",
                current_rating_a=660.0,
            )
        )
    )
    return rows


def _kit_products() -> list[dict]:
    kits = (
        ("PW-KIT-EU70-LOC", "Small location package Honda EU70iS distro P17 16A", 180.0),
        ("PW-KIT-FR-COFFRET", "France location coffret de chantier Marechal 63A", 260.0),
        ("PW-KIT-100KVA", "100 kVA silent genny Powerlock 125A distro", 520.0),
        ("PW-KIT-STUDIO-400", "Studio tie-in Powerlock 400A", 480.0),
        ("PW-KIT-US-TUNG", "US tungsten package Camlok and Bates", 390.0),
    )
    rows = []
    for code, name, rate in kits:
        rows.append(
            _unverified(
                _base(
                    product_code=code,
                    product_name=name,
                    brand="House Power",
                    item_type="PW-DISTRO",
                    product_url="https://www.lexproducts.com",
                    weight_kg=0.0,
                    key_specs="Power department package. Contents are the set bill of materials.",
                    daily_rate=rate,
                    replacement_value=rate * 20,
                    inlet_connector="HARDWIRE",
                    outlet_connector="HARDWIRE",
                )
            )
        )
    return rows


POWER_GEAR_PRODUCTS = tuple(
    _cable_products()
    + _source_products()
    + _distro_products()
    + _adapter_products()
    + _connector_products()
    + _kit_products()
)

POWER_SET_CONTENTS = {
    "PW-KIT-EU70-LOC": (
        {"component_product": "PW-HND-EU70IS", "qty": 1, "is_primary": 1, "notes": "Honda EU70iS"},
        {"component_product": "PW-DST-SPIDER", "qty": 1, "is_primary": 0, "notes": "32 A spider distro"},
        {"component_product": "PW-CBL-P17-16-1P-25M", "qty": 4, "is_primary": 0, "notes": "P17 16 A 25 m"},
        {"component_product": "PW-CBL-SCHUKO-10M", "qty": 4, "is_primary": 0, "notes": "Schuko 10 m"},
        {"component_product": "PW-ETH-ROD", "qty": 1, "is_primary": 0, "notes": "Earth rod"},
        {"component_product": "PW-RMP-CROSS", "qty": 2, "is_primary": 0, "notes": "Cable crossover"},
    ),
    "PW-KIT-FR-COFFRET": (
        {"component_product": "PW-GRD-COFFRET-TRI", "qty": 1, "is_primary": 1, "notes": "Coffret de chantier triphase"},
        {"component_product": "PW-CBL-MAR-DSN6-25M", "qty": 2, "is_primary": 0, "notes": "Marechal 63 A feeder"},
        {"component_product": "PW-DST-63-MAR", "qty": 1, "is_primary": 0, "notes": "63 A Marechal distro"},
        {"component_product": "PW-ADP-MAR63-P17", "qty": 1, "is_primary": 0, "notes": "Marechal to P17"},
        {"component_product": "PW-CBL-P17-16-1P-25M", "qty": 6, "is_primary": 0, "notes": "P17 16 A tails"},
        {"component_product": "PW-ETH-ROD", "qty": 1, "is_primary": 0, "notes": "Earth rod"},
    ),
    "PW-KIT-100KVA": (
        {"component_product": "PW-AGG-100KVA", "qty": 1, "is_primary": 1, "notes": "100 kVA silent genset"},
        {"component_product": "PW-CBL-PL400-L1-15M", "qty": 1, "is_primary": 0, "notes": "Powerlock L1"},
        {"component_product": "PW-CBL-PL400-L2-15M", "qty": 1, "is_primary": 0, "notes": "Powerlock L2"},
        {"component_product": "PW-CBL-PL400-L3-15M", "qty": 1, "is_primary": 0, "notes": "Powerlock L3"},
        {"component_product": "PW-CBL-PL400-N-15M", "qty": 1, "is_primary": 0, "notes": "Powerlock N"},
        {"component_product": "PW-CBL-PL400-E-15M", "qty": 1, "is_primary": 0, "notes": "Powerlock E"},
        {"component_product": "PW-DST-125-PL", "qty": 1, "is_primary": 0, "notes": "125 A distro"},
        {"component_product": "PW-ETH-BOND", "qty": 1, "is_primary": 0, "notes": "Bonding kit"},
    ),
    "PW-KIT-STUDIO-400": (
        {"component_product": "PW-DST-400", "qty": 1, "is_primary": 1, "notes": "400 A studio distro"},
        {"component_product": "PW-CBL-PL400-L1-25M", "qty": 2, "is_primary": 0, "notes": "Powerlock L1 feeder"},
        {"component_product": "PW-CBL-PL400-L2-25M", "qty": 2, "is_primary": 0, "notes": "Powerlock L2 feeder"},
        {"component_product": "PW-CBL-PL400-L3-25M", "qty": 2, "is_primary": 0, "notes": "Powerlock L3 feeder"},
        {"component_product": "PW-CBL-PL400-N-25M", "qty": 2, "is_primary": 0, "notes": "Powerlock N feeder"},
        {"component_product": "PW-CBL-PL400-E-25M", "qty": 2, "is_primary": 0, "notes": "Powerlock E feeder"},
        {"component_product": "PW-TST-PHASE", "qty": 1, "is_primary": 0, "notes": "Phase rotation"},
        {"component_product": "PW-TST-METER", "qty": 1, "is_primary": 0, "notes": "Power meter"},
    ),
    "PW-KIT-US-TUNG": (
        {"component_product": "PW-DST-US-CAM", "qty": 1, "is_primary": 1, "notes": "Camlok distro"},
        {"component_product": "PW-CBL-CAMLOK-25M", "qty": 1, "is_primary": 0, "notes": "4/0 banded feeder"},
        {"component_product": "PW-ADP-CAM-BATES", "qty": 2, "is_primary": 0, "notes": "Camlok to Bates"},
        {"component_product": "PW-CBL-BATES20-15M", "qty": 8, "is_primary": 0, "notes": "Bates 20 A"},
        {"component_product": "PW-CBL-BATES60-25M", "qty": 2, "is_primary": 0, "notes": "Bates 60 A"},
        {"component_product": "PW-GRD-US-TIE", "qty": 1, "is_primary": 0, "notes": "US tie-in kit"},
    ),
}

POWER_KITS = (
    {
        "kit_code": "KIT-PWR-EU70",
        "kit_name": "Small location package (Honda EU70iS + distro + P17 16A cables)",
        "category": "Power & Distro",
        "description": "Honda EU70iS, spider distro, P17 16 A and Schuko lines, earth rod, crossovers.",
        "package_product": "PW-KIT-EU70-LOC",
    },
    {
        "kit_code": "KIT-PWR-FR",
        "kit_name": "France location: coffret de chantier + Marechal 63A feeders + distro",
        "category": "Power & Distro",
        "description": "Enedis coffret de chantier, Marechal 63 A feeders, distro, P17 tails.",
        "package_product": "PW-KIT-FR-COFFRET",
    },
    {
        "kit_code": "KIT-PWR-100KVA",
        "kit_name": "100 kVA silent genny + Powerlock + 125A distro",
        "category": "Power & Distro",
        "description": "100 kVA silent generator, Powerlock tails, 125 A distro, bonding.",
        "package_product": "PW-KIT-100KVA",
    },
    {
        "kit_code": "KIT-PWR-STUDIO400",
        "kit_name": "Studio tie-in Powerlock 400A",
        "category": "Power & Distro",
        "description": "400 A Powerlock studio tie-in with feeders, phase rotation, and meter.",
        "package_product": "PW-KIT-STUDIO-400",
    },
    {
        "kit_code": "KIT-PWR-US-TUNG",
        "kit_name": "US tungsten package with Camlok + Bates",
        "category": "Power & Distro",
        "description": "Camlok distro, 4/0 feeder, Bates breakouts and lines, US tie-in.",
        "package_product": "PW-KIT-US-TUNG",
    },
)


EXISTING_CONNECTORS = {
    "CAT-HND-EU2200I": ("HARDWIRE", "NEMA-5-20"),
    "CAT-HND-EU7000IS": ("HARDWIRE", "NEMA-L14-30"),
    "CAT-HND-EU3200I": ("HARDWIRE", "NEMA-5-20"),
    "CAT-ECF-DELTAPROU": ("NEMA-L14-30", "NEMA-5-20"),
    "PW-LEX-63ADISTRO": ("CEE63-5P-400-6H", "CEE16-3P-230-6H"),
    "PW-LEX-32ALUNCH": ("CEE32-5P-400-6H", "CEE16-3P-230-6H"),
    "PW-LEX-SOCA30M": ("SOCA19", "SOCA19"),
    "PW-LEX-SOCABRK": ("SOCA19", "TRUE1"),
    "PW-LEX-T1-20M": ("TRUE1", "TRUE1"),
    "PW-IGD-ONEMAX": ("SCHUKO", "SCHUKO"),
    "PW-IGD-LINK": ("SCHUKO", "SCHUKO"),
    "PW-ECF-DELTA2MAX": ("SCHUKO", "SCHUKO"),
    "PW-ECF-DELTAPRO3": ("SCHUKO", "SCHUKO"),
    "CAT-DOM-PLB40": ("HARDWIRE", "HARDWIRE"),
    "PW-IGD-ONERACK": ("SCHUKO", "SCHUKO"),
    "PW-IGD-ONEMAX-UNIT": ("SCHUKO", "SCHUKO"),
}
