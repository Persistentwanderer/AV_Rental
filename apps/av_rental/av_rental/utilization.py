"""Fleet utilization, ROI, payback, and buy-vs-sub-hire analytics.

Zero Frappe imports so calculations can be verified purely in unit tests.
"""

from __future__ import annotations

from collections import defaultdict

from av_rental import availability, domain, pricing


def _overlap_days(start_a, end_a, start_b, end_b) -> float:
    lo = max(start_a, start_b)
    hi = min(end_a, end_b)
    if hi <= lo:
        return 0.0
    return (hi - lo).total_seconds() / 86400.0


def compute_utilization_rows(
    items: list[dict],
    owned_by_item: dict[str, float],
    lines: list[dict],
    events: list[dict],
    subhires: list[dict],
    window_start,
    window_end,
) -> list[dict]:
    """Compute per-item utilization %, prorated hire revenue, ROI %, and buy-more signals."""
    win_start = domain.parse_dt(window_start)
    win_end = domain.parse_dt(window_end)
    if win_start is None or win_end is None or win_end <= win_start:
        raise domain.DomainError("window_end must be after window_start")
    window_days = max(1.0, (win_end - win_start).total_seconds() / 86400.0)

    events_by_line: dict[str, list[dict]] = defaultdict(list)
    for ev in events:
        if ev.get("rental_line"):
            events_by_line[ev["rental_line"]].append(ev)

    item_meta = {row["item_code"]: row for row in items if row.get("item_code")}
    hired_unit_days: dict[str, float] = defaultdict(float)
    hire_revenue: dict[str, float] = defaultdict(float)
    replacement_sample: dict[str, float] = {}

    for line in lines:
        code = line.get("item_code")
        if not code or line.get("is_consumable"):
            continue
        line_events = events_by_line.get(line.get("name"), [])
        q = availability.booking_qty(line, line_events)
        if q <= 0:
            continue
        start = domain.parse_dt(line.get("planned_out"))
        end = domain.effective_expected_in(line, line_events)
        if start is None or end is None or end <= start:
            continue
        overlap = _overlap_days(start, end, win_start, win_end)
        if overlap <= 0:
            continue
        total_line_days = max(1e-6, (end - start).total_seconds() / 86400.0)
        line_total = float(line.get("line_total") or 0)
        hired_unit_days[code] += q * overlap
        hire_revenue[code] += line_total * min(1.0, overlap / total_line_days)
        if float(line.get("replacement_value") or 0) > 0 and code not in replacement_sample:
            replacement_sample[code] = float(line["replacement_value"])

    subhire_count: dict[str, int] = defaultdict(int)
    subhire_unit_days: dict[str, float] = defaultdict(float)
    subhire_cost: dict[str, float] = defaultdict(float)

    for sh in subhires:
        if sh.get("status") not in ("Confirmed", "Received"):
            continue
        code = sh.get("item_code")
        if not code:
            continue
        s_start = domain.parse_dt(sh.get("needed_from"))
        s_end = domain.parse_dt(sh.get("needed_until"))
        if s_start is None or s_end is None or s_end <= s_start:
            continue
        overlap = _overlap_days(s_start, s_end, win_start, win_end)
        if overlap <= 0:
            continue
        sq = domain.qty(sh.get("qty"))
        days = pricing.hire_days(s_start, s_end)
        factor = pricing.charge_factor(days, pricing.PROFILE_3_DAY_WEEK)
        subhire_count[code] += 1
        subhire_unit_days[code] += sq * overlap
        subhire_cost[code] += sq * float(sh.get("supplier_rate") or 0) * factor

    all_codes = sorted(
        set(item_meta.keys())
        | set(owned_by_item.keys())
        | set(hired_unit_days.keys())
        | set(subhire_count.keys())
    )

    rows = []
    for code in all_codes:
        meta = item_meta.get(code, {})
        owned = max(0.0, domain.qty(owned_by_item.get(code, 0)))
        capacity = owned * window_days
        hired_days = round(hired_unit_days.get(code, 0.0), 2)
        rev = round(hire_revenue.get(code, 0.0), 2)
        sh_cnt = int(subhire_count.get(code, 0))
        sh_days = round(subhire_unit_days.get(code, 0.0), 2)
        sh_cost = round(subhire_cost.get(code, 0.0), 2)

        unit_rep = float(meta.get("valuation_rate") or replacement_sample.get(code) or 0)
        rep_total = round(owned * unit_rep, 2)

        util_pct = min(999.9, round((hired_days / capacity) * 100.0, 1)) if capacity > 0 else 0.0
        roi_pct = round((rev / rep_total) * 100.0, 1) if rep_total > 0 else 0.0
        monthly_rev = (rev / window_days) * 30.0
        payback_months = round(rep_total / monthly_rev, 1) if monthly_rev > 0 and rep_total > 0 else 0.0

        if sh_cnt >= 2 or (sh_cnt >= 1 and util_pct >= 60.0):
            rec = "Buy More (Frequent Sub-Hire)"
        elif util_pct >= 75.0:
            rec = "High Demand (>75%)"
        elif util_pct >= 20.0:
            rec = "Healthy"
        elif owned > 0:
            rec = "Underutilized (<20%)"
        else:
            rec = "No Stock / Sub-Hire Only"

        rows.append(
            {
                "item_code": code,
                "item_name": meta.get("item_name") or code,
                "category": meta.get("av_gear_category") or meta.get("category") or "",
                "brand": meta.get("brand") or "",
                "owned_qty": owned,
                "hired_unit_days": hired_days,
                "capacity_unit_days": round(capacity, 2),
                "utilization_pct": util_pct,
                "hire_revenue": rev,
                "subhire_count": sh_cnt,
                "subhire_unit_days": sh_days,
                "subhire_cost": sh_cost,
                "replacement_cost_total": rep_total,
                "roi_pct": roi_pct,
                "payback_months": payback_months,
                "recommendation": rec,
            }
        )

    rows.sort(key=lambda r: (-r["utilization_pct"], -r["hire_revenue"], r["item_code"]))
    return rows
