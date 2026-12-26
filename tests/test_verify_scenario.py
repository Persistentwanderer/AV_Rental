"""Unit tests for scripts/trial/verify-scenario.py invariant checks."""

from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("verify_scenario", ROOT / "scripts" / "trial" / "verify-scenario.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def valid_evidence() -> dict:
    truck_a_initial = {
        "id": "A",
        "version": 2,
        "starts_at": "2026-11-12T08:00:00Z",
        "ends_at": "2026-11-14T18:00:00Z",
        "lines": [{"id": "LA1", "qty": 12}],
    }
    truck_b_snapshot = {
        "id": "B",
        "version": 2,
        "starts_at": "2026-11-12T08:00:00Z",
        "ends_at": "2026-11-14T18:00:00Z",
        "lines": [{"id": "LB1", "qty": 8}],
    }
    return {
        "tree_initial": {"id": "R0", "children": [{"id": "A"}, {"id": "B"}]},
        "accessory_line": {"id": "ACC1", "parent_line_id": "LB1"},
        "dispatch_traces": {"a": [{"id": "DA1"}], "b": [{"id": "DB1"}]},
        "partial_return": {
            "a_returned_count": 6,
            "a_exception_count": 2,
            "b_before": copy.deepcopy(truck_b_snapshot),
            "b_after": copy.deepcopy(truck_b_snapshot),
        },
        "extension": {
            "a_before": copy.deepcopy(truck_a_initial),
            "a_after": copy.deepcopy(truck_a_initial),
            "a1": {
                "id": "A1",
                "parent_id": "A",
                "starts_at": "2026-11-15T08:00:00Z",
                "ends_at": "2026-11-17T18:00:00Z",
                "lines": [{"id": "LA1-EXT", "qty": 6}],
            },
            "b_before": copy.deepcopy(truck_b_snapshot),
            "b_after": copy.deepcopy(truck_b_snapshot),
        },
        "independent_close": {"b_status": "closed", "a_status": "partially_returned"},
        "root_complete": {
            "r0_status": "completed",
            "before": {"a": "partially_returned", "a1": "enquiry", "b": "closed"},
            "after": {"a": "partially_returned", "a1": "enquiry", "b": "closed"},
        },
    }


class TestScenarioVerifier(unittest.TestCase):
    def test_valid_evidence_passes_all_checks(self) -> None:
        result = MODULE.evaluate_scenario_evidence(valid_evidence())
        self.assertEqual(result["verdict"], "PASS")
        self.assertEqual(result["passed_count"], 7)
        md = MODULE.format_markdown_report(result)
        self.assertIn("**PASS**", md)

    def test_mutated_sibling_b_fails_step_4(self) -> None:
        ev = valid_evidence()
        ev["partial_return"]["b_after"]["version"] = 3
        result = MODULE.evaluate_scenario_evidence(ev)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertFalse(result["checks"][3]["passed"])

    def test_mutated_original_a_on_extend_fails_step_5(self) -> None:
        ev = valid_evidence()
        ev["extension"]["a_after"]["ends_at"] = "2026-11-17T18:00:00Z"
        result = MODULE.evaluate_scenario_evidence(ev)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertFalse(result["checks"][4]["passed"])

    def test_cascading_root_complete_fails_step_7(self) -> None:
        ev = valid_evidence()
        ev["root_complete"]["after"]["a1"] = "completed"
        result = MODULE.evaluate_scenario_evidence(ev)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertFalse(result["checks"][6]["passed"])

    def test_redact_secret(self) -> None:
        token = "super-secret-sanctum-token-123"
        raw = f"Authorization: Bearer {token}"
        self.assertEqual(MODULE.redact_secret(raw, token), "Authorization: Bearer [REDACTED]")

    def test_empty_evidence_never_passes(self) -> None:
        result = MODULE.evaluate_scenario_evidence({})
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["passed_count"], 0)


if __name__ == "__main__":
    unittest.main()
