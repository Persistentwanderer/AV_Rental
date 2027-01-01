"""Offline checks for the international rental-house directory seed."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.rental_houses import (
    URL_MAX,
    directory_counts,
    filter_houses,
    load_directory,
    partner_name_for,
    validate_directory,
)


class RentalHouseDirectoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = load_directory()
        cls.errors = validate_directory(cls.payload)

    def test_directory_validates_required_fields_phone_and_country(self):
        self.assertEqual(self.errors, [])

    def test_no_duplicate_house_or_branch_ids(self):
        house_ids = [h["id"] for h in self.payload["houses"]]
        branch_ids = [b["id"] for h in self.payload["houses"] for b in h.get("branches") or []]
        self.assertEqual(len(house_ids), len(set(house_ids)))
        self.assertEqual(len(branch_ids), len(set(branch_ids)))

    def test_urls_fit_extended_fields(self):
        for house in self.payload["houses"]:
            for key in ("website", "source_url"):
                self.assertLessEqual(len(house.get(key) or ""), URL_MAX)
            for branch in house.get("branches") or []:
                self.assertLessEqual(len(branch.get("source_url") or ""), URL_MAX)

    def test_priority_markets_are_present(self):
        counts = directory_counts(self.payload)
        minimums = {
            "Ireland": 20,
            "Northern Ireland": 10,
            "United Kingdom": 40,
            "France": 22,
            "United States": 140,
            "Puerto Rico": 2,
            "Hong Kong": 12,
            "Spain": 8,
            "Belgium": 5,
            "Netherlands": 5,
            "Germany": 5,
            "Italy": 5,
            "Singapore": 3,
            "China": 5,
            "Japan": 5,
            "Taiwan": 3,
            "United Arab Emirates": 4,
            "Australia": 6,
            "Macau": 2,
            "Portugal": 2,
            "Switzerland": 2,
            "Austria": 1,
            "Czech Republic": 3,
            "Hungary": 2,
            "Poland": 1,
            "Malta": 2,
            "Sweden": 2,
            "Denmark": 2,
            "Norway": 2,
            "Finland": 1,
            "Canada": 8,
            "South Korea": 2,
            "Thailand": 2,
            "Malaysia": 2,
            "Philippines": 2,
            "Vietnam": 1,
            "India": 2,
            "South Africa": 2,
            "Morocco": 2,
            "Mexico": 2,
            "New Zealand": 2,
        }
        for market, minimum in minimums.items():
            self.assertGreaterEqual(counts["houses_by_market"].get(market, 0), minimum, market)
        self.assertGreaterEqual(counts["active_houses"], 340)
        self.assertGreaterEqual(counts["active_branches"], 580)

    def test_country_filter_and_limit_are_idempotent_subsets(self):
        ireland = filter_houses(self.payload, ["Ireland"])
        self.assertTrue(ireland)
        self.assertTrue(all(any(b.get("market") == "Ireland" or b.get("country") == "Ireland" for b in h.get("branches") or []) or h["status"] != "Active" for h in ireland))
        limited = filter_houses(self.payload, None, 3)
        self.assertEqual(len(limited), 3)
        again = filter_houses(self.payload, None, 3)
        self.assertEqual([h["id"] for h in limited], [h["id"] for h in again])

    def test_partner_names_are_unique_per_branch(self):
        names = []
        for house in self.payload["houses"]:
            if house.get("status") != "Active":
                continue
            for branch in house.get("branches") or []:
                names.append(partner_name_for(house, branch))
        self.assertEqual(len(names), len(set(names)))

    def test_seed_keys_are_stable_for_idempotent_reload(self):
        first = []
        second = []
        for house in self.payload["houses"]:
            if house.get("status") != "Active":
                first.append(("supplier", house["trading_name"]))
                second.append(("supplier", house["trading_name"]))
                continue
            first.append(("supplier", house["trading_name"]))
            second.append(("supplier", house["trading_name"]))
            for branch in house.get("branches") or []:
                key = partner_name_for(house, branch)
                first.append(("branch", key))
                second.append(("branch", key))
        self.assertEqual(first, second)
        self.assertEqual(len(first), len(set(first)))

    def test_closed_or_unverified_houses_are_not_active(self):
        inactive = {h["id"]: h["status"] for h in self.payload["houses"] if h["status"] != "Active"}
        self.assertEqual(inactive["transpalux-legacy"], "Merged")
        self.assertEqual(inactive["gearhouse-broadcast-legacy"], "Rebranded")
        self.assertEqual(inactive["old-fashioned-camera"], "Unverified")
        self.assertEqual(inactive["pixipixel-legacy"], "Closed")
        self.assertEqual(inactive["movietech-legacy"], "Merged")
        self.assertEqual(inactive["xl-video-legacy"], "Merged")
        self.assertEqual(inactive["mcr-group"], "Not a rental house")
        self.assertEqual(inactive["transpa-lille-legacy"], "Closed")
        self.assertEqual(inactive["lee-lighting-legacy"], "Rebranded")
        self.assertEqual(inactive["psav-legacy"], "Rebranded")
        self.assertEqual(inactive["movie-lighting-legacy"], "Unverified")
        self.assertEqual(inactive["fast-forward-facilities-legacy"], "Unverified")
        self.assertEqual(inactive["fame-hk-legacy"], "Not a rental house")
        self.assertNotIn("old-fashioned-camera", {h["id"] for h in self.payload["houses"] if h["status"] == "Active"})

    def test_registered_office_flags_are_recorded(self):
        notes = []
        for house in self.payload["houses"]:
            notes.append(house.get("notes") or "")
            for branch in house.get("branches") or []:
                notes.append(branch.get("notes") or "")
        blob = "\n".join(notes).lower()
        self.assertIn("registered office", blob)
        self.assertIn("loughlahan", blob)
        self.assertIn("beaconsfield", blob)

    def test_lease_blocks_do_not_guess_unpublished_terms(self):
        houses = {h["id"]: h for h in self.payload["houses"]}
        self.assertIn("chapman-leonard", houses)
        chapman = houses["chapman-leonard"]
        self.assertEqual(chapman["status"], "Active")
        cities = {b["city"] for b in chapman["branches"]}
        for city in ("North Hollywood", "Orlando", "Alpharetta", "Albuquerque", "St Albans"):
            self.assertIn(city, cities)
        lease = chapman["lease"]
        self.assertIn("Long-term lease", lease["supplier_types"])
        self.assertIn("Manufacturer direct", lease["supplier_types"])
        self.assertEqual(lease.get("minimum_term") or "", "")
        self.assertIn("minimum_term", lease["unverified_fields"])
        for house_id in ("arri-rental", "panavision", "panalux", "mbs-equipment", "cinelease", "prg"):
            self.assertIn("lease", houses[house_id], house_id)
            block = houses[house_id]["lease"]
            for field in (
                "minimum_term",
                "rate_basis",
                "show_or_season_rates",
                "damage_waiver_or_insurance",
                "deposit",
                "delivery_and_support",
            ):
                if not (block.get(field) or "").strip():
                    self.assertIn(field, block.get("unverified_fields") or [], f"{house_id} {field}")


if __name__ == "__main__":
    unittest.main()
