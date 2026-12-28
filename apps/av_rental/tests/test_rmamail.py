"""Unit tests for zero-PII supplier RMA email analyzer."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import rmamail


class RMAMailTest(unittest.TestCase):
    def test_analyze_extracts_signals_and_scrubs_pii(self):
        res = rmamail.analyze_email(
            subject="RMA ARRI-2026-991 — SkyPanel S60C-02 received",
            body="Unit S60C-02 is at service bench. Contact tech@arri.com or +49 89 3809 0. Tracking 1Z999AA10123456784 ETA 2026-12-05.",
            sender_email="support.bench@arri.com",
            known_units=["S60C-01", "S60C-02"],
        )
        self.assertEqual(res["sender_domain"], "arri.com")
        self.assertEqual(res["brand_hint"], "ARRI")
        self.assertEqual(res["carrier"], "UPS")
        self.assertEqual(res["tracking_number"], "1Z999AA10123456784")
        self.assertEqual(res["estimated_delivery"], "2026-12-05")
        self.assertEqual(res["status"], "At Supplier Bench")
        self.assertEqual(res["matched_units"], ["S60C-02"])
        self.assertNotIn("tech@arri.com", res["sanitized_note"])
        self.assertNotIn("+49 89 3809 0", res["sanitized_note"])


if __name__ == "__main__":
    unittest.main()
