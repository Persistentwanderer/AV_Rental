"""Unit tests for the expanded Camera/Lighting/Grip taxonomy, brands, and products."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import catalog, catalog_products


class CatalogTest(unittest.TestCase):
    def test_load_lookup_only_enriches_requested_products(self):
        from unittest.mock import patch

        codes = {entry["product_code"] for entry in catalog_products.GEAR_PRODUCTS[:2]}
        with patch.object(catalog_products, "load_image_sources", wraps=catalog_products.load_image_sources) as sources:
            products = catalog_products.product_map(codes=codes)
            sources.assert_called_once_with()
        self.assertEqual(set(products), codes)
        self.assertEqual(catalog_products.product_map(codes=[]), {})
        for code in codes:
            self.assertEqual(products[code]["image"], catalog_products.photo_metadata(code)["image"])

    def test_catalog_has_zero_integrity_errors(self):
        self.assertEqual(catalog.validate_catalog(), [])

    def test_products_have_zero_integrity_errors(self):
        self.assertEqual(catalog_products.validate_products(), [])

    def test_required_lighting_and_grip_types_exist(self):
        by_code = catalog.item_type_map()
        by_name = {entry["type_name"]: entry for entry in catalog.GEAR_ITEM_TYPES}
        expected_names = (
            "Small COB",
            "Medium COB",
            "Large COB",
            "Extra-Large COB (2000W+)",
            "Flex Panel 30x30",
            "Flex Panel 30x60",
            "Flex Panel 120x60 (4x2)",
            "LED Tube Short",
            "LED Tube Long",
            "Lightweight Light Stand",
            "Steel Light Stand",
            "Crank Wind-Up Stand",
            "Long-John / High-Reach Crank",
            "Autopole / Tension Pole",
        )
        for name in expected_names:
            self.assertIn(name, by_name, f"Missing expected Gear Item Type: {name}")

        for code in (
            "LT-COB-XL",
            "LT-FLEX-120X60",
            "LT-TUNGSTEN-FRESNEL",
            "GR-STD-LOWBOY",
            "GR-STD-ROLLER",
            "GR-APPLEBOX",
            "GR-SPEEDRAIL",
            "GR-CART-MAGLINER",
        ):
            self.assertIn(code, by_code, f"Missing expanded lighting/grip code: {code}")

    def test_camera_department_types_exist(self):
        by_code = catalog.item_type_map()
        for code in (
            "CAM-CINE-LF",
            "CAM-CINE-S35",
            "CAM-COMPACT-CINE",
            "LNS-PRIME-FF-SET",
            "LNS-ANAMORPHIC-SET",
            "LNS-ZOOM-CINE-STD",
            "SUP-HEAD-HEAVY",
            "SUP-SLIDER-DOLLY",
            "FIZ-3CH-SYSTEM",
            "FLT-MATTEBOX-CLIP",
            "FLT-ND-SET",
            "MED-CODEX-MAG",
            "PW-CAM-BMOUNT",
        ):
            self.assertIn(code, by_code, f"Missing camera department type: {code}")

    def test_brands_for_type_matches_industry_references(self):
        cob_lg_brands = {b["brand"] for b in catalog.brands_for_type("LT-COB-LG")}
        self.assertTrue({"Aputure", "Nanlite"}.issubset(cob_lg_brands))

        panel_brands = {b["brand"] for b in catalog.brands_for_type("LT-PANEL-2X1")}
        self.assertTrue({"ARRI", "Aputure", "Creamsource"}.issubset(panel_brands))

        tube_brands = {b["brand"] for b in catalog.brands_for_type("LT-TUBE-LONG")}
        self.assertTrue({"Astera", "Nanlite", "Aputure"}.issubset(tube_brands))

        crank_brands = {b["brand"] for b in catalog.brands_for_type("GR-STD-CRANK")}
        self.assertTrue({"Manfrotto", "Avenger"}.issubset(crank_brands))

        autopole_brands = {b["brand"] for b in catalog.brands_for_type("GR-AUTOPOLE")}
        self.assertTrue({"Manfrotto", "Kupo"}.issubset(autopole_brands))

        longjohn_brands = {b["brand"] for b in catalog.brands_for_type("GR-STD-LONGJOHN")}
        self.assertIn("Avenger", longjohn_brands)

        cine_lf_brands = {b["brand"] for b in catalog.brands_for_type("CAM-CINE-LF")}
        self.assertTrue({"ARRI", "Sony", "RED"}.issubset(cine_lf_brands))

        head_brands = {b["brand"] for b in catalog.brands_for_type("SUP-HEAD-HEAVY")}
        self.assertIn("OConnor", head_brands)

    def test_flagship_products_and_item_payloads(self):
        pmap = catalog_products.product_map()
        for code in (
            "CAM-ARRI-ALEXA35",
            "CAM-SONY-VENICE2-8K",
            "CAM-SONY-FX6",
            "LNS-COOKE-S4I-SET6",
            "SUP-OCON-2575D",
            "FIZ-ARRI-HI5",
            "FLT-TIF-IRND-SET6",
            "MED-CODEX-2TB",
            "PW-BEB-B290-KIT",
            "VD-SHD-CINE13",
            "LT-APU-LS1200DPRO",
            "LT-ARRI-S60C",
            "LT-AST-TITAN-FP1",
            "GR-MAN-087NW",
            "GR-AVG-B7038-LJ",
            "AU-SD-833",
            "LC-MA-GMA3-LIGHT",
        ):
            self.assertIn(code, pmap)
            prod = pmap[code]
            self.assertTrue(prod["product_url"].startswith("https://"))
            self.assertTrue(prod["manufacturer_part_no"])
            item_payload = catalog_products.build_erpnext_item_from_product(prod)
            self.assertEqual(item_payload["item_code"], code)
            self.assertEqual(item_payload["av_product_reference"], code)
            self.assertEqual(item_payload["av_gear_item_type"], prod["item_type"])
            self.assertEqual(item_payload["av_manufacturer_part_no"], prod["manufacturer_part_no"])
            self.assertEqual(item_payload["av_product_url"], prod["product_url"])
            self.assertEqual(item_payload["brand"], prod["brand"])

        alexa_companions = {c["companion_type"] for c in pmap["CAM-ARRI-ALEXA35"]["companions"]}
        self.assertTrue({"MED-CODEX-MAG", "PW-CAM-BMOUNT"}.issubset(alexa_companions))

        self.assertGreaterEqual(len(catalog_products.products_by_category("Camera Bodies")), 12)
        self.assertGreaterEqual(len(catalog_products.products_by_brand("Manfrotto")), 5)
        self.assertGreaterEqual(len(catalog_products.products_by_type("LT-COB-LG")), 3)

    def test_expanded_camera_departments_and_sku_volume(self):
        self.assertGreaterEqual(len(catalog.CATEGORIES), 20)
        for dept in (
            "Camera Rigging & Cages",
            "Viewfinders & Eyepieces",
            "DIT, Timecode & Comms",
            "Drones & Aerial Systems",
            "Catering & Craft Services",
            "Location & Production Support",
        ):
            self.assertIn(dept, catalog.CATEGORIES)
            self.assertGreaterEqual(len(catalog_products.products_by_category(dept)), 5)
        self.assertGreaterEqual(len(catalog_products.GEAR_PRODUCTS), 569)
        pmap_all = catalog_products.product_map()
        for lamp_code in ("LT-OSR-HMI18000", "LT-OSR-HMI4000", "LT-OSR-HPL750", "LT-USH-UMI4000", "LT-USH-HPL575"):
            self.assertIn(lamp_code, pmap_all, f"Missing expected lamp SKU: {lamp_code}")
        from collections import Counter
        brand_counts = Counter(p["brand"] for p in catalog_products.GEAR_PRODUCTS)
        for tpl in catalog.GEAR_BRAND_TEMPLATES:
            self.assertGreaterEqual(
                brand_counts.get(tpl["brand"], 0),
                3,
                f"Brand {tpl['brand']} must have at least 3 SKUs",
            )

        pmap = catalog_products.product_map()
        for code in (
            "DRN-FRF-ALTAX",
            "DRN-DJI-MAVIC3PCINE",
            "DRN-DJI-AVATA2",
            "CAT-LMZ-LINEAMINI",
            "CAT-CMB-UPC400",
            "CAT-YETI-TUNDRA110",
            "CAT-HND-EU2200I",
            "CAT-ECF-DELTAPROU",
            "LOC-MOT-CP200D12",
            "LOC-SLK-FLATHP",
        ):
            self.assertIn(code, pmap, f"Missing flagship booking SKU: {code}")

    def test_no_generated_svg_photos_and_missing_photos_tracked_in_todo(self):
        img_dir = catalog_products.PRODUCTS_PUBLIC_DIR
        if img_dir.exists():
            svgs = list(img_dir.glob("*.svg"))
            self.assertEqual(svgs, [], f"Generated SVG photos are forbidden: {svgs}")

        manifest = catalog_products.load_photo_manifest()
        todo_path = ROOT.parents[1] / "docs" / "missing-product-photos-todo.md"
        self.assertTrue(todo_path.exists(), "docs/missing-product-photos-todo.md must exist")
        todo_text = todo_path.read_text(encoding="utf-8")

        missing = catalog_products.missing_photo_products(manifest=manifest)
        for prod in catalog_products.GEAR_PRODUCTS:
            code = prod["product_code"]
            meta = catalog_products.photo_metadata(code, manifest=manifest)
            if meta["photo_status"] == catalog_products.PHOTO_STATUS_VERIFIED:
                image = meta["image"]
                self.assertTrue(image.lower().endswith(catalog_products.ALLOWED_RASTER_EXTS))
                if image.startswith("/assets/av_rental/product_images/"):
                    photo_path = catalog_products.PRODUCT_IMAGES_DIR / image.rsplit("/", 1)[-1]
                else:
                    filename = image.removeprefix("/assets/av_rental/images/products/")
                    photo_path = img_dir / filename
                self.assertTrue(photo_path.exists(), f"Missing verified photo file for {code}")
                item_payload = catalog_products.build_erpnext_item_from_product({**prod, **meta})
                self.assertEqual(item_payload["image"], meta["image"])
            else:
                self.assertIn(f"**{code}**", todo_text, f"Missing SKU {code} must appear in TODO list")
                item_payload = catalog_products.build_erpnext_item_from_product({**prod, **meta})
                if meta["image"]:
                    self.assertTrue(meta["image"].startswith("https://"))
                    self.assertEqual(item_payload["image"], meta["image"])
                else:
                    self.assertNotIn("image", item_payload)
        self.assertEqual(len(manifest) + len(missing), len(catalog_products.GEAR_PRODUCTS))

    def test_build_item_payload_generates_sku_and_inherits_defaults(self):
        manfrotto = next(t for t in catalog.GEAR_BRAND_TEMPLATES if t["brand"] == "Manfrotto")
        crank_row = next(r for r in manfrotto["supported_types"] if r["item_type"] == "GR-STD-CRANK")
        payload = catalog.build_item_payload(manfrotto, crank_row, "087NW Wind-Up")
        self.assertEqual(payload["item_code"], "MAN-CRANK-087NW-WIND-UP")
        self.assertEqual(payload["item_name"], "Manfrotto 087NW Wind-Up")
        self.assertEqual(payload["brand"], "Manfrotto")
        self.assertEqual(payload["av_gear_item_type"], "GR-STD-CRANK")
        self.assertEqual(payload["item_group"], "Grip & Support")
        self.assertEqual(payload["standard_rate"], 28.0)
        self.assertEqual(payload["weight_per_unit"], 22.0)

        sources = catalog_products.load_image_sources()
        self.assertTrue(sources)
        sample = next(iter(sources))
        meta = catalog_products.photo_metadata(sample)
        self.assertEqual(meta["photo_source_url"], sources[sample]["image_url"])
        item = catalog_products.build_erpnext_item_from_product(catalog_products.product_map()[sample])
        self.assertEqual(item["av_image_source_url"], sources[sample]["image_url"])
        self.assertTrue(item["av_product_url"].startswith("https://"))

        arri = next(t for t in catalog.GEAR_BRAND_TEMPLATES if t["brand"] == "ARRI")
        pnl_row = next(r for r in arri["supported_types"] if r["item_type"] == "LT-PANEL-2X1")
        custom = catalog.build_item_payload(arri, pnl_row, "SkyPanel S60-C", item_code="ARRI-S60C-01")
        self.assertEqual(custom["item_code"], "ARRI-S60C-01")
        self.assertEqual(custom["av_power_watts"], 450.0)

        with self.assertRaises(ValueError):
            catalog.build_item_payload(arri, pnl_row, "   ")

    def test_manifest_has_no_suspect_or_duplicate_photo_urls(self):
        manifest = catalog_products.load_photo_manifest()
        suspect_terms = (
            "vlcsnap",
            "footage",
            "og_image",
            "opengraph",
            "default-sharing",
            "social_preview",
            "video-loop",
            "behind-the-scenes",
            "shooting-fast-cars",
            "picture-shooting",
            "wildlife-patagonia",
            "tech-talk",
            "key-visual",
            "on-set",
            "banderole",
            "android_setup",
            "50-signup-rain",
            "v4_night_sky",
            "tunnels-1",
            "collections/diffusion",
        )
        seen_urls: dict[str, str] = {}
        for code, meta in sorted(manifest.items()):
            src = (meta.get("photo_source_url") or "").strip()
            low = src.lower()
            for term in suspect_terms:
                self.assertNotIn(term, low, f"{code} uses suspect non-product photo URL: {src}")
            if src and src in seen_urls:
                previous = seen_urls[src]
                self.assertNotEqual(
                    manifest[code].get("image"),
                    manifest[previous].get("image"),
                    f"{code} duplicates photo URL and file of {previous}: {src}",
                )
            elif src:
                seen_urls[src] = code

    def test_sets_are_atomised_and_spare_parts_are_model_specific(self):
        pmap = catalog_products.product_map()
        signature = pmap["LNS-ARRI-SIGP-SET6"]
        self.assertEqual(signature["is_combination"], 1)
        child_codes = {row["component_product"] for row in signature["set_contents"]}
        self.assertTrue(
            {
                "LNS-ARRI-SIGP-18",
                "LNS-ARRI-SIGP-25",
                "LNS-ARRI-SIGP-35",
                "LNS-ARRI-SIGP-47",
                "LNS-ARRI-SIGP-75",
                "LNS-ARRI-SIGP-125",
            }.issubset(child_codes)
        )
        kit = pmap["PW-AB-DIONICXT-KIT"]
        kit_children = {row["component_product"]: row["qty"] for row in kit["set_contents"]}
        self.assertEqual(kit_children.get("PW-AB-XT150V"), 4)
        self.assertEqual(kit_children.get("PW-AB-LP4VM"), 1)
        titan = pmap["LT-AST-TITAN-KIT8"]
        self.assertEqual(titan["set_contents"][0]["component_product"], "LT-AST-TITAN-FP1")
        self.assertEqual(titan["set_contents"][0]["qty"], 8)

        irnd = {row["component_product"] for row in pmap["FLT-TIF-IRND-SET6"]["set_contents"]}
        self.assertEqual(
            irnd,
            {
                "FLT-TIF-IRND-03",
                "FLT-TIF-IRND-06",
                "FLT-TIF-IRND-09",
                "FLT-TIF-IRND-12",
                "FLT-TIF-IRND-15",
                "FLT-TIF-IRND-18",
            },
        )
        bebop = {row["component_product"]: row["qty"] for row in pmap["PW-BEB-B290-KIT"]["set_contents"]}
        self.assertEqual(bebop.get("PW-BEB-B290CINE"), 4)
        self.assertEqual(bebop.get("PW-BEB-BS4"), 1)

        snap = pmap["LT-ARRI-S60-SNAP"]
        self.assertTrue(snap["rental_reference_url"].startswith("https://"))
        snap_children = {row["component_product"] for row in snap["set_contents"]}
        self.assertEqual(snap_children, {"LT-ARRI-S60C", "LC-DOP-SBS60", "LC-DOP-SGS60"})
        cp3 = {row["component_product"] for row in pmap["LNS-ZEISS-CP3-SET6"]["set_contents"]}
        self.assertEqual(
            cp3,
            {
                "LNS-ZEISS-CP3-18",
                "LNS-ZEISS-CP3-25",
                "LNS-ZEISS-CP3-35",
                "LNS-ZEISS-CP3-50",
                "LNS-ZEISS-CP3-85",
                "LNS-ZEISS-CP3-135",
            },
        )
        self.assertEqual(pmap["LT-AST-AX5-KIT8"]["set_contents"][0]["qty"], 8)

        from av_rental.catalog_set_contents import NOT_COMBINATIONS, SET_CONTENTS

        keys = ("set", "kit", "combo", "package", "pack", "family")
        for prod in catalog_products.GEAR_PRODUCTS:
            blob = f"{prod['product_code']} {prod['product_name']}".lower()
            if not any(token in blob for token in keys):
                continue
            code = prod["product_code"]
            if code in SET_CONTENTS:
                self.assertTrue(pmap[code]["set_contents"], code)
                self.assertEqual(pmap[code]["is_combination"], 1)
            else:
                self.assertIn(code, NOT_COMBINATIONS, f"{code} looks like a set but is neither atomised nor classified")

        stats = catalog_products.spare_part_stats(catalog_products.GEAR_PRODUCTS)
        self.assertGreater(stats["verified_part_numbers"], 48)
        self.assertEqual(stats["unverified_part_numbers"], 0)
        s60 = {row["manufacturer_part_no"] for row in pmap["LT-ARRI-S60C"]["spare_parts"]}
        self.assertIn("L2.0012492", s60)
        self.assertIn("L2.0003345", s60)
        placeholder_bits = ("protective cap / cover", "mounting hardware / fastener", "flightcase foam insert")
        for prod in catalog_products.GEAR_PRODUCTS:
            for spare in pmap[prod["product_code"]]["spare_parts"]:
                name = (spare.get("part_name") or "").lower()
                for bit in placeholder_bits:
                    self.assertNotIn(bit, name, prod["product_code"])
                self.assertTrue((spare.get("manufacturer_part_no") or "").strip(), spare)
                self.assertTrue((spare.get("source_url") or "").startswith("https://"), spare)
            if int(prod.get("part_number_unverified") or 0):
                self.assertFalse((prod.get("manufacturer_part_no") or "").strip())
            else:
                self.assertTrue((prod.get("manufacturer_part_no") or "").strip())


if __name__ == "__main__":
    unittest.main()
