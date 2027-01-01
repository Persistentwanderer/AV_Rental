"""Unit tests for pure-Python partner sub-rental routing, Google Maps URLs, and crew/courier checks."""

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from av_rental import availability, departments, routing


class RoutingTest(unittest.TestCase):
    def test_road_distance_and_google_maps_urls(self):
        orig = {"id": "PAR", "name": "Paris Main", "address": "Saint-Denis", "lat": 48.9182, "lng": 2.3578}
        pan = {"id": "PAN", "name": "Pantin", "address": "Pantin, FR", "lat": 48.8942, "lng": 2.4090, "dock_load_minutes": 20}
        dist = routing.road_distance_km(orig["lat"], orig["lng"], pan["lat"], pan["lng"])
        self.assertGreaterEqual(dist, 4.0)
        self.assertLessEqual(dist, 9.0)
        self.assertGreaterEqual(routing.estimate_drive_minutes(dist), 8)
        url = routing.google_maps_route_url(orig, [pan], True)
        self.assertIn("https://www.google.com/maps/dir/?", url)
        self.assertIn("waypoints=", url)

    def test_optimize_route_multi_stop(self):
        orig = {"id": "PAR", "name": "Paris Main", "lat": 48.9182, "lng": 2.3578}
        stops = [
            {"id": "BAG", "name": "Bagnolet", "lat": 48.8692, "lng": 2.4184, "dock_load_minutes": 15},
            {"id": "PAN", "name": "Pantin", "lat": 48.8942, "lng": 2.4090, "dock_load_minutes": 20},
            {"id": "SD", "name": "Saint-Denis", "lat": 48.9362, "lng": 2.3574, "dock_load_minutes": 15},
        ]
        plan = routing.optimize_route(orig, stops, datetime(2026, 11, 12, 7, 0, tzinfo=timezone.utc))
        self.assertEqual(len(plan["stops"]), 3)
        self.assertGreater(plan["total_distance_km"], 0)
        self.assertGreater(plan["average_stop_distance_km"], 0)

    def test_crew_pickup_and_courier_cutoff(self):
        target = datetime(2026, 11, 12, 10, 0, tzinfo=timezone.utc)
        busy = [{"crew_ref": "C1", "start": target - timedelta(hours=2), "end": target + timedelta(hours=1), "label": "Stage"}]
        ok = routing.find_crew_pickup_slot(["C1"], busy, 60, target)
        self.assertTrue(ok["available"])
        self.assertFalse(ok["delayed"])

        full = [{"crew_ref": "C1", "start": target - timedelta(hours=24), "end": target + timedelta(hours=24), "label": "Tour"}]
        blocked = routing.find_crew_pickup_slot(["C1"], full, 60, target, target + timedelta(hours=6))
        self.assertFalse(blocked["available"])

        ready = routing.compute_courier_ready_at(datetime(2026, 11, 12, 16, 0, tzinfo=timezone.utc), 18, 15, 45)
        self.assertEqual(ready, datetime(2026, 11, 14, 3, 45, tzinfo=timezone.utc))

    def test_turnaround_blocked_subhire_and_unavailable_redaction(self):
        settings = {
            "default_turnaround_hours": 12,
            "category_turnaround_hours": {"Power & Distribution": 48},
            "sku_turnaround_hours": {"SOCA-25": 72},
        }
        self.assertEqual(availability.turnaround_hours_for(settings, "SOCA-25", "Power & Distribution"), 72)
        self.assertEqual(availability.turnaround_hours_for(settings, "DIM-12", "Power & Distribution"), 48)
        self.assertEqual(availability.turnaround_hours_for(settings, "CAM-1", "Camera Bodies"), 12)

        rows = availability.availability_rows(
            [{"item_code": "SPOT", "item_name": "Spot"}],
            {"SPOT": 2},
            [{"item_code": "SPOT", "qty": 2, "start": "2026-11-12 09:00:00", "end": "2026-11-14 18:00:00", "project": "Secret Gala"}],
            [{"item_code": "SPOT", "qty": 4, "status": "Confirmed", "needed_from": "2026-11-12 09:00:00", "needed_until": "2026-11-14 18:00:00", "logistics_blocked": True}],
            {},
            "2026-11-12 00:00:00",
            "2026-11-15 00:00:00",
        )
        self.assertEqual(rows[0]["subhire_qty"], 0.0)
        red = availability.redact_availability_rows(rows, can_view_project_names=False)
        self.assertEqual(red[0]["conflicting_projects"], "Unavailable")
        self.assertNotIn("Secret", str(red))

    def test_department_grouping(self):
        grp = departments.group_by_department(
            [{"code": "A", "category": "Camera Bodies"}, {"code": "B", "category": "Lighting"}, {"code": "C", "category": "Consumables"}],
            key_fn=lambda x: x["category"],
        )
        self.assertEqual([g["label"] for g in grp], ["Camera", "Lighting", "Location & Consumables"])


if __name__ == "__main__":
    unittest.main()
