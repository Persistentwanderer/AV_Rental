"""Offline checks for the rental-house directory seed."""

from __future__ import annotations

import unittest

from av_rental.rental_house_catalog import (
    CHECKED_ON,
    URL_LIMIT,
    active_houses,
    catalog,
    counts_by_category,
    counts_by_country,
    validate_catalog,
)
from av_rental.rental_house_seed import apply_plan, seed_plan, skip_requested


class RentalHouseCatalogTest(unittest.TestCase):
    def test_catalog_validates(self):
        self.assertEqual(validate_catalog(), [])

    def test_required_fields_on_active_houses(self):
        for row in active_houses():
            self.assertTrue(row["partner_name"])
            self.assertTrue(row["website"])
            self.assertTrue(row["city"])
            self.assertTrue(row["country"])
            self.assertTrue(row["categories"])
            self.assertTrue(row["source_url"])
            self.assertEqual(row["contact_checked_on"], CHECKED_ON)
            self.assertTrue(row["phone"] or row["email"])
            self.assertLessEqual(len(row["website"]), URL_LIMIT)
            self.assertLessEqual(len(row["source_url"]), URL_LIMIT)

    def test_no_duplicate_partner_names(self):
        names = [row["partner_name"] for row in catalog()]
        self.assertEqual(len(names), len(set(names)))

    def test_closed_and_merged_houses_are_marked(self):
        closed = {row["partner_name"]: row for row in catalog() if row["operating_status"] != "Active"}
        for name in ("Pixipixel", "CVP", "Hawk London", "Movietech UK", "Cine Electric Northern Ireland"):
            self.assertIn(name, closed)
            self.assertIn(closed[name]["operating_status"], ("Closed", "Merged"))

    def test_coverage_includes_ireland_northern_ireland_and_uk(self):
        by_country = counts_by_country()
        self.assertGreaterEqual(by_country.get("Ireland", 0), 15)
        self.assertGreaterEqual(by_country.get("Northern Ireland", 0), 6)
        self.assertGreaterEqual(by_country.get("United Kingdom", 0), 20)
        by_category = counts_by_category()
        for category in ("camera", "lighting", "grip", "sound", "AV", "LED", "rigging"):
            self.assertGreater(by_category[category], 0, category)

    def test_seed_plan_has_no_duplicate_suppliers(self):
        plan = seed_plan()
        names = [row["supplier_name"] for row in plan["suppliers"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(plan["active_count"], len(active_houses()))
        closed = {row["partner_name"] for row in catalog() if row["operating_status"] != "Active"}
        self.assertTrue(closed.isdisjoint(set(names)))

    def test_seed_is_idempotent(self):
        store = {}
        first = apply_plan(store)
        second = apply_plan(store)
        self.assertGreater(first["created"]["suppliers"], 0)
        self.assertEqual(second["created"]["suppliers"], 0)
        self.assertEqual(second["created"]["partners"], 0)
        self.assertEqual(second["created"]["contacts"], 0)
        self.assertEqual(second["created"]["addresses"], 0)
        self.assertEqual(first["supplier_count"], second["supplier_count"])
        self.assertEqual(first["partner_count"], len(catalog()))
        suppliers = list(store["suppliers"])
        self.assertEqual(len(suppliers), len(set(suppliers)))

    def test_skip_flag(self):
        self.assertFalse(skip_requested(False))
        self.assertTrue(skip_requested(True))


if __name__ == "__main__":
    unittest.main()
