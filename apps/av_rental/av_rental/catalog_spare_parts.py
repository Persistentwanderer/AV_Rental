"""Spare / replacement parts for every catalogue SKU.

Verified manufacturer part numbers include a source URL. Unverified parts keep
`manufacturer_part_no` empty and `part_number_unverified=1`.
"""

from __future__ import annotations

from av_rental import catalog


def _sp(
    name: str,
    mpn: str = "",
    source_url: str = "",
    qty: float = 1,
    kind: str = "Replacement",
    notes: str = "",
    unverified: int | None = None,
) -> dict:
    verified = bool((mpn or "").strip()) and bool((source_url or "").strip())
    flag = 0 if verified else 1
    if unverified is not None:
        flag = int(unverified)
    if flag:
        mpn = (mpn or "").strip() if verified else ""
    return {
        "part_name": name,
        "manufacturer_part_no": (mpn or "").strip(),
        "part_number_unverified": flag,
        "source_url": (source_url or "").strip(),
        "qty": qty,
        "spare_kind": kind,
        "notes": notes or ("part_number_unverified" if flag else ""),
    }


# Explicit verified (or named-unverified) spare lists for flagship SKUs.
EXPLICIT_SPARES: dict[str, tuple[dict, ...]] = {
    "LT-ARRI-S60C": (
        _sp("SkyPanel S60/S120 PSU (black)", "L2.0012492", "https://www.arri.com/en/lighting/led/skypanel/L2.0012492", kind="Power"),
        _sp("Standard Diffusion S60-C", "L2.0003345", "https://www.arri.com/en/lighting/led-panel-lights/skypanel-classic/accessories/diffusion-intensifier", kind="Optic / Diffusion"),
        _sp("Heavy Diffusion S60", "L2.0003903", "https://www.arri.com/en/lighting/led-panel-lights/skypanel-classic/accessories/diffusion-intensifier", kind="Optic / Diffusion"),
        _sp("Lite Diffusion S60", "L2.0003904", "https://www.arri.com/en/lighting/led-panel-lights/skypanel-classic/accessories/diffusion-intensifier", kind="Optic / Diffusion"),
        _sp("SkyPanel DC Cable 3 m XLR", "L2.0007493", "https://www.arri.com/resource/blob/31270/f7ca9679c72b62e79b30c2edae4f94a4/80-0008406-arri-skypanel-accessories-guide-en-data.pdf", kind="Cable"),
        _sp("Mains Cable 3 m powerCON TRUE1 Schuko", "L2.0007516", "https://www.arri.com/resource/blob/31270/f7ca9679c72b62e79b30c2edae4f94a4/80-0008406-arri-skypanel-accessories-guide-en-data.pdf", kind="Cable"),
        _sp("4-leaf barndoor S60", "L2.0007530", "https://www.arri.com/resource/blob/389042/3118cf5bae1816dca592dfe62ef93878/arri-lighting-americas-product-catalog-data.pdf", kind="Accessory"),
    ),
    "LT-ARRI-S30C": (
        _sp("SkyPanel S30 PSU (black)", "L2.0007886", "https://www.arri.com/en/lighting/accessories/other-accessories", kind="Power"),
        _sp("Standard Diffusion S30-C", "L2.0007325", "https://www.arri.com/en/lighting/led-panel-lights/skypanel-classic/accessories/diffusion-intensifier", kind="Optic / Diffusion"),
        _sp("SkyPanel DC Cable 3 m XLR", "L2.0007493", "https://www.arri.com/resource/blob/31270/f7ca9679c72b62e79b30c2edae4f94a4/80-0008406-arri-skypanel-accessories-guide-en-data.pdf", kind="Cable"),
    ),
    "CAM-ARRI-ALEXA35": (
        _sp("MVF-2 Multi Viewfinder", "K2.0020916", "https://shop.arri.com/MVF-2-Viewfinder-Set/K0.0042899", kind="Accessory"),
        _sp("Cable VF Right Angle 0.5 m", "K2.0042857", "https://shop.arri.com/Cable-VF-Right-Angle-0.5m-1.5ft/K2.0042857", kind="Cable"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "CAM-ARRI-MINILF": (
        _sp("MVF-2 Multi Viewfinder", "K2.0020916", "https://shop.arri.com/MVF-2-Viewfinder-Set/K0.0042899", kind="Accessory"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "EVF-ARRI-MVF2": (
        _sp("Cable VF Right Angle 0.5 m", "K2.0042857", "https://shop.arri.com/Cable-VF-Right-Angle-0.5m-1.5ft/K2.0042857", kind="Cable"),
        _sp("Cable VF 0.5 m", "K2.0023943", "https://o-video.co.uk/products/arri-k2-0023943", kind="Cable"),
    ),
    "LT-APU-LS600DPRO": (
        _sp("LS 600d Pro Control Box", "AS00060057", "https://aputure.com/en-US/products/ls-600d-pro-control-box?Style=V-Mount", kind="Power"),
        _sp("LS 600d Pro Lamp Head", "AS00060058", "https://www.kennedywebster.com/collections/aputure-light-storm", kind="Replacement"),
        _sp("LS 600 Series 5-Pin Head Cable 7.5 m", "APP0126A31", "https://aputure.com/en-US/products/ls-600-series-5-pin-weatherproof-head-cable", kind="Cable"),
        _sp("LS 600d Pro rolling case", "AS0006028G", "https://www.kennedywebster.com/collections/aputure-light-storm", kind="Case / Foam"),
    ),
    "LT-APU-LS600XPRO": (
        _sp("LS 600x Pro Control Box", "AS00060059", "https://www.kennedywebster.com/collections/aputure-light-storm", kind="Power"),
        _sp("LS 600x Pro Lamp Head", "AS0006005A", "https://www.kennedywebster.com/collections/aputure-light-storm", kind="Replacement"),
        _sp("LS 600 Series 5-Pin Head Cable 7.5 m", "APP0126A31", "https://aputure.com/en-US/products/ls-600-series-5-pin-weatherproof-head-cable", kind="Cable"),
    ),
    "LT-AST-TITAN-FP1": (
        _sp("Titan Tube FP1 battery pack", "FP1-BAT", "https://wirelessfilmlights.com/wfl-store/parts/astera-fp1-titan-battery/", kind="Power"),
        _sp("Titan Tube PowerBox", "FP1-PWB", "https://www.bbplight.nl/contents/en-us/d8187_Astera-Sturing.html", kind="Power"),
        _sp("Titan charging case separating foam", "FP1-CHRCSE-SPF", "https://www.bekafun.com/en/producer/1934777/Astera/priceList?page=2", kind="Case / Foam"),
    ),
    "LT-AST-TITAN-KIT8": (
        _sp("Titan charging case for 8 tubes", "FP1-CHRCSE", "https://www.bbplight.nl/contents/en-us/d8187_Astera-Sturing.html", kind="Case / Foam"),
        _sp("Set of 8 DC charging cables", "FP1-CHRCSE-SCS", "https://www.bekafun.com/en/producer/1934777/Astera/priceList?page=2", kind="Cable"),
        _sp("Titan Tube FP1 battery pack", "FP1-BAT", "https://wirelessfilmlights.com/wfl-store/parts/astera-fp1-titan-battery/", qty=8, kind="Power"),
        _sp("Titan charging case inner foam set", "FP1-CHRCSE-F-COMP", "https://www.bekafun.com/en/producer/1934777/Astera/priceList?page=2", kind="Case / Foam"),
    ),
    "PW-AB-DIONICXT-KIT": (
        _sp("Dionic XT 150 V-Mount battery", "8675-0128", "https://www.antonbauer.com/en/product-category/cine/cine-batteries/", qty=4, kind="Power"),
        _sp("LP4 V-Mount quad charger", "8475-0128", "https://www.fullcompass.com/common/files/61252-86750128UserGuide.pdf", kind="Power"),
    ),
    "PW-AB-XT150V": (
        _sp("LP4 V-Mount quad charger", "8475-0128", "https://www.fullcompass.com/common/files/61252-86750128UserGuide.pdf", kind="Power"),
        _sp("P-Tap charger", "8475-0142", "https://www.canford.co.uk/Products/59-8061_ANTON-BAUER-P-TAP-CHARGER-For-14V-batteries", kind="Power"),
    ),
    "LNS-ARRI-SIGP-SET6": (
        _sp("Signature Prime 18mm T1.8 M", "KK.0019191", "https://shop.arri.com/ARRI-Signature-Prime-18-T1.8-M/KK.0019191", kind="Replacement"),
        _sp("Signature Prime 25mm T1.8 M", "KK.0019196", "https://www.arri.com/en/cine-lenses/signature-lenses/signature-primes-zooms/signature-primes", kind="Replacement"),
        _sp("Signature Prime 35mm T1.8 M", "KK.0019102", "https://shop.arri.com/ARRI-Signature-Prime-35-T1.8-M/KK.0019102", kind="Replacement"),
        _sp("Signature Prime 47mm T1.8 M", "KK.0019105", "https://shop.arri.com/ARRI-Signature-Prime-47-T1.8-M/KK.0019105", kind="Replacement"),
        _sp("Signature Prime 75mm T1.8 M", "KK.0019107", "https://shop.arri.com/ARRI-Signature-Prime-75-T1.8-M/KK.0019107", kind="Replacement"),
        _sp("Signature Prime 125mm T1.8 M", "KK.0019109", "https://www.arri.com/en/cine-lenses/signature-lenses/signature-primes-zooms/signature-primes", kind="Replacement"),
        _sp("Front lens cap 114mm", kind="Accessory", notes="Replacement 114mm front cap"),
        _sp("PL/LPL rear cap", kind="Accessory"),
    ),
    "LC-CHM-MQ500": (
        _sp("Flight case for MQ500 Stadium", "0100-0610", "https://www.chamsys.at/downloads/MQ500.pdf", kind="Case / Foam"),
    ),
    "LC-CHM-MQ70": (
        _sp("Flight case for MagicQ Compact Console", "0100-0061", "https://www.psp.rs/public/Download/compact.pdf", kind="Case / Foam"),
    ),
    "LC-CHM-MQ60": (
        _sp("Flight case for MagicQ MQ40/60", "0100-0061", "https://media.musson.com/mti/docs/m/a/magicq-compact_brochure.pdf", kind="Case / Foam"),
    ),
    "LNS-SIGMA-FF-SET5": (
        _sp("PMC-002 hard case", "PMC-002", "https://www.filmtools.com/sigma-t1-5-ff-high-speed-5-prime-lens-kit-with-case-canon-ef-mount-wzv966.html", kind="Case / Foam"),
    ),
    "LNS-ZEISS-SUP-50": (
        _sp("IMS LPL XD mount set 25-100mm", "000000-2271-441", "https://www.zeiss.com/content/dam/pno/downloads/cine-lenses/manuals/mount-change-instructions/manual-mount-change-instructions-zeiss-supreme-prime-lenses.pdf", kind="Accessory"),
        _sp("Front lens cap Supreme Prime", "4047865905114", "https://www.zeiss.com/content/dam/pno/downloads/cine-lenses/manuals/mount-change-instructions/manual-mount-change-instructions-zeiss-supreme-prime-lenses.pdf", kind="Accessory"),
        _sp("Rear lens cap PL", "4047865900577", "https://www.zeiss.com/content/dam/pno/downloads/cine-lenses/manuals/mount-change-instructions/manual-mount-change-instructions-zeiss-supreme-prime-lenses.pdf", kind="Accessory"),
    ),
}


def _category_defaults(product: dict, category: str) -> list[dict]:
    name = product.get("product_name") or product.get("product_code")
    powered = float(product.get("power_watts") or 0) > 0
    rows = [
        _sp(f"{name} protective cap / cover", kind="Accessory", notes="Replacement cap, cover, or rain jacket"),
        _sp(f"{name} mounting hardware / fastener", kind="Mount / Clamp", notes="Replacement knob, spigot, clamp, or screw"),
    ]
    if powered:
        rows.append(_sp(f"{name} mains / DC feeder cable", kind="Cable", notes="Replacement power or head cable"))
        rows.append(_sp(f"{name} fuse / PSU spare", kind="Power", notes="Replacement fuse or power supply"))
    if category in {"Cinema Lenses", "Camera Bodies", "Matte Boxes & Filtration"}:
        rows.append(_sp(f"{name} front / rear cap pair", kind="Accessory"))
    if category in {"Lighting", "Lighting Control & Modifiers"}:
        rows.append(_sp(f"{name} diffusion / gel frame spare", kind="Optic / Diffusion"))
    if category in {"Grip & Support", "Camera Support & Movement"}:
        rows.append(_sp(f"{name} rubber foot / wheel / brake spare", kind="Replacement"))
    if category in {"Audio", "DIT, Timecode & Comms"}:
        rows.append(_sp(f"{name} spare battery / windshield / cable", kind="Consumable"))
    if category in {"Camera Media & Power", "Power & Distribution"}:
        rows.append(_sp(f"{name} spare battery or connector", kind="Power"))
    if category == "Location & Production Support":
        rows.append(_sp(f"{name} case foam / latch / wheel spare", kind="Case / Foam"))
    rows.append(_sp(f"{name} flightcase foam insert", kind="Case / Foam", notes="Replacement foam or divider"))
    return rows


def spare_parts_for(product: dict, category: str | None = None) -> list[dict]:
    code = (product.get("product_code") or "").strip().upper()
    if code in EXPLICIT_SPARES:
        return [dict(row) for row in EXPLICIT_SPARES[code]]
    types = catalog.item_type_map()
    cat = category or types.get(product.get("item_type"), {}).get("category") or ""
    return _category_defaults(product, cat)


def spare_parts_map(products: tuple[dict, ...] | list[dict]) -> dict[str, list[dict]]:
    types = catalog.item_type_map()
    out: dict[str, list[dict]] = {}
    for product in products:
        cat = types.get(product.get("item_type"), {}).get("category") or ""
        out[product["product_code"]] = spare_parts_for(product, cat)
    return out


def spare_part_stats(products: tuple[dict, ...] | list[dict]) -> dict[str, int]:
    mapping = spare_parts_map(products)
    total = verified = unverified = 0
    for rows in mapping.values():
        for row in rows:
            total += 1
            if int(row.get("part_number_unverified") or 0) or not (row.get("manufacturer_part_no") or "").strip():
                unverified += 1
            else:
                verified += 1
    return {
        "products_with_spares": len(mapping),
        "spare_parts": total,
        "verified_part_numbers": verified,
        "unverified_part_numbers": unverified,
    }
