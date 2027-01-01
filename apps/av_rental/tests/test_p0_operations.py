"""Unit tests covering the 32 P0 Core Rental Operations pure-Python engines."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

APP_ROOT = Path(__file__).resolve().parents[1]
if str(APP_ROOT) not in sys.path:
    sys.path.insert(0, str(APP_ROOT))

from av_rental import availability, compliance, domain, pricing, quotes, warehouse


class P0OperationsTest(unittest.TestCase):
    def test_subproject_tree_and_cycle_detection(self):
        projects = [
            {"name": "RP-ROOT", "parent_rental_project": None},
            {"name": "RP-A", "parent_rental_project": "RP-ROOT"},
            {"name": "RP-B", "parent_rental_project": "RP-ROOT"},
            {"name": "RP-A1", "parent_rental_project": "RP-A"},
        ]
        self.assertEqual(
            domain.subproject_tree(projects, "RP-ROOT"),
            ["RP-ROOT", "RP-A", "RP-A1", "RP-B"],
        )
        with self.assertRaises(domain.DomainError):
            domain.subproject_tree(projects, "MISSING")
        with self.assertRaises(domain.DomainError):
            domain.subproject_tree(
                [
                    {"name": "X", "parent_rental_project": "Y"},
                    {"name": "Y", "parent_rental_project": "X"},
                ],
                "X",
            )

    def test_comment_and_temporary_lines_plus_usage_window(self):
        gls = [{"name": "GL-1", "list_name": "Main", "rental_project": "RP-1"}]
        lines = [
            {
                "name": "RL-HDR",
                "gear_list": "GL-1",
                "rental_project": "RP-1",
                "line_type": domain.LINE_TYPE_COMMENT,
                "item_code": "",
                "item_name": "=== Lighting Rig ===",
                "qty": 5,
                "daily_rate": 999,
                "unit_weight_kg": 10,
                "planned_out": "2026-12-01 08:00:00",
                "planned_in": "2026-12-05 18:00:00",
            },
            {
                "name": "RL-TEMP",
                "gear_list": "GL-1",
                "rental_project": "RP-1",
                "line_type": domain.LINE_TYPE_TEMP,
                "item_code": "",
                "item_name": "Custom Rented Haze Machine",
                "qty": 2,
                "daily_rate": 100,
                "unit_weight_kg": 12,
                "planned_out": "2026-12-01 08:00:00",
                "planned_in": "2026-12-05 18:00:00",
                "usage_start": "2026-12-02 09:00:00",
                "usage_end": "2026-12-03 09:00:00",
                "is_subrented": 1,
            },
            {
                "name": "RL-CAT",
                "gear_list": "GL-1",
                "rental_project": "RP-1",
                "line_type": domain.LINE_TYPE_CATALOG,
                "item_code": "LT-SKYPANEL",
                "item_name": "SkyPanel S60-C",
                "qty": 2,
                "daily_rate": 150,
                "unit_weight_kg": 15,
                "planned_out": "2026-12-01 08:00:00",
                "planned_in": "2026-12-02 08:00:00",
                "is_subrented": 0,
            },
        ]
        # Comment line rejects hire events
        with self.assertRaises(domain.DomainError):
            domain.validate_event(
                lines[0],
                [],
                {
                    "event_type": domain.EVENT_ISSUE,
                    "qty": 1,
                    "reason": "test",
                    "actor": "admin",
                    "event_timestamp": "2026-12-01 08:00:00",
                },
            )
        # Logistics ignore comment line weight
        rollup = domain.rollup_logistics(gls, lines)
        self.assertEqual(rollup["total_weight_kg"], 54.0)

        # Pull sheet source filters keep comment section headers
        owned = domain.pull_sheet_rows(gls, lines, [], source_filter="Owned Only")
        self.assertEqual([r["rental_line"] for r in owned], ["RL-HDR", "RL-CAT"])
        subbed = domain.pull_sheet_rows(gls, lines, [], source_filter="Sub-Rented Only")
        self.assertEqual([r["rental_line"] for r in subbed], ["RL-HDR", "RL-TEMP"])

        # Temporary and comment lines do not draw from owned catalog fleet
        self.assertEqual(availability.booking_qty(lines[0], []), 0.0)
        self.assertEqual(availability.booking_qty(lines[1], []), 0.0)
        self.assertEqual(availability.booking_qty(lines[2], []), 2.0)

        # Pricing uses usage_window (1d for RL-TEMP instead of 5d planned_out/in) and skips comment line
        fin = pricing.project_financials(lines, [], profile=pricing.PROFILE_LINEAR)
        self.assertEqual(len(fin["baseline_rows"]), 2)
        self.assertEqual(fin["baseline_total"], 2 * 100 * 1 + 2 * 150 * 1)

    def test_smart_suggestions_deduplicates_existing_items(self):
        lines = [
            {"item_code": "LT-SKY", "item_name": "SkyPanel", "gear_item_type": "LED Panel", "qty": 4},
            {"item_code": "ACC-CLAMP", "item_name": "C-Clamp", "gear_item_type": "Clamp", "qty": 1},
        ]
        companions = {
            "LT-SKY": [
                {"companion_type": "Clamp", "companion_item_code": "ACC-CLAMP", "companion_item_name": "C-Clamp", "qty": 1, "is_required": 1},
                {"companion_type": "Stand", "companion_item_code": "GR-STAND", "companion_item_name": "Combo Stand", "qty": 1, "is_required": 1},
            ]
        }
        sugs = domain.suggest_companions(lines, companions)
        by_code = {s["companion_item_code"]: s for s in sugs}
        self.assertEqual(by_code["ACC-CLAMP"]["suggested_qty"], 3.0)
        self.assertEqual(by_code["GR-STAND"]["suggested_qty"], 4.0)

    def test_six_hour_availability_timeline(self):
        tl = availability.six_hour_availability_timeline(
            items=[{"item_code": "CAM-1", "item_name": "ALEXA 35"}],
            owned_by_item={"CAM-1": 2},
            bookings=[
                {
                    "item_code": "CAM-1",
                    "qty": 3,
                    "start": "2026-12-10 08:00:00",
                    "end": "2026-12-10 17:00:00",
                    "project": "RP-1",
                }
            ],
            subhires=[],
            quarantined_by_item={},
            window_start="2026-12-10 07:00:00",
            window_end="2026-12-11 00:00:00",
        )
        # 06:00, 12:00, 18:00
        self.assertEqual(len(tl["slots"]), 3)
        cells = tl["rows"][0]["cells"]
        self.assertEqual(cells[0]["status"], "shortage")
        self.assertEqual(cells[0]["shortage_qty"], 1.0)
        self.assertEqual(cells[1]["status"], "shortage")
        self.assertEqual(cells[2]["status"], "ok")
        self.assertEqual(cells[2]["available_qty"], 2.0)

    def test_tamper_evident_seal_evaluation(self):
        unit = {"unit_code": "U-1", "seal_number": "SEAL-001", "seal_status": "Sealed"}
        ok = compliance.evaluate_seal(unit, presented_seal="seal-001")
        self.assertEqual(ok["status"], compliance.SEAL_VERIFIED)
        self.assertFalse(ok["tampered"])
        bad = compliance.evaluate_seal(unit, presented_seal="SEAL-999")
        self.assertEqual(bad["status"], compliance.SEAL_BROKEN)
        self.assertTrue(bad["tampered"])
        self.assertTrue(bad["blocking"])

    def test_warehouse_statuses_day_board_cross_dock_and_alt_return(self):
        # Removing locked status must fail
        with self.assertRaises(domain.DomainError):
            warehouse.validate_warehouse_statuses([{"status_name": "Pending", "display_order": 1, "is_locked": 1}])

        # Custom status + allowed transitions
        custom = warehouse.default_warehouse_statuses()
        custom.append(
            {
                "status_name": "QC Hold",
                "display_order": 3,
                "color": "red",
                "is_locked": 0,
                "allowed_next_statuses": "Prepped",
            }
        )
        cfg = warehouse.validate_warehouse_statuses(custom)
        self.assertEqual(len(cfg), 7)
        warehouse.validate_prep_transition("QC Hold", "Prepped", cfg)
        with self.assertRaises(domain.DomainError):
            warehouse.validate_prep_transition("QC Hold", "Loaded", cfg)

        gls = [
            {
                "name": "GL-IN",
                "list_name": "Inbound Show",
                "rental_project": "RP-IN",
                "list_status": "Issued",
                "prep_status": "Out on Hire",
                "vehicle_ref": "VAN-1",
                "warehouse": "Main WH",
                "planned_out": "2026-12-08 08:00:00",
                "planned_in": "2026-12-10 10:00:00",
            },
            {
                "name": "GL-OUT",
                "list_name": "Outbound Show",
                "rental_project": "RP-OUT",
                "list_status": "Planned",
                "prep_status": "Prepped",
                "vehicle_ref": "VAN-2",
                "warehouse": "Main WH",
                "planned_out": "2026-12-10 13:00:00",
                "planned_in": "2026-12-12 18:00:00",
            },
        ]
        lines = [
            {
                "name": "L-IN",
                "gear_list": "GL-IN",
                "rental_project": "RP-IN",
                "item_code": "AU-MIC",
                "qty": 4,
                "unit_weight_kg": 1,
                "warehouse": "Main WH",
                "planned_out": "2026-12-08 08:00:00",
                "planned_in": "2026-12-10 10:00:00",
            },
            {
                "name": "L-OUT",
                "gear_list": "GL-OUT",
                "rental_project": "RP-OUT",
                "item_code": "AU-MIC",
                "qty": 2,
                "unit_weight_kg": 1,
                "warehouse": "Main WH",
                "planned_out": "2026-12-10 13:00:00",
                "planned_in": "2026-12-12 18:00:00",
                "is_subrented": 1,
            },
        ]
        events = [
            {"rental_line": "L-IN", "event_type": domain.EVENT_ISSUE, "qty": 4, "event_timestamp": "2026-12-08 09:00:00"}
        ]
        board = warehouse.build_day_board(
            "2026-12-10",
            gls,
            lines,
            events,
            sub_hires=[{"name": "SH-1", "item_code": "AU-MIC", "qty": 2, "status": "Confirmed", "needed_from": "2026-12-10 09:00:00"}],
            turnaround_hours_by_item={"AU-MIC": 6},
        )
        self.assertEqual(board["summary"]["total_cards"], 2)
        self.assertEqual(board["summary"]["cross_dock_count"], 1)
        self.assertEqual(board["cross_docking"][0]["severity"], "tight")
        self.assertEqual(board["cross_docking"][0]["overlapping_qty"], 2.0)
        self.assertGreaterEqual(board["summary"]["transport_count"], 3)

        plan = warehouse.plan_alternate_warehouse_return(
            gls[0],
            {"L-IN": lines[0]},
            [{"rental_line": "L-IN", "qty": 2}],
            "West Depot",
        )
        self.assertEqual(len(plan["transfer_items"]), 1)
        self.assertEqual(plan["transfer_items"][0]["t_warehouse"], "West Depot")

    def test_factor_curves_discount_groups_moments_partial_and_queue(self):
        curve = [{"day_number": 1, "multiplier": 1.0}, {"day_number": 2, "multiplier": 1.4}, {"day_number": 3, "multiplier": 1.8}]
        self.assertEqual(pricing.charge_factor(2, day_curve=curve), 1.4)
        self.assertEqual(pricing.charge_factor(5, day_curve=curve, extra_day_increment=0.5), 2.8)
        with self.assertRaises(domain.DomainError):
            pricing.charge_factor_from_curve(1, [{"day_number": 1, "multiplier": -1}])

        dg = {
            "default_discount_pct": 5,
            "rules": [
                {"scope_type": "Category", "gear_category": "Lighting", "discount_pct": 10},
                {"scope_type": "Item Type", "gear_item_type": "LED Panel", "discount_pct": 15},
                {"scope_type": "Item", "item_code": "LT-VIP", "discount_pct": 25},
            ],
        }
        self.assertEqual(pricing.resolve_discount_pct(dg, "LT-VIP", "LED Panel", "Lighting"), 25.0)
        self.assertEqual(pricing.resolve_discount_pct(dg, "LT-OTHER", "LED Panel", "Lighting"), 15.0)
        self.assertEqual(pricing.resolve_discount_pct(dg, "LT-OTHER", "HMI", "Lighting"), 10.0)
        self.assertEqual(pricing.resolve_discount_pct(dg, "CAM-1", "Camera", "Camera"), 5.0)
        self.assertEqual(pricing.resolve_discount_pct(dg, "LT-VIP", explicit_discount_pct=40), 40.0)

        moments = pricing.compute_invoice_moments(
            1000,
            [
                {"milestone_label": "Deposit", "percentage": 40},
                {"milestone_label": "Sub A", "subproject": "RP-SUBA", "percentage": 50},
            ],
            subproject_totals={"RP-SUBA": 600},
        )
        self.assertEqual(moments[0]["amount"], 400.0)
        self.assertEqual(moments[1]["amount"], 300.0)

        dep_plan = pricing.build_partial_invoice_plan(1000, 0, percentage=40, label="Deposit")
        self.assertEqual(dep_plan["net_billable"], 400.0)
        final_plan = pricing.build_partial_invoice_plan(1000, 400, deduct_previous=True, is_final=True)
        self.assertEqual(final_plan["deduction_amount"], 400.0)
        self.assertEqual(final_plan["net_billable"], 600.0)
        self.assertEqual(final_plan["remaining_after"], 0.0)

        q = pricing.pending_invoice_rows(
            [
                {"name": "RP-1", "project_status": "Confirmed", "estimated_hire_total": 1000},
                {"name": "RP-2", "project_status": "Confirmed", "estimated_hire_total": 500},
                {"name": "RP-3", "project_status": "Draft", "estimated_hire_total": 900},
            ],
            {"RP-1": 400, "RP-2": 500},
        )
        self.assertEqual([r["rental_project"] for r in q], ["RP-1"])
        self.assertEqual(q[0]["uninvoiced_balance"], 600.0)

    def test_online_quote_digital_signing_and_xss_safety(self):
        token = quotes.generate_quote_token()
        self.assertGreaterEqual(len(token), 32)
        proj = {
            "name": "RP-Q1",
            "project_title": "<script>alert(1)</script> Show",
            "customer": "Acme Productions",
            "currency": "EUR",
            "planned_start": "2026-12-20 09:00:00",
            "planned_end": "2026-12-22 18:00:00",
            "quote_expires_at": "2026-12-30 23:59:59",
            "contract_status": "Sent",
        }
        payload = quotes.build_quote_payload(
            proj,
            [{"name": "GL-1", "list_name": "Main"}],
            [{"name": "RL-1", "gear_list": "GL-1", "item_code": "CAM-1", "item_name": "ALEXA 35", "qty": 1, "daily_rate": 500, "line_total": 750}],
            {"baseline_total": 750, "extension_total": 0, "grand_total": 750},
        )
        strokes = [[[10, 20], [50, 40], [100, 30]]]
        cert = quotes.evaluate_quote_acceptance(
            proj,
            payload,
            "2026-12-25 12:00:00",
            signer_name="Jane Producer",
            signer_email="jane@acme.example",
            signature_strokes=strokes,
            accepted_terms=True,
        )
        self.assertEqual(cert["contract_status"], "Signed")
        self.assertEqual(len(cert["signature_hash"]), 64)
        self.assertTrue(cert["signature_svg"].startswith('<svg xmlns="http://www.w3.org/2000/svg"'))

        # Re-signing fails
        signed_proj = {**proj, **cert}
        with self.assertRaises(domain.DomainError):
            quotes.evaluate_quote_acceptance(signed_proj, payload, "2026-12-25 12:05:00", "Jane", "jane@acme.example", strokes)

        # Contract HTML escapes script tags and embeds digest
        html_doc = quotes.render_contract_html(signed_proj, payload)
        self.assertNotIn("<script>", html_doc)
        self.assertIn(cert["signature_hash"], html_doc)

        # Expired quote rejected
        with self.assertRaises(domain.DomainError):
            quotes.evaluate_quote_acceptance(proj, payload, "2027-01-05 12:00:00", "Jane", "jane@acme.example", strokes)


if __name__ == "__main__":
    unittest.main()
