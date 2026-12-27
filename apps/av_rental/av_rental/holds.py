"""Temporary rental holds (pencils) rules engine. Pure Python, zero Frappe imports.

Implements rental-house booking hold semantics:
- 1st Hold: blocks soft capacity while status is Active/Challenged and expires_at > as_of.
- 2nd Hold: queues behind a 1st Hold without double-counting the same fleet slot.
- Challenge: shortens an active 1st Hold's expiry window to `min(existing, now + challenge_hours)`.
- Auto-Expiry: identifies holds past `expires_at` still in Active/Challenged.
- Conflict Assessment: tells bookings whether to place a 1st Hold, 2nd Hold + Challenge,
  or escalate to Sub-Hire / Substitute due to a hard confirmed shortage.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Iterable, Mapping

from av_rental import domain

PRIORITY_FIRST = "1st Hold"
PRIORITY_SECOND = "2nd Hold"
PRIORITIES = (PRIORITY_FIRST, PRIORITY_SECOND)

STATUS_ACTIVE = "Active"
STATUS_CHALLENGED = "Challenged"
STATUS_CONVERTED = "Converted"
STATUS_RELEASED = "Released"
STATUS_EXPIRED = "Expired"
OPEN_STATUSES = (STATUS_ACTIVE, STATUS_CHALLENGED)

DEFAULT_HOLD_HOURS = 48.0
DEFAULT_CHALLENGE_HOURS = 24.0


def default_expiry(now, hours: float = DEFAULT_HOLD_HOURS) -> datetime:
    base = domain.parse_dt(now)
    if base is None:
        raise domain.DomainError("A valid timestamp is required to compute hold expiry")
    if float(hours or 0) <= 0:
        raise domain.DomainError("Hold duration hours must be positive")
    return base + timedelta(hours=float(hours))


def validate_hold_window(hold_start, hold_end, expires_at=None, now=None) -> tuple[datetime, datetime, datetime | None]:
    start = domain.parse_dt(hold_start)
    end = domain.parse_dt(hold_end)
    if start is None or end is None:
        raise domain.DomainError("Both hold_start and hold_end datetimes are required")
    if end <= start:
        raise domain.DomainError("hold_end must be after hold_start")

    exp = None
    if expires_at is not None and str(expires_at).strip() != "":
        exp = domain.parse_dt(expires_at)
        if exp is None:
            raise domain.DomainError("expires_at must be a valid datetime")
        if now is not None:
            ref = domain.parse_dt(now)
            if ref is not None and exp <= ref:
                raise domain.DomainError("Hold expiry must be in the future")
    return start, end, exp


def is_hold_expired(hold: Mapping, as_of) -> bool:
    """True when an open hold (Active/Challenged) has reached or passed expires_at."""
    if hold.get("status") not in OPEN_STATUSES:
        return False
    exp = domain.parse_dt(hold.get("expires_at"))
    ref = domain.parse_dt(as_of)
    if exp is None or ref is None:
        return False
    return exp <= ref


def is_hold_blocking(hold: Mapping, as_of) -> bool:
    """True only for non-expired 1st Holds in Active or Challenged status."""
    if hold.get("hold_priority") != PRIORITY_FIRST:
        return False
    if hold.get("status") not in OPEN_STATUSES:
        return False
    exp = domain.parse_dt(hold.get("expires_at"))
    ref = domain.parse_dt(as_of)
    if exp is None or ref is None:
        return False
    return exp > ref


def find_expired_holds(holds: Iterable[Mapping], as_of) -> list[dict]:
    """Return open holds whose expires_at <= as_of."""
    return [dict(h) for h in holds if is_hold_expired(h, as_of)]


def challenge_plan(
    hold: Mapping,
    challenger: str,
    now,
    challenge_hours: float = DEFAULT_CHALLENGE_HOURS,
) -> dict:
    """Validate and compute the tightened expiry when challenging a 1st Hold."""
    challenger_clean = (challenger or "").strip()
    if not challenger_clean:
        raise domain.DomainError("Challenger customer name is required")
    hours = float(challenge_hours or 0)
    if hours <= 0:
        raise domain.DomainError("Challenge window hours must be positive")
    if hold.get("hold_priority") != PRIORITY_FIRST:
        raise domain.DomainError("Only a 1st Hold can be challenged")
    if hold.get("status") not in OPEN_STATUSES:
        raise domain.DomainError(f"Cannot challenge a hold with status {hold.get('status')!r}")
    ref = domain.parse_dt(now)
    if ref is None:
        raise domain.DomainError("A valid current timestamp is required to challenge a hold")
    if is_hold_expired(hold, ref):
        raise domain.DomainError("Cannot challenge an already expired hold")

    existing_exp = domain.parse_dt(hold.get("expires_at"))
    candidate_exp = ref + timedelta(hours=hours)
    tightened = min(existing_exp, candidate_exp) if existing_exp is not None else candidate_exp
    return {
        "status": STATUS_CHALLENGED,
        "challenged_by": challenger_clean,
        "challenged_at": ref,
        "challenge_hours": hours,
        "expires_at": tightened,
    }


def hold_bookings(holds: Iterable[Mapping], as_of, ignore_hold_name: str | None = None) -> list[dict]:
    """Flatten blocking 1st Holds into sweep-line interval dicts.

    Accepts either:
    - Hold header dicts with nested `items` lists (`item_code`, `qty`), OR
    - Already-flattened item interval dicts carrying `item_code`, `qty`, `start`, `end`,
      `hold_priority`, `status`, `expires_at`.
    """
    intervals: list[dict] = []
    for hold in holds or ():
        name = hold.get("name") or hold.get("hold_name") or ""
        if ignore_hold_name and name == ignore_hold_name:
            continue
        if not is_hold_blocking(hold, as_of):
            continue
        start = domain.parse_dt(hold.get("hold_start") or hold.get("start"))
        end = domain.parse_dt(hold.get("hold_end") or hold.get("end"))
        if start is None or end is None or end <= start:
            continue
        status = hold.get("status") or STATUS_ACTIVE
        priority = hold.get("hold_priority") or PRIORITY_FIRST
        customer = hold.get("customer") or ""
        label_base = name or hold.get("hold_title") or customer or "Hold"
        label = hold.get("hold_label") or f"{label_base} ({priority}, {status})"
        exp = domain.parse_dt(hold.get("expires_at"))

        if "items" in hold and isinstance(hold["items"], (list, tuple)):
            for row in hold["items"]:
                item_code = row.get("item_code")
                amount = domain.qty(row.get("qty"))
                if not item_code or amount <= 0:
                    continue
                intervals.append(
                    {
                        "item_code": item_code,
                        "qty": amount,
                        "start": start,
                        "end": end,
                        "hold_name": name,
                        "customer": customer,
                        "hold_priority": priority,
                        "status": status,
                        "expires_at": exp,
                        "hold_label": label,
                    }
                )
        elif hold.get("item_code"):
            amount = domain.qty(hold.get("qty"))
            if amount <= 0:
                continue
            intervals.append(
                {
                    "item_code": hold["item_code"],
                    "qty": amount,
                    "start": start,
                    "end": end,
                    "hold_name": name,
                    "customer": customer,
                    "hold_priority": priority,
                    "status": status,
                    "expires_at": exp,
                    "hold_label": label,
                }
            )
    return intervals


def assess_hold_request(
    requested_items: Iterable[Mapping],
    owned_by_item: dict[str, float],
    confirmed_bookings: Iterable[Mapping],
    existing_holds: Iterable[Mapping],
    subhires: Iterable[Mapping],
    quarantined_by_item: dict[str, float],
    window_start,
    window_end,
    as_of,
    ignore_hold_name: str | None = None,
) -> dict:
    """Assess whether requested gear can receive a 1st Hold, 2nd Hold + Challenge, or has a hard shortage."""
    from av_rental import availability

    w_start, w_end, _ = validate_hold_window(window_start, window_end)
    ref = domain.parse_dt(as_of)
    if ref is None:
        raise domain.DomainError("A valid as_of datetime is required")

    # Aggregate duplicate requested lines by item_code.
    req_totals: dict[str, float] = defaultdict(float)
    for row in requested_items or ():
        code = row.get("item_code")
        amount = domain.qty(row.get("qty"))
        if not code:
            raise domain.DomainError("Each requested item requires item_code")
        if amount <= 0:
            raise domain.DomainError(f"Requested qty for {code} must be positive")
        req_totals[code] += amount

    if not req_totals:
        raise domain.DomainError("At least one requested item is required")

    filtered_holds = [
        h for h in (existing_holds or ())
        if not (ignore_hold_name and (h.get("name") or h.get("hold_name")) == ignore_hold_name)
    ]
    blocking = hold_bookings(filtered_holds, ref)
    item_list = [{"item_code": code, "item_name": code} for code in sorted(req_totals)]
    rows = availability.availability_rows(
        item_list,
        owned_by_item,
        list(confirmed_bookings or ()),
        list(subhires or ()),
        quarantined_by_item,
        w_start,
        w_end,
        shortages_only=False,
        holds=filtered_holds,
        as_of=ref,
    )
    by_code = {row["item_code"]: row for row in rows}

    # Index overlapping blocking holds per item for challenge recommendations.
    holds_by_item: dict[str, list[dict]] = defaultdict(list)
    for entry in blocking:
        if entry["start"] < w_end and w_start < entry["end"]:
            holds_by_item[entry["item_code"]].append(entry)

    verdicts = []
    has_challengeable = False
    has_shortage = False
    for code in sorted(req_totals):
        requested = domain.qty(req_totals[code])
        stats = by_code[code]
        hard_available = domain.qty(stats["available_qty"])
        held_qty = domain.qty(stats["held_qty"])
        avail_after_holds = domain.qty(stats["available_after_holds_qty"])
        overlapping = [
            {
                "hold_name": h["hold_name"],
                "customer": h["customer"],
                "qty": h["qty"],
                "status": h["status"],
                "expires_at": h["expires_at"],
                "start": h["start"],
                "end": h["end"],
            }
            for h in holds_by_item.get(code, [])
        ]

        if avail_after_holds >= requested:
            verdict = "available"
            recommended = PRIORITY_FIRST
        elif hard_available >= requested:
            verdict = "challengeable"
            recommended = PRIORITY_SECOND
            has_challengeable = True
        else:
            verdict = "shortage"
            recommended = "Shortage"
            has_shortage = True

        verdicts.append(
            {
                "item_code": code,
                "requested_qty": requested,
                "hard_available_qty": hard_available,
                "held_qty": held_qty,
                "available_after_holds_qty": avail_after_holds,
                "verdict": verdict,
                "recommended_priority": recommended,
                "challengeable_holds": overlapping,
            }
        )

    if has_shortage:
        overall = "Shortage"
    elif has_challengeable:
        overall = PRIORITY_SECOND
    else:
        overall = PRIORITY_FIRST

    return {
        "window_start": w_start,
        "window_end": w_end,
        "recommended_priority": overall,
        "items": verdicts,
    }
