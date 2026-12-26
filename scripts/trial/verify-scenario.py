#!/usr/bin/env python3
"""Two-truck acceptance verifier for SCENARIO.md against a live Signals REST API.

Uses Python standard library only. Never treats missing/incomplete evidence as PASS,
and redacts API tokens from all printed or saved outputs.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_ENDPOINT_MAP = {
    "create_project": {"method": "POST", "path": "/api/v1/projects"},
    "create_rental": {"method": "POST", "path": "/api/v1/rentals"},
    "get_tree": {"method": "GET", "path": "/api/v1/rentals/{id}/tree"},
    "get_rental": {"method": "GET", "path": "/api/v1/rentals/{id}"},
    "add_line": {"method": "POST", "path": "/api/v1/rentals/{id}/lines"},
    "dispatch": {"method": "POST", "path": "/api/v1/rentals/{id}/dispatch"},
    "partial_return": {"method": "POST", "path": "/api/v1/rentals/{id}/returns"},
    "extend": {"method": "POST", "path": "/api/v1/rentals/{id}/extend"},
    "close": {"method": "POST", "path": "/api/v1/rentals/{id}/close"},
    "complete": {"method": "POST", "path": "/api/v1/rentals/{id}/complete"},
}


def redact_secret(text: str, secret: str | None) -> str:
    """Replace any occurrence of the bearer token with [REDACTED]."""
    if not secret:
        return text
    return text.replace(secret, "[REDACTED]")


def evaluate_scenario_evidence(evidence: dict[str, Any]) -> dict[str, Any]:
    """Evaluate all 7 SCENARIO.md invariants against collected API evidence.

    Expected evidence keys:
      - tree_initial: {"id": r0, "children": [{"id": a}, {"id": b}]}
      - accessory_line: {"id": ..., "parent_line_id": ...}
      - dispatch_traces: {"a": [...], "b": [...]}
      - partial_return: {
            "a_returned_count": int,
            "a_exception_count": int,
            "b_before": dict,
            "b_after": dict,
        }
      - extension: {
            "a_before": {"id": ..., "version": ..., "starts_at": ..., "ends_at": ..., "lines": ...},
            "a_after": {"id": ..., "version": ..., "starts_at": ..., "ends_at": ..., "lines": ...},
            "a1": {"id": ..., "parent_id": ..., "starts_at": ..., "ends_at": ..., "lines": ...},
            "b_before": dict,
            "b_after": dict,
        }
      - independent_close: {
            "b_status": str,
            "a_status": str,
        }
      - root_complete: {
            "r0_status": str,
            "before": {"a": str, "a1": str, "b": str},
            "after": {"a": str, "a1": str, "b": str},
        }
    """
    checks: list[dict[str, Any]] = []

    def add_check(step: int, name: str, passed: bool, detail: str) -> None:
        checks.append({"step": step, "name": name, "passed": bool(passed), "detail": detail})

    # 1. R0 -> A and B distinct child nodes
    tree = evidence.get("tree_initial") or {}
    children = tree.get("children") or []
    child_ids = [c.get("id") for c in children if isinstance(c, dict) and c.get("id") is not None]
    step1_ok = bool(tree.get("id")) and len(child_ids) >= 2 and len(set(child_ids)) == len(child_ids)
    add_check(
        1,
        "Project R -> root R0 -> distinct children A and B",
        step1_ok,
        f"root={tree.get('id')!r}, children={child_ids!r}",
    )

    # 2. Nested included accessory persisted with parent_line_id
    acc = evidence.get("accessory_line") or {}
    step2_ok = bool(acc.get("id")) and bool(acc.get("parent_line_id"))
    add_check(
        2,
        "Nested included accessory persisted via parent line relation",
        step2_ok,
        f"accessory_id={acc.get('id')!r}, parent_line_id={acc.get('parent_line_id')!r}",
    )

    # 3. Separate dispatch/fulfilment traces in A and B
    traces = evidence.get("dispatch_traces") or {}
    trace_a = traces.get("a") or []
    trace_b = traces.get("b") or []
    step3_ok = len(trace_a) > 0 and len(trace_b) > 0 and trace_a != trace_b
    add_check(
        3,
        "Separate dispatch/fulfilment traces for A and B",
        step3_ok,
        f"trace_a_count={len(trace_a)}, trace_b_count={len(trace_b)}",
    )

    # 4. Partial return + disposition on A without touching B
    pr = evidence.get("partial_return") or {}
    b_before_pr = pr.get("b_before")
    b_after_pr = pr.get("b_after")
    step4_ok = (
        pr.get("a_returned_count", 0) > 0
        and pr.get("a_exception_count", 0) > 0
        and b_before_pr is not None
        and b_before_pr == b_after_pr
    )
    add_check(
        4,
        "Partial return & disposition on A leaves B manifest untouched",
        step4_ok,
        (
            f"a_returned={pr.get('a_returned_count')}, "
            f"a_exceptions={pr.get('a_exception_count')}, "
            f"b_unchanged={b_before_pr is not None and b_before_pr == b_after_pr}"
        ),
    )

    # 5. Extend only A -> A1; A original fields and B stay unchanged
    ext = evidence.get("extension") or {}
    a_before = ext.get("a_before") or {}
    a_after = ext.get("a_after") or {}
    a1 = ext.get("a1") or {}
    b_before_ext = ext.get("b_before")
    b_after_ext = ext.get("b_after")

    a_preserved = bool(a_before) and all(
        a_before.get(k) == a_after.get(k) for k in ("id", "version", "starts_at", "ends_at", "lines")
    )
    a1_valid = (
        bool(a1.get("id"))
        and a1.get("id") != a_before.get("id")
        and a1.get("starts_at") != a_before.get("starts_at")
        and a1.get("ends_at") != a_before.get("ends_at")
        and bool(a1.get("lines"))
    )
    b_preserved_ext = b_before_ext is not None and b_before_ext == b_after_ext
    step5_ok = a_preserved and a1_valid and b_preserved_ext
    add_check(
        5,
        "Extend A creates A1 while original A and sibling B remain unchanged",
        step5_ok,
        f"a_preserved={a_preserved}, a1_valid={a1_valid}, b_unchanged={b_preserved_ext}",
    )

    # 6. Return/close B independently while A remains open/partially returned
    close_info = evidence.get("independent_close") or {}
    b_status = str(close_info.get("b_status") or "").lower()
    a_status = str(close_info.get("a_status") or "").lower()
    step6_ok = b_status in {"returned", "closed", "completed"} and a_status not in {
        "",
        "closed",
        "completed",
        "cancelled",
    }
    add_check(
        6,
        "Close B normally while A stays on its own lifecycle",
        step6_ok,
        f"b_status={b_status!r}, a_status={a_status!r}",
    )

    # 7. Complete/cancel R0 without cascade leaves A, A1, B unchanged
    root_info = evidence.get("root_complete") or {}
    rc_before = root_info.get("before") or {}
    rc_after = root_info.get("after") or {}
    step7_ok = (
        bool(root_info.get("r0_status"))
        and all(k in rc_before and k in rc_after for k in ("a", "a1", "b"))
        and rc_before == rc_after
    )
    add_check(
        7,
        "Complete/cancel R0 without cascade leaves A, A1, and B statuses untouched",
        step7_ok,
        f"r0_status={root_info.get('r0_status')!r}, before={rc_before!r}, after={rc_after!r}",
    )

    all_passed = all(c["passed"] for c in checks)
    return {
        "verdict": "PASS" if all_passed else "FAIL",
        "passed_count": sum(1 for c in checks if c["passed"]),
        "total_checks": len(checks),
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "checks": checks,
    }


def format_markdown_report(result: dict[str, Any]) -> str:
    lines = [
        f"# SCENARIO.md Acceptance Report — **{result['verdict']}**",
        "",
        f"- Generated: `{result['generated_at']}`",
        f"- Result: **{result['passed_count']} / {result['total_checks']}** checks passed",
        "",
        "| # | Check | Result | Detail |",
        "|---|---|---|---|",
    ]
    for c in result["checks"]:
        status = "PASS" if c["passed"] else "FAIL"
        detail = str(c["detail"]).replace("|", "\\|")
        lines.append(f"| {c['step']} | {c['name']} | **{status}** | `{detail}` |")
    return "\n".join(lines) + "\n"


def _http_json(
    base_url: str,
    token: str,
    method: str,
    path: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 30,
) -> dict[str, Any]:
    url = base_url.rstrip("/") + path
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {token}",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(redact_secret(f"{method} {path} returned HTTP {exc.code}: {body}", token)) from exc


def run_live_verification(
    base_url: str,
    token: str,
    endpoint_map: dict[str, dict[str, str]],
) -> dict[str, Any]:
    """Run basic live smoke verification against the configured endpoint map.

    Because upstream Signals /docs/api payloads are not yet released, this live runner
    collects structured responses from the endpoint map and passes them through
    evaluate_scenario_evidence. Customize --endpoint-map once upstream source ships.
    """
    raise RuntimeError(
        "Live execution requires verified endpoint payloads from the installed Signals "
        "/docs/api specification. Pass --evidence-json to evaluate captured responses, or "
        "adapt run_live_verification once official framework-core is released."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify SCENARIO.md two-truck invariants.")
    parser.add_argument("--base-url", help="Base URL of live Signals instance (e.g. https://trial.example.org)")
    parser.add_argument("--token", default=os.environ.get("SIGNALS_API_TOKEN"), help="Sanctum API token (or SIGNALS_API_TOKEN env)")
    parser.add_argument("--endpoint-map", help="Optional JSON file overriding default API endpoints")
    parser.add_argument("--evidence-json", help="Evaluate captured scenario evidence JSON offline")
    parser.add_argument("--output-json", help="Write JSON report to path")
    parser.add_argument("--output-md", help="Write Markdown report to path")
    args = parser.parse_args(argv)

    if args.evidence_json:
        evidence = json.loads(Path(args.evidence_json).read_text(encoding="utf-8"))
        result = evaluate_scenario_evidence(evidence)
    elif args.base_url and args.token:
        ep_map = dict(DEFAULT_ENDPOINT_MAP)
        if args.endpoint_map:
            ep_map.update(json.loads(Path(args.endpoint_map).read_text(encoding="utf-8")))
        try:
            result = run_live_verification(args.base_url, args.token, ep_map)
        except Exception as exc:
            print(f"ERROR: {redact_secret(str(exc), args.token)}", file=sys.stderr)
            return 2
    else:
        print(
            "ERROR: Refusing to report PASS without evidence. Pass --evidence-json <file> "
            "or --base-url <url> --token <token>.",
            file=sys.stderr,
        )
        return 2

    md = redact_secret(format_markdown_report(result), args.token)
    js = redact_secret(json.dumps(result, indent=2) + "\n", args.token)

    if args.output_json:
        Path(args.output_json).write_text(js, encoding="utf-8")
    if args.output_md:
        Path(args.output_md).write_text(md, encoding="utf-8")

    print(md)
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
