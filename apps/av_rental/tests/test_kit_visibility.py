"""Kit visibility, locked components, and generator earth-kit demand."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.catalog_kit_visibility import (
    commercial_quote_lines,
    expand_kit_demand,
    handover_lines,
    locked_component_removal_blocked,
    missing_returnables,
    roll_up_kit_shortages,
)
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
                "show_on_customer_documents": row["show_on_customer_documents"],
                "returnable": row["returnable"],
            }
        )
    return parent, children, contents


class KitVisibilityTest(unittest.TestCase):
    def test_locked_earth_kit_cannot_be_removed(self):
        _parent, children, contents = _generator_job()
        self.assertEqual({row["component_product"] for row in contents}, {"PW-ETH-ROD", "PW-ETH-LEAD", "PW-ETH-CLAMP"})
        for child in children:
            self.assertTrue(locked_component_removal_blocked(child))
            self.assertEqual(child["show_on_customer_documents"], 0)
            self.assertEqual(child["returnable"], 1)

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

    def test_availability_includes_locked_components_and_rolls_shortage_up(self):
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
        self.assertGreater(generator["shortage_qty"], 0)

    def test_lens_set_stays_customer_visible(self):
        rows = set_contents_for("LNS-ARRI-SIGP-SET6")
        lenses = [row for row in rows if row["component_product"].startswith("LNS-")]
        self.assertTrue(lenses)
        self.assertTrue(all(row["show_on_customer_documents"] for row in lenses))
