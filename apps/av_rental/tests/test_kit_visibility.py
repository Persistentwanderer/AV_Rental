"""Kit visibility, shortage severity, and stand sandbag add-ons."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.catalog_kit_visibility import (
    commercial_quote_lines,
    default_addon_suggestions,
    expand_kit_demand,
    handover_lines,
    kit_component_daily_rate,
    kit_demand_in_window,
    kit_shortage_warnings,
    locked_component_removal_blocked,
    missing_returnables,
    roll_up_kit_shortages,
    sandbag_addon_for_line,
    scaled_component_quantity,
    source_before_prep_list,
)
from av_rental.catalog_products import product_map
from av_rental.catalog_set_contents import set_contents_for
from av_rental.domain import pull_sheet_rows
from av_rental.quotes import build_quote_payload


def _generator_job():
    contents = set_contents_for("PW-HND-EU70IS")
    parent = {
        "name": "RL-GEN",
        "gear_list": "GL-1",
        "item_code": "PW-HND-EU70IS",
        "item_name": "Honda EU70iS",
        "qty": 1,
        "daily_rate": 140,
        "line_total": 140,
        "kit_component": 0,
        "planned_out": "2027-01-02 08:00:00",
    }
    children = []
    for row in contents:
        children.append(
            {
                "name": f"RL-{row['component_product']}",
                "gear_list": "GL-1",
                "parent_rental_line": "RL-GEN",
                "item_code": row["component_product"],
                "item_name": row["component_product"],
                "qty": row["qty"],
                "daily_rate": 0,
                "line_total": 0,
                "kit_component": 1,
                "is_locked": row["is_locked"],
                "allow_removal": row["allow_removal"],
                "show_on_customer_documents": row["show_on_customer_documents"],
                "returnable": row["returnable"],
                "shortage_severity": row["shortage_severity"],
                "planned_out": "2027-01-02 08:00:00",
            }
        )
    return parent, children, contents


class KitVisibilityTest(unittest.TestCase):
    def test_resize_uses_the_booked_component_ratio(self):
        self.assertEqual(scaled_component_quantity(8, 2, 3), 12)
        self.assertEqual(scaled_component_quantity(12, 3, 1), 4)
        self.assertEqual(scaled_component_quantity(2, 1, 5), 10)

    def test_component_totals_are_not_counted_twice(self):
        parent = {"name": "K1", "item_code": "SET", "qty": 2}
        child = {"name": "C1", "parent_rental_line": "K1", "item_code": "LENS", "qty": 6}
        contents = {"SET": [{"component_product": "LENS", "qty": 3, "is_mandatory": 1}]}
        self.assertEqual(expand_kit_demand([parent, child], contents), [parent, child])

    def test_locked_earth_kit_cannot_be_removed(self):
        _parent, children, contents = _generator_job()
        self.assertEqual({row["component_product"] for row in contents}, {"PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"})
        for child in children:
            self.assertTrue(locked_component_removal_blocked(child))
            self.assertEqual(child["show_on_customer_documents"], 0)
            self.assertEqual(child["returnable"], 1)
            self.assertEqual(child["shortage_severity"], "Warning")

    def test_quote_hides_internal_parts_and_handover_shows_returnables(self):
        parent, children, _contents = _generator_job()
        lines = [parent, *children]
        quote = commercial_quote_lines(lines)
        self.assertEqual([row["item_code"] for row in quote], ["PW-HND-EU70IS"])
        payload = build_quote_payload(
            {"name": "P1"},
            [{"name": "GL-1", "list_name": "Power"}],
            lines,
            {"baseline_rows": [], "charge_rows": []},
        )
        codes = [row["item_code"] for row in payload["lines"]]
        self.assertEqual(codes, ["PW-HND-EU70IS"])
        self.assertNotIn("PW-ETH-ROD", codes)
        self.assertNotIn("component_warnings", payload)
        handover = {row["item_code"] for row in handover_lines(lines)}
        self.assertTrue({"PW-HND-EU70IS", "PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"} <= handover)
        missing = missing_returnables(handover_lines(lines), {"PW-HND-EU70IS", "PW-ETH-ROD", "PW-ETH-LEAD"})
        self.assertEqual(missing, ["PW-ETH-CLAMP"])

    def test_pick_list_shows_internal_components(self):
        parent, children, _contents = _generator_job()
        lists = [{"name": "GL-1", "list_name": "Power", "parent_gear_list": None}]
        rows = pull_sheet_rows(lists, [parent, *children], [])
        codes = {row["item_code"] for row in rows}
        self.assertTrue({"PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"} <= codes)

    def test_warning_shortage_does_not_block_parent(self):
        parent, _children, contents = _generator_job()
        demand = expand_kit_demand([parent], {"PW-HND-EU70IS": contents})
        codes = {row["item_code"] for row in demand}
        self.assertTrue({"PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"} <= codes)
        rows = roll_up_kit_shortages(
            [{"item_code": "PW-HND-EU70IS", "shortage_qty": 0}, {"item_code": "PW-ETH-ROD", "shortage_qty": 1}],
            demand,
            {"PW-HND-EU70IS": contents},
        )
        generator = next(row for row in rows if row["item_code"] == "PW-HND-EU70IS")
        self.assertEqual(generator["shortage_qty"], 0)
        warnings = kit_shortage_warnings(
            [{"item_code": "PW-HND-EU70IS", "shortage_qty": 0}, {"item_code": "PW-ETH-ROD", "shortage_qty": 1}],
            demand,
            {"PW-HND-EU70IS": contents},
        )
        self.assertEqual(warnings[0]["item_code"], "PW-ETH-ROD")
        grouped = source_before_prep_list(warnings)
        self.assertEqual(grouped[0]["date"], "2027-01-02")

    def test_blocking_shortage_blocks_parent_kit(self):
        contents = set_contents_for("LNS-ARRI-SIGP-SET6")
        parent = {
            "name": "RL-SET",
            "item_code": "LNS-ARRI-SIGP-SET6",
            "qty": 1,
            "kit_component": 0,
        }
        demand = expand_kit_demand([parent], {"LNS-ARRI-SIGP-SET6": contents})
        lens = next(row["component_product"] for row in contents if row["component_product"].startswith("LNS-"))
        self.assertEqual(next(row["shortage_severity"] for row in contents if row["component_product"] == lens), "Blocking")
        rows = roll_up_kit_shortages(
            [{"item_code": "LNS-ARRI-SIGP-SET6", "shortage_qty": 0}, {"item_code": lens, "shortage_qty": 1}],
            demand,
            {"LNS-ARRI-SIGP-SET6": contents},
        )
        kit = next(row for row in rows if row["item_code"] == "LNS-ARRI-SIGP-SET6")
        self.assertGreater(kit["shortage_qty"], 0)
        self.assertGreaterEqual(kit["shortage_incl_holds_qty"], kit["shortage_qty"])

    def test_kit_warnings_use_only_overlapping_reservations(self):
        from datetime import datetime

        def interval(start, end):
            return {"start": datetime(2027, 1, start), "end": datetime(2027, 1, end)}

        lines = [
            ({"name": "earlier"}, [interval(1, 2)]),
            ({"name": "overlap"}, [interval(1, 2), interval(2, 4)]),
            ({"name": "later"}, [interval(3, 5)]),
        ]
        self.assertEqual(kit_demand_in_window(lines, "2027-01-02", "2027-01-03"), [{"name": "overlap"}])

    def test_lens_set_stays_customer_visible(self):
        rows = set_contents_for("LNS-ARRI-SIGP-SET6")
        lenses = [row for row in rows if row["component_product"].startswith("LNS-")]
        self.assertTrue(lenses)
        self.assertTrue(all(row["show_on_customer_documents"] for row in lenses))

    def test_sandbags_appear_on_quote_and_keep_hire_price(self):
        products = product_map()
        stand = {
            "name": "RL-STAND",
            "item_code": "GR-AVG-A2030D",
            "gear_item_type": "GR-STD-CSTAND",
            "qty": 1,
            "daily_rate": 10,
            "kit_component": 0,
        }
        addon = sandbag_addon_for_line(stand, [], products, sandbags_per_stand=2)
        self.assertIsNotNone(addon)
        self.assertEqual(addon["qty"], 2)
        self.assertEqual(addon["daily_rate"], products["GR-KPO-SW10B"]["daily_rate"])
        self.assertGreater(addon["daily_rate"], 0)
        sandbag_line = {
            "name": "RL-SAND",
            "parent_rental_line": "RL-STAND",
            "item_code": addon["item_code"],
            "item_name": addon["item_name"],
            "qty": addon["qty"],
            "daily_rate": addon["daily_rate"],
            "kit_component": 1,
            "is_locked": 1,
            "allow_removal": 1,
            "show_on_customer_documents": 1,
            "returnable": 1,
        }
        self.assertFalse(locked_component_removal_blocked(sandbag_line))
        quote = commercial_quote_lines([stand, sandbag_line])
        codes = [row["item_code"] for row in quote]
        self.assertIn("GR-KPO-SW10B", codes)
        payload = build_quote_payload(
            {"name": "P1"},
            [{"name": "GL-1", "list_name": "Grip"}],
            [stand, sandbag_line],
            {"baseline_rows": [], "charge_rows": []},
        )
        self.assertIn("GR-KPO-SW10B", [row["item_code"] for row in payload["lines"]])
        handover = {row["item_code"] for row in handover_lines([stand, sandbag_line])}
        self.assertIn("GR-KPO-SW10B", handover)
        self.assertEqual(
            kit_component_daily_rate({"item_code": "GR-KPO-SW10B"}, products["GR-KPO-SW10B"]),
            products["GR-KPO-SW10B"]["daily_rate"],
        )
        self.assertEqual(kit_component_daily_rate({"item_code": "PW-ETH-ROD"}, products["PW-ETH-ROD"]), 0)

    def test_crew_addon_defaults_for_stands_and_fixtures(self):
        products = product_map()
        stand = default_addon_suggestions(products["GR-AVG-A2030D"])
        types = {row["companion_type"] for row in stand}
        self.assertIn("GR-SANDBAG", types)
        self.assertIn("GR-SPREADER", types)
        light = default_addon_suggestions(next(p for p in products.values() if p.get("item_type") == "LT-TUNGSTEN-FRESNEL"))
        light_types = {row["companion_type"] for row in light}
        self.assertTrue({"GR-CLAMP-TRUSS", "LC-GEL-FRAME", "LC-SCRIM"} <= light_types)
        for row in stand + light:
            ref = row.get("companion_product")
            if ref:
                self.assertIn(ref, products)
