"""Pickup packing heuristic and portal access rules."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.catalog_packing import (
    estimate_load,
    handling_defaults,
    item_load_row,
    pickup_access_allowed,
    suggest_fleet_vehicles,
)
from av_rental.catalog_products import product_map


def _row(**kwargs):
    base = {
        "item_code": "ITEM",
        "item_name": "Item",
        "qty": 1,
        "packed_length_cm": 100,
        "packed_width_cm": 50,
        "packed_height_cm": 40,
        "packed_weight_kg": 10,
        "weight_kg": 10,
        "weight_is_packed": 1,
        "dims_known": 1,
        "stackable": "Yes",
        "can_lie_horizontal": 1,
        "must_stay_upright": 0,
        "fragile": 0,
        "nests_with_same_item": 0,
        "nesting_factor": 1,
        "long_item_length_cm": 0,
        "max_stack_height_cm": 0,
        "handling_notes": "",
    }
    base.update(kwargs)
    return base


class PackingHeuristicTest(unittest.TestCase):
    def test_non_stackable_keeps_full_footprint(self):
        stacked = estimate_load([_row(qty=2, stackable="Yes")])
        alone = estimate_load([_row(qty=2, stackable="No", fragile=1)])
        self.assertLess(stacked["floor_m2"], alone["floor_m2"])
        self.assertAlmostEqual(alone["floor_m2"], 1.0)

    def test_nesting_shares_footprint(self):
        nested = estimate_load([_row(qty=3, nests_with_same_item=1, nesting_factor=0.35, stackable="Yes")])
        separate = estimate_load([_row(qty=3, nests_with_same_item=0, stackable="No")])
        self.assertLess(nested["floor_m2"], separate["floor_m2"])
        self.assertAlmostEqual(nested["floor_m2"], 0.5 * (1 + 2 * 0.35))

    def test_upright_only_uses_transport_length_as_height(self):
        load = estimate_load(
            [_row(qty=1, must_stay_upright=1, can_lie_horizontal=0, long_item_length_cm=195, packed_height_cm=40)]
        )
        self.assertGreaterEqual(load["max_height_cm"], 195)
        self.assertTrue(any("upright" in note.lower() or "flat-bed" in note.lower() for note in load["handling_notes"]))

    def test_fragile_is_not_stacked(self):
        load = estimate_load([_row(qty=2, fragile=1, stackable="No")])
        self.assertAlmostEqual(load["floor_m2"], 1.0)
        self.assertTrue(any("fragile" in note.lower() for note in load["handling_notes"]))

    def test_m18_worked_example_uses_published_packed_size(self):
        products = product_map()
        m18 = item_load_row({"item_code": "LT-ARRI-M18", "item_name": "M18", "qty": 1}, products["LT-ARRI-M18"])
        self.assertEqual(m18["packed_weight_kg"], 14.9)
        self.assertEqual(m18["packed_length_cm"], 55.5)
        self.assertEqual(m18["fragile"], 1)
        stand = item_load_row({"item_code": "GR-AVG-A2030D", "qty": 2}, products["GR-AVG-A2030D"])
        bags = item_load_row({"item_code": "GR-KPO-SW10B", "qty": 4}, products["GR-KPO-SW10B"])
        load = estimate_load([m18, stand, bags])
        self.assertGreater(load["total_weight_kg"], 14.9)
        self.assertIn("LT-ARRI-M18", [row["item_code"] for row in load["items"]])
        self.assertIn("estimated", load["recommendation"]["bring_at_least"].lower())
        self.assertIn("calculated", load["recommendation"]["bring_at_least"].lower())
        defaults = handling_defaults(products["GR-STD-LONGJOHN"] if "GR-STD-LONGJOHN" in products else products["GR-AVG-B7038-LJ"])
        self.assertEqual(defaults["must_stay_upright"], 1)

    def test_worked_example_picks_smallest_fitting_class(self):
        products = product_map()
        rows = [
            item_load_row({"item_code": "LT-ARRI-M18", "qty": 1}, products["LT-ARRI-M18"]),
            item_load_row({"item_code": "GR-AVG-A2030D", "qty": 2}, products["GR-AVG-A2030D"]),
            item_load_row({"item_code": "GR-MAN-087NW", "qty": 1}, products["GR-MAN-087NW"]),
            item_load_row({"item_code": "GR-KPO-SW10B", "qty": 4}, products["GR-KPO-SW10B"]),
            item_load_row({"item_code": "PW-CBL-SCHUKO-10M", "qty": 2}, products["PW-CBL-SCHUKO-10M"]),
        ]
        load = estimate_load(rows)
        self.assertEqual(load["recommendation"]["vehicle"]["class_code"], "SMALL-VAN")
        self.assertGreater(load["adjusted_volume_m3"], load["total_packed_volume_m3"])
        self.assertIn("m³", load["recommendation"]["class_rating"])
        self.assertIn("kg", load["recommendation"]["class_rating"])
        van = next(row for row in load["recommendation"]["classes"] if row["class_code"] == "SMALL-VAN")
        self.assertGreater(van["usable_m3"], load["adjusted_volume_m3"])
        self.assertLess(van["margin_adjusted_capacity_m3"], van["usable_m3"])
        self.assertTrue(all(row["dims_known"] for row in rows))
        self.assertGreater(load["estimated_qty"], 0)
        self.assertGreater(load["verified_qty"], 0)
        self.assertEqual(load["calculated_qty"], 2)
        schuko = next(row for row in rows if row["item_code"] == "PW-CBL-SCHUKO-10M")
        self.assertEqual(schuko["weight_label"], "calculated")
        expected = round((0.195 * 10 + 0.068 + 0.093) * 1.10, 2)
        self.assertEqual(schuko["weight_kg"], expected)
        cables = [product for product in products.values() if product.get("item_type") == "PW-CABLE"]
        self.assertEqual(len(cables), 294)
        self.assertTrue(all(product.get("weight_data_tier") == "Calculated" for product in cables))
        car = next(row for row in load["recommendation"]["classes"] if row["class_code"] == "CAR-ESTATE")
        self.assertIn("height", car["unchecked_dimensions"])
        self.assertIn("payload", car["unchecked_dimensions"])
        self.assertTrue(any("Car or estate" in note and "unpublished" in note for note in load["recommendation"]["assumptions"]))

    def test_margin_and_near_limit_step_up(self):
        row = _row(qty=1, packed_length_cm=200, packed_width_cm=130, packed_height_cm=40, packed_weight_kg=100, weight_kg=100)
        load = estimate_load([row])
        van = next(item for item in load["recommendation"]["classes"] if item["class_code"] == "SMALL-VAN")
        self.assertTrue(van["fits"] or load["recommendation"]["vehicle"]["class_code"] != "SMALL-VAN")
        tight = estimate_load(
            [_row(qty=1, packed_length_cm=240, packed_width_cm=130, packed_height_cm=120, packed_weight_kg=900, weight_kg=900)]
        )
        self.assertNotEqual((tight["recommendation"]["vehicle"] or {}).get("class_code"), "CAR-ESTATE")
        fleet = suggest_fleet_vehicles(
            load,
            [
                {"plate": "VAN1", "vehicle_name": "Van 1", "vehicle_class": "SMALL-VAN", "max_payload_kg": 1327},
                {"plate": "VAN2", "vehicle_name": "Van 2", "vehicle_class": "LWB-SPRINTER", "max_payload_kg": 1005},
            ],
            [{"fleet_vehicle": "VAN1", "start": "2027-01-02", "end": "2027-01-04", "rental_project": "OTHER"}],
            "2027-01-03",
            "2027-01-05",
            "JOB",
        )
        self.assertEqual(fleet["vehicle"]["plate"], "VAN2")
        blocked = suggest_fleet_vehicles(load, [], [], "2027-01-03", "2027-01-05", "JOB")
        self.assertTrue(blocked["external_hire"])
        self.assertIn("external hire", blocked["summary"])

    def test_every_sku_has_estimated_or_verified_packed_size(self):
        products = product_map()
        missing = [
            code
            for code, product in products.items()
            if not (
                (product.get("packed_data_tier") == "Verified" and float(product.get("packed_length_cm") or 0) > 0)
                or float(product.get("estimated_packed_length_cm") or 0) > 0
            )
        ]
        self.assertEqual(missing, [])

    def test_portal_access_requires_customer_login_and_token(self):
        self.assertFalse(
            pickup_access_allowed(
                session_user="Guest",
                session_email="",
                token="abc",
                project_token="abc",
                customer_email="crew@example.com",
                staff=False,
            )
        )
        self.assertFalse(
            pickup_access_allowed(
                session_user="other@example.com",
                session_email="other@example.com",
                token="abc",
                project_token="abc",
                customer_email="crew@example.com",
                staff=False,
            )
        )
        self.assertFalse(
            pickup_access_allowed(
                session_user="crew@example.com",
                session_email="crew@example.com",
                token="wrong",
                project_token="abc",
                customer_email="crew@example.com",
                staff=False,
            )
        )
        self.assertTrue(
            pickup_access_allowed(
                session_user="crew@example.com",
                session_email="crew@example.com",
                token="abc",
                project_token="abc",
                customer_email="crew@example.com",
                staff=False,
            )
        )
        self.assertTrue(
            pickup_access_allowed(
                session_user="staff@example.com",
                session_email="staff@example.com",
                token="",
                project_token="abc",
                customer_email="crew@example.com",
                staff=True,
            )
        )
