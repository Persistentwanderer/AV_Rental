"""Offline checks for the studio directory seed."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental.studios import (
    delivery_address,
    directory_counts,
    filter_studios,
    load_directory,
    validate_directory,
)


class StudioDirectoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = load_directory()
        cls.errors = validate_directory(cls.payload)
        cls.by_id = {row["id"]: row for row in cls.payload["studios"]}

    def test_directory_validates(self):
        self.assertEqual(self.errors, [])

    def test_priority_studios_and_inactive_names(self):
        for sid in (
            "ardmore-studios",
            "troy-studios",
            "ashford-studios",
            "titanic-studios",
            "belfast-harbour-studios",
            "loop-studios",
            "studio-ulster",
            "great-point-studios-cardiff",
        ):
            self.assertEqual(self.by_id[sid]["status"], "Active", sid)
        self.assertEqual(self.by_id["limelight-belfast-not-studio"]["status"], "Not a studio")
        self.assertEqual(self.by_id["pinewood-atlanta-rebranded"]["status"], "Rebranded")
        self.assertEqual(self.by_id["studio-ireland-unverified"]["status"], "Unverified")
        counts = directory_counts(self.payload)
        self.assertGreaterEqual(counts["studios_by_market"].get("Ireland", 0), 8)
        self.assertGreaterEqual(counts["studios_by_market"].get("Northern Ireland", 0), 5)
        self.assertGreaterEqual(counts["active_studios"], 35)
        self.assertGreaterEqual(counts["studios_by_market"].get("France", 0), 12)
        self.assertGreaterEqual(counts["studios_by_market"].get("United Kingdom", 0), 15)
        self.assertGreaterEqual(counts["studios_by_market"].get("United States", 0), 15)

    def test_ardmore_links_the_onsite_lighting_desk(self):
        suppliers = self.by_id["ardmore-studios"]["onsite_suppliers"]
        self.assertEqual(suppliers[0]["rental_house_id"], "teach-solais")
        self.assertEqual(suppliers[0]["branch_id"], "teach-solais-ardmore")

    def test_delivery_address_includes_gate_notes_and_stage_filter(self):
        troy = self.by_id["troy-studios"]
        text = delivery_address(troy)
        self.assertIn("V94 A6F4", text)
        self.assertIn("Main gate", text)
        large = filter_studios(self.payload, studio_type="Film and TV", min_stage_sqm=2000)
        self.assertTrue(any(row["id"] == "troy-studios" for row in large))
        self.assertFalse(any(row["id"] == "mill-studios-dublin" for row in large))

    def test_active_studios_have_a_website_or_confirmation_url(self):
        for studio in self.payload["studios"]:
            if studio["status"] != "Active":
                continue
            website = (studio.get("website") or "").strip()
            self.assertTrue(website.startswith("http"), studio["id"])

    def test_blank_contacts_are_flagged(self):
        for studio in self.payload["studios"]:
            if studio["status"] != "Active":
                continue
            flagged = set(studio.get("unverified_fields") or [])
            for field in ("phone", "email", "street", "postcode"):
                if not (studio.get(field) or "").strip():
                    self.assertIn(field, flagged, f"{studio['id']} {field}")
