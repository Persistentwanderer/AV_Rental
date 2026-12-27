"""AV dry-hire pricing rules. Pure Python, zero Frappe imports.

Supports standard gear-house multi-day pricing profiles:
  - 3-Day Week: 1d=1.0, 2d=1.5, 3d=2.0, 4-7d=3.0, >7d = 3.0 + 0.5*(days-7)
  - Linear Daily: charge_days = days
  - Weekend Single: 1-3d=1.0, 4-7d=2.5, >7d = 2.5 + 0.5*(days-7)
"""

from __future__ import annotations

import math
from collections import defaultdict

from av_rental import domain

PROFILE_3_DAY_WEEK = "3-Day Week"
PROFILE_LINEAR = "Linear Daily"
PROFILE_WEEKEND = "Weekend Single"
PRICING_PROFILES = (PROFILE_3_DAY_WEEK, PROFILE_LINEAR, PROFILE_WEEKEND)


def hire_days(start_dt, end_dt) -> int:
    """Whole calendar/24h rental days rounded up, minimum 1."""
    start = domain.parse_dt(start_dt)
    end = domain.parse_dt(end_dt)
    if start is None or end is None:
        return 1
    seconds = (end - start).total_seconds()
    if seconds <= 0:
        return 1
    return max(1, int(math.ceil(seconds / 86400.0)))


def charge_factor(days: int, profile: str = PROFILE_3_DAY_WEEK) -> float:
    """Convert raw rental days into billable day multiplier."""
    d = max(1, int(days))
    if profile == PROFILE_LINEAR:
        return float(d)
    if profile == PROFILE_WEEKEND:
        if d <= 3:
            return 1.0
        if d <= 7:
            return 2.5
        return round(2.5 + 0.5 * (d - 7), 4)
    # Default: industry-standard 3-Day Week
    if d == 1:
        return 1.0
    if d == 2:
        return 1.5
    if d == 3:
        return 2.0
    if d <= 7:
        return 3.0
    return round(3.0 + 0.5 * (d - 7), 4)


def line_charge(
    qty,
    daily_rate,
    start_dt,
    end_dt,
    discount_pct: float = 0.0,
    profile: str = PROFILE_3_DAY_WEEK,
    is_consumable: bool = False,
    charge_days_override: float | None = None,
) -> dict:
    """Compute baseline charge breakdown for a single rental line."""
    amount = domain.qty(qty)
    rate = float(daily_rate or 0)
    discount = max(0.0, min(100.0, float(discount_pct or 0)))
    days = hire_days(start_dt, end_dt)
    if is_consumable:
        billable_days = 1.0
    elif charge_days_override is not None and float(charge_days_override) > 0:
        billable_days = float(charge_days_override)
    else:
        billable_days = charge_factor(days, profile)
    gross = round(amount * rate * billable_days, 2)
    discount_amount = round(gross * (discount / 100.0), 2)
    net_total = round(gross - discount_amount, 2)
    return {
        "days": days,
        "charge_days": round(billable_days, 4),
        "gross": gross,
        "discount_amount": discount_amount,
        "net_total": net_total,
    }


def extension_charge(line, events, profile: str = PROFILE_3_DAY_WEEK) -> dict:
    """Compute incremental charge for extensions past planned_in."""
    if line.get("is_consumable"):
        return {
            "rental_line": line["name"],
            "item_code": line.get("item_code"),
            "extra_charge_days": 0.0,
            "extended_qty": 0.0,
            "amount": 0.0,
        }
    line_events = domain.events_for_line(events, line["name"])
    ext_events = [e for e in line_events if e.get("event_type") == domain.EVENT_EXTEND]
    if not ext_events:
        return {
            "rental_line": line["name"],
            "item_code": line.get("item_code"),
            "extra_charge_days": 0.0,
            "extended_qty": 0.0,
            "amount": 0.0,
        }
    planned_out = domain.parse_dt(line.get("planned_out"))
    planned_in = domain.parse_dt(line.get("planned_in"))
    effective_in = domain.effective_expected_in(line, line_events)
    if planned_out is None or planned_in is None or effective_in is None or effective_in <= planned_in:
        return {
            "rental_line": line["name"],
            "item_code": line.get("item_code"),
            "extra_charge_days": 0.0,
            "extended_qty": 0.0,
            "amount": 0.0,
        }
    base_days = hire_days(planned_out, planned_in)
    ext_days = hire_days(planned_out, effective_in)
    extra_factor = max(0.0, round(charge_factor(ext_days, profile) - charge_factor(base_days, profile), 4))
    # Use the qty specified on the latest extension event (capped at planned qty).
    latest_event = max(
        ext_events,
        key=lambda e: domain.parse_dt(e.get("extended_until")) or planned_in,
    )
    ext_qty = domain.qty(latest_event.get("qty"))
    rate = float(line.get("daily_rate") or 0)
    discount = max(0.0, min(100.0, float(line.get("discount_pct") or 0)))
    gross = extra_factor * ext_qty * rate
    net = round(gross * (1.0 - discount / 100.0), 2)
    return {
        "rental_line": line["name"],
        "item_code": line.get("item_code"),
        "base_days": base_days,
        "extended_days": ext_days,
        "extra_charge_days": extra_factor,
        "extended_qty": ext_qty,
        "daily_rate": rate,
        "amount": net,
    }


def project_financials(
    lines,
    events,
    maintenance_tickets=None,
    profile: str = PROFILE_3_DAY_WEEK,
) -> dict:
    """Summarize baseline hire, extension surcharges, billable repairs, and missing items."""
    events_by_line: dict[str, list] = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            events_by_line[event["rental_line"]].append(event)

    baseline_rows = []
    extension_rows = []
    missing_rows = []
    damage_rows = []

    for line in lines:
        line_events = events_by_line.get(line["name"], [])
        charge = line_charge(
            line.get("qty"),
            line.get("daily_rate"),
            line.get("planned_out"),
            line.get("planned_in"),
            discount_pct=line.get("discount_pct") or 0.0,
            profile=profile,
            is_consumable=bool(line.get("is_consumable")),
            charge_days_override=line.get("charge_days") or None,
        )
        baseline_rows.append(
            {
                "rental_line": line["name"],
                "gear_list": line.get("gear_list"),
                "item_code": line.get("item_code"),
                "item_name": line.get("item_name"),
                "qty": domain.qty(line.get("qty")),
                "daily_rate": float(line.get("daily_rate") or 0),
                "charge_days": charge["charge_days"],
                "discount_pct": float(line.get("discount_pct") or 0),
                "amount": charge["net_total"],
            }
        )
        ext = extension_charge(line, line_events, profile=profile)
        if ext["amount"] > 0:
            extension_rows.append(ext)

        unresolved = domain.unresolved_missing_qty(line_events)
        replacement = float(line.get("replacement_value") or 0)
        if unresolved > 0 and replacement > 0:
            missing_rows.append(
                {
                    "rental_line": line["name"],
                    "item_code": line.get("item_code"),
                    "qty": unresolved,
                    "unit_replacement_value": replacement,
                    "amount": round(unresolved * replacement, 2),
                }
            )

    for ticket in maintenance_tickets or []:
        if not ticket.get("billable_to_customer"):
            continue
        cost = round(float(ticket.get("repair_cost") or 0), 2)
        if cost <= 0:
            continue
        damage_rows.append(
            {
                "ticket": ticket.get("name"),
                "item_code": ticket.get("item_code"),
                "qty": domain.qty(ticket.get("qty") or 1),
                "description": ticket.get("issue_description") or "",
                "amount": cost,
            }
        )

    baseline_total = round(sum(row["amount"] for row in baseline_rows), 2)
    extension_total = round(sum(row["amount"] for row in extension_rows), 2)
    damage_total = round(sum(row["amount"] for row in damage_rows), 2)
    missing_total = round(sum(row["amount"] for row in missing_rows), 2)
    return {
        "pricing_profile": profile,
        "baseline_total": baseline_total,
        "extension_total": extension_total,
        "damage_total": damage_total,
        "missing_total": missing_total,
        "grand_total": round(baseline_total + extension_total + damage_total + missing_total, 2),
        "baseline_rows": baseline_rows,
        "extension_rows": extension_rows,
        "damage_rows": damage_rows,
        "missing_rows": missing_rows,
    }
