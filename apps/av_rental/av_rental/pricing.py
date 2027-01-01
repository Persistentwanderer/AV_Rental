"""AV dry-hire pricing rules. Pure Python, zero Frappe imports.

Supports standard gear-house multi-day pricing profiles:
  - 3-Day Week: 1d=1.0, 2d=1.5, 3d=2.0, 4-7d=3.0, >7d = 3.0 + 0.5*(days-7)
  - Linear Daily: charge_days = days
  - Weekend Single: 1-3d=1.0, 4-7d=2.5, >7d = 2.5 + 0.5*(days-7)
"""

from __future__ import annotations

import math
from collections import defaultdict

from av_rental import domain, planning

PROFILE_3_DAY_WEEK = "3-Day Week"
PROFILE_LINEAR = "Linear Daily"
PROFILE_WEEKEND = "Weekend Single"
PROFILE_FILM_2_DAY = "2-Day Film Week"
PRICING_PROFILES = (PROFILE_3_DAY_WEEK, PROFILE_LINEAR, PROFILE_WEEKEND)

DEFAULT_FACTOR_CURVES: dict[str, dict] = {
    PROFILE_3_DAY_WEEK: {
        "extra_day_increment": 0.5,
        "curve": {1: 1.0, 2: 1.5, 3: 2.0, 4: 3.0, 5: 3.0, 6: 3.0, 7: 3.0, 8: 3.5, 9: 4.0, 10: 4.5, 11: 5.0, 12: 5.5, 13: 6.0, 14: 6.5},
    },
    PROFILE_LINEAR: {
        "extra_day_increment": 1.0,
        "curve": {d: float(d) for d in range(1, 15)},
    },
    PROFILE_WEEKEND: {
        "extra_day_increment": 0.5,
        "curve": {1: 1.0, 2: 1.0, 3: 1.0, 4: 2.5, 5: 2.5, 6: 2.5, 7: 2.5, 8: 3.0, 9: 3.5, 10: 4.0, 11: 4.5, 12: 5.0, 13: 5.5, 14: 6.0},
    },
    PROFILE_FILM_2_DAY: {
        "extra_day_increment": 0.4,
        "curve": {1: 1.0, 2: 1.4, 3: 1.8, 4: 2.0, 5: 2.0, 6: 2.0, 7: 2.0, 8: 2.4, 9: 2.8, 10: 3.2, 11: 3.6, 12: 4.0, 13: 4.4, 14: 4.8},
    },
}


def charge_factor_from_curve(
    days: int,
    day_curve: dict[int, float] | list[dict],
    extra_day_increment: float = 0.5,
) -> float:
    """Resolve multiplier from an editable day-by-day curve (1..N) with linear extrapolation."""
    d = max(1, int(days))
    inc = float(extra_day_increment if extra_day_increment is not None else 0.5)
    if inc < 0:
        raise domain.DomainError("extra_day_increment cannot be negative")
    curve: dict[int, float] = {}
    if isinstance(day_curve, dict):
        for k, v in day_curve.items():
            dn = int(k)
            mult = float(v)
            if dn <= 0 or mult < 0:
                raise domain.DomainError(f"Invalid factor curve entry: day={dn}, multiplier={mult}")
            curve[dn] = mult
    else:
        for row in day_curve or []:
            dn = int(row.get("day_number") or 0)
            mult = float(row.get("multiplier") if row.get("multiplier") is not None else -1)
            if dn <= 0 or mult < 0:
                raise domain.DomainError(f"Invalid factor curve entry: day={dn}, multiplier={mult}")
            if dn in curve:
                raise domain.DomainError(f"Duplicate day_number {dn} in factor curve")
            curve[dn] = mult
    if not curve:
        return float(d)
    if d in curve:
        return round(curve[d], 4)
    keys = sorted(curve.keys())
    if d < keys[0]:
        return round(curve[keys[0]], 4)
    max_day = keys[-1]
    if d > max_day:
        return round(curve[max_day] + inc * (d - max_day), 4)
    # Use the highest defined day <= d (step curve).
    floor_day = max(k for k in keys if k <= d)
    return round(curve[floor_day], 4)


def resolve_discount_pct(
    discount_group: dict | None,
    item_code: str = "",
    gear_item_type: str = "",
    category: str = "",
    explicit_discount_pct: float | None = None,
) -> float:
    """Resolve effective discount %: explicit > Item > Item Type > Category > Group Default."""
    if explicit_discount_pct is not None and float(explicit_discount_pct or 0) > 0:
        return round(max(0.0, min(100.0, float(explicit_discount_pct))), 4)
    if not discount_group:
        return 0.0
    rules = discount_group.get("rules") or []
    ic = (item_code or "").strip()
    gt = (gear_item_type or "").strip()
    cat = (category or "").strip()

    if ic:
        for r in rules:
            if r.get("scope_type") == "Item" and (r.get("item_code") or "").strip() == ic:
                return round(max(0.0, min(100.0, float(r.get("discount_pct") or 0))), 4)
    if gt:
        for r in rules:
            if r.get("scope_type") == "Item Type" and (r.get("gear_item_type") or "").strip() == gt:
                return round(max(0.0, min(100.0, float(r.get("discount_pct") or 0))), 4)
    if cat:
        for r in rules:
            if r.get("scope_type") == "Category" and (r.get("gear_category") or "").strip() == cat:
                return round(max(0.0, min(100.0, float(r.get("discount_pct") or 0))), 4)
    return round(max(0.0, min(100.0, float(discount_group.get("default_discount_pct") or 0))), 4)


def hire_days(start_dt, end_dt, holidays=()) -> int:
    """Round billable time up to 24h days. A wholly closed period is free."""
    start = domain.parse_dt(start_dt)
    end = domain.parse_dt(end_dt)
    if start is None or end is None:
        return 1
    seconds = planning.working_seconds(start, end, holidays)
    if seconds <= 0:
        return 0 if holidays and end > start else 1
    return max(1, int(math.ceil(seconds / 86400.0)))


def charge_factor(
    days: int,
    profile: str = PROFILE_3_DAY_WEEK,
    day_curve: dict[int, float] | list[dict] | None = None,
    extra_day_increment: float = 0.5,
) -> float:
    """Convert raw rental days into billable day multiplier."""
    if days == 0:
        return 0.0
    d = max(1, int(days))
    if day_curve:
        return charge_factor_from_curve(d, day_curve, extra_day_increment=extra_day_increment)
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
    day_curve: dict[int, float] | list[dict] | None = None,
    extra_day_increment: float = 0.5,
    holidays=(),
) -> dict:
    """Compute baseline charge breakdown for a single rental line."""
    amount = domain.qty(qty)
    rate = float(daily_rate or 0)
    discount = max(0.0, min(100.0, float(discount_pct or 0)))
    days = hire_days(start_dt, end_dt, holidays)
    if is_consumable:
        billable_days = 1.0
    elif days == 0:
        billable_days = 0.0
    elif (charge_days_override is not None and float(charge_days_override) > 0
          and (not holidays or not start_dt or not end_dt or not planning.intersects_closure(
              domain.parse_dt(start_dt), domain.parse_dt(end_dt), holidays))):
        billable_days = float(charge_days_override)
    else:
        billable_days = charge_factor(
            days,
            profile,
            day_curve=day_curve,
            extra_day_increment=extra_day_increment,
        )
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


def extension_charge(
    line,
    events,
    profile: str = PROFILE_3_DAY_WEEK,
    day_curve: dict[int, float] | list[dict] | None = None,
    extra_day_increment: float = 0.5,
    holidays=(),
) -> dict:
    """Compute incremental charge for extensions past planned_in."""
    if line.get("is_consumable") or domain.is_comment_line(line):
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
    base_days = hire_days(planned_out, planned_in, holidays)
    ext_days = hire_days(planned_out, effective_in, holidays)
    extra_factor = max(
        0.0,
        round(
            charge_factor(ext_days, profile, day_curve=day_curve, extra_day_increment=extra_day_increment)
            - charge_factor(base_days, profile, day_curve=day_curve, extra_day_increment=extra_day_increment),
            4,
        ),
    )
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
    day_curve: dict[int, float] | list[dict] | None = None,
    extra_day_increment: float = 0.5,
    holidays=(),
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
        if domain.is_comment_line(line):
            continue
        line_events = events_by_line.get(line["name"], [])
        u_start, u_end = domain.usage_window(line)
        charge = line_charge(
            line.get("qty"),
            line.get("daily_rate"),
            u_start or line.get("planned_out"),
            u_end or line.get("planned_in"),
            discount_pct=line.get("discount_pct") or 0.0,
            profile=profile,
            is_consumable=bool(line.get("is_consumable")),
            charge_days_override=line.get("charge_days") or None,
            day_curve=day_curve,
            extra_day_increment=extra_day_increment,
            holidays=holidays,
        )
        baseline_rows.append(
            {
                "rental_line": line["name"],
                "gear_list": line.get("gear_list"),
                "line_type": line.get("line_type") or domain.LINE_TYPE_CATALOG,
                "item_code": line.get("item_code"),
                "item_name": line.get("item_name"),
                "qty": domain.qty(line.get("qty")),
                "daily_rate": float(line.get("daily_rate") or 0),
                "charge_days": charge["charge_days"],
                "discount_pct": float(line.get("discount_pct") or 0),
                "amount": charge["net_total"],
            }
        )
        ext = extension_charge(
            line,
            line_events,
            profile=profile,
            day_curve=day_curve,
            extra_day_increment=extra_day_increment,
            holidays=holidays,
        )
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
                    "loss_event": next((e.get("name") for e in reversed(line_events)
                                        if e.get("event_type") in (domain.EVENT_MISSING, domain.EVENT_FOUND)), None),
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


def compute_invoice_moments(
    grand_total: float,
    moments: list[dict],
    subproject_totals: dict[str, float] | None = None,
) -> list[dict]:
    """Validate and compute amounts for milestone invoice moments (project or subprojects)."""
    total_base = max(0.0, float(grand_total or 0))
    sub_totals = subproject_totals or {}
    pct_by_scope: dict[str, float] = defaultdict(float)
    computed = []

    for row in moments or []:
        pct = float(row.get("percentage") or 0)
        if pct <= 0 or pct > 100:
            raise domain.DomainError(f"Invoice moment percentage must be in (0, 100], got {pct}")
        sub = (row.get("subproject") or "").strip()
        scope_key = sub or "__PROJECT__"
        pct_by_scope[scope_key] += pct
        if pct_by_scope[scope_key] > 100.01:
            label = sub or "project"
            raise domain.DomainError(f"Invoice moment percentages for {label} exceed 100% ({pct_by_scope[scope_key]:.2f}%)")
        base = float(sub_totals.get(sub, total_base)) if sub else total_base
        amount = round(base * (pct / 100.0), 2)
        computed.append(
            {
                **row,
                "percentage": round(pct, 4),
                "base_total": round(base, 2),
                "amount": amount,
                "status": row.get("status") or "Pending",
            }
        )
    return computed


def build_partial_invoice_plan(
    grand_total: float,
    previous_invoiced_total: float,
    percentage: float | None = None,
    amount: float | None = None,
    deduct_previous: bool = False,
    is_final: bool = False,
    label: str = "",
) -> dict:
    """Plan a partial, milestone, or final invoice with optional prior-invoice deduction."""
    total = round(float(grand_total or 0), 2)
    prior = round(max(0.0, float(previous_invoiced_total or 0)), 2)
    if total <= 0:
        raise domain.DomainError("Project grand total must be positive to invoice")

    deduction_amount = 0.0
    if is_final or (deduct_previous and percentage is None and amount is None):
        gross_billable = total
        deduction_amount = prior
        net_billable = round(total - prior, 2)
        plan_mode = "Final (Deduct Previous)" if prior > 0 else "Final"
    elif amount is not None:
        raw_amt = round(float(amount), 2)
        if raw_amt <= 0:
            raise domain.DomainError("Partial invoice amount must be positive")
        gross_billable = raw_amt
        if deduct_previous and gross_billable + prior > total:
            deduction_amount = round((gross_billable + prior) - total, 2)
        net_billable = round(gross_billable - deduction_amount, 2)
        plan_mode = "Fixed Amount"
    elif percentage is not None:
        pct = float(percentage)
        if pct <= 0 or pct > 100:
            raise domain.DomainError("Partial invoice percentage must be in (0, 100]")
        gross_billable = round(total * (pct / 100.0), 2)
        if deduct_previous and gross_billable + prior > total:
            deduction_amount = round((gross_billable + prior) - total, 2)
        net_billable = round(gross_billable - deduction_amount, 2)
        plan_mode = f"Milestone ({pct:g}%)"
    else:
        raise domain.DomainError("Provide percentage, amount, or mark is_final=True")

    if not 0 < net_billable <= round(total - prior, 2):
        if net_billable > 0:
            raise domain.DomainError("Invoice amount exceeds the remaining project balance")
        raise domain.DomainError(
            f"Nothing left to invoice (total={total:.2f}, previously invoiced={prior:.2f})"
        )
    remaining_after = round(max(0.0, total - (prior + net_billable)), 2)
    return {
        "mode": plan_mode,
        "label": label or plan_mode,
        "grand_total": total,
        "previous_invoiced_total": prior,
        "gross_billable": gross_billable,
        "deduction_amount": deduction_amount,
        "net_billable": net_billable,
        "remaining_after": remaining_after,
    }


def pending_invoice_rows(
    projects: list[dict],
    invoiced_by_project: dict[str, float],
    moments_by_project: dict[str, list[dict]] | None = None,
    as_of=None,
) -> list[dict]:
    """Return billable projects with uninvoiced balances or pending invoice moments."""
    del as_of  # Reserved for future overdue-moment filtering
    moments_map = moments_by_project or {}
    billable_statuses = {"Confirmed", "In Progress", "Closed"}
    rows = []
    for proj in projects:
        status = (proj.get("project_status") or "").strip()
        if status not in billable_statuses:
            continue
        name = proj["name"]
        est_total = round(float(proj.get("estimated_hire_total") or 0), 2)
        inv_total = round(max(0.0, float(invoiced_by_project.get(name, 0.0))), 2)
        balance = round(max(0.0, est_total - inv_total), 2)
        proj_moments = [
            m for m in (moments_map.get(name) or []) if (m.get("status") or "Pending") == "Pending"
        ]
        if balance <= 0 and not proj_moments:
            continue
        next_m = proj_moments[0] if proj_moments else None
        rows.append(
            {
                "rental_project": name,
                "project_title": proj.get("project_title") or name,
                "customer": proj.get("customer") or "",
                "project_status": status,
                "planned_end": proj.get("planned_end"),
                "estimated_total": est_total,
                "invoiced_total": inv_total,
                "uninvoiced_balance": balance,
                "pending_moments": len(proj_moments),
                "next_moment_label": (next_m or {}).get("milestone_label") or "",
                "next_moment_amount": round(float((next_m or {}).get("amount") or 0), 2),
                "account_manager": proj.get("account_manager") or "",
                "client_po_number": proj.get("client_po_number") or "",
            }
        )
    rows.sort(key=lambda r: (-r["uninvoiced_balance"], str(r.get("planned_end") or ""), r["rental_project"]))
    return rows

def with_waiver(summary, percent):
    pct = float(percent or 0)
    if not 0 <= pct <= 100:
        raise domain.DomainError("Waiver percentage must be between zero and 100")
    fee = round(summary["baseline_total"] * pct / 100, 2)
    return {**summary, "waiver_total": fee, "grand_total": round(summary["grand_total"] + fee, 2)}


def projected_profit(summary, orders, repairs, shifts):
    """Estimate costs in project currency. Each shift starts its own 24-hour day."""
    subhire = sum(domain.qty(row["qty"]) * float(row.get("supplier_rate") or 0)
                  * charge_factor(hire_days(row["needed_from"], row["needed_until"]), PROFILE_3_DAY_WEEK)
                  for row in orders if row.get("status") != "Cancelled")
    crew = sum(float(row.get("day_rate") or 0) * hire_days(row["start_at"], row["end_at"])
               for row in shifts if row.get("status") in ("Penciled", "Confirmed"))
    costs = dict(subhire_cost=round(subhire, 2), crew_cost=round(crew, 2),
                 repair_cost=round(sum(float(row.get("repair_cost") or 0) for row in repairs), 2),
                 project_cost=summary["project_cost"])
    total = round(sum(costs.values()), 2)
    revenue = summary["grand_total"]
    return dict(**costs, total_cost=total, expected_revenue=revenue, projected_margin=round(revenue-total, 2))
