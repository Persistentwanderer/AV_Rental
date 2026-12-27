"""Time-window fleet availability & shortage engine. Pure Python, zero Frappe imports.

Uses a sweep-line over overlapping hire intervals to compute peak concurrent
demand, accounting for prep/turnaround buffers, active Extend events,
quarantined maintenance tickets, and confirmed sub-hire supply.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import timedelta

from av_rental import domain


def effective_booking_window(line, events, prep_hours: float = 0.0, turnaround_hours: float = 0.0):
    """Return (start_with_prep, effective_end_with_turnaround) or None if invalid."""
    start = domain.parse_dt(line.get("planned_out"))
    end = domain.effective_expected_in(line, events)
    if start is None or end is None or end <= start:
        return None
    prep = max(0.0, float(prep_hours or 0))
    turn = max(0.0, float(turnaround_hours or 0))
    return (start - timedelta(hours=prep), end + timedelta(hours=turn))


def booking_qty(line, events) -> float:
    """Fleet units reserved by a rental line.

    Consumables do not draw from reusable rental fleet availability.
    Reusable lines reserve planned qty until issued, then remaining on-hire qty
    (dropping to 0 once fully returned).
    """
    if line.get("is_consumable"):
        return 0.0
    planned = domain.qty(line.get("qty"))
    issued = domain.issued_qty(events)
    if issued <= 0:
        return planned
    on_hire = domain.on_hire_qty(events)
    return max(0.0, on_hire)


def _overlaps(start_a, end_a, start_b, end_b) -> bool:
    return start_a < end_b and start_b < end_a


def peak_demand_in_window(bookings, window_start, window_end) -> dict:
    """Compute peak concurrent demand overlapping [window_start, window_end)."""
    w_start = domain.parse_dt(window_start)
    w_end = domain.parse_dt(window_end)
    if w_start is None or w_end is None or w_end <= w_start:
        raise domain.DomainError("Availability window end must be after start")

    deltas = []
    projects = set()
    for booking in bookings:
        amount = domain.qty(booking.get("qty"))
        if amount <= 0:
            continue
        b_start = domain.parse_dt(booking.get("start"))
        b_end = domain.parse_dt(booking.get("end"))
        if b_start is None or b_end is None or b_end <= b_start:
            continue
        if not _overlaps(b_start, b_end, w_start, w_end):
            continue
        clipped_start = max(b_start, w_start)
        clipped_end = min(b_end, w_end)
        # End events sort before start events at identical timestamps so back-to-back
        # hires do not double-count the same fixture.
        deltas.append((clipped_start, 1, amount))
        deltas.append((clipped_end, 0, -amount))
        if booking.get("project"):
            projects.add(booking["project"])

    deltas.sort(key=lambda entry: (entry[0], entry[1]))
    running = 0.0
    peak = 0.0
    peak_at = None
    for ts, _kind, delta in deltas:
        running = domain.qty(running + delta)
        if running > peak:
            peak = running
            peak_at = ts

    return {
        "peak_qty": peak,
        "peak_at": peak_at,
        "conflicting_projects": sorted(projects),
    }


def availability_rows(
    items,
    owned_by_item: dict[str, float],
    bookings,
    subhires,
    quarantined_by_item: dict[str, float],
    window_start,
    window_end,
    shortages_only: bool = False,
    holds=None,
    as_of=None,
) -> list[dict]:
    """Build per-item availability & shortage rows for [window_start, window_end).

    When `holds` is provided (iterable of Rental Hold headers or flattened hold
    intervals), blocking 1st Holds are swept alongside confirmed bookings so
    non-overlapping bookings and holds are never double-counted.
    """
    w_start = domain.parse_dt(window_start)
    w_end = domain.parse_dt(window_end)
    if w_start is None or w_end is None or w_end <= w_start:
        raise domain.DomainError("Availability window end must be after start")

    bookings_by_item: dict[str, list] = defaultdict(list)
    for booking in bookings:
        item_code = booking.get("item_code")
        if item_code:
            bookings_by_item[item_code].append(booking)

    holds_by_item: dict[str, list] = defaultdict(list)
    if holds is not None:
        from av_rental import holds as holds_mod

        ref_dt = domain.parse_dt(as_of) if as_of is not None else w_start
        for h_entry in holds_mod.hold_bookings(holds, ref_dt):
            holds_by_item[h_entry["item_code"]].append(h_entry)

    subhire_by_item: dict[str, float] = defaultdict(float)
    for subhire in subhires:
        item_code = subhire.get("item_code")
        if not item_code:
            continue
        if subhire.get("status") not in ("Confirmed", "Received"):
            continue
        s_start = domain.parse_dt(subhire.get("needed_from"))
        s_end = domain.parse_dt(subhire.get("needed_until"))
        if s_start and s_end and _overlaps(s_start, s_end, w_start, w_end):
            subhire_by_item[item_code] += domain.qty(subhire.get("qty"))

    rows = []
    for item in items:
        code = item["item_code"]
        owned = domain.qty(owned_by_item.get(code, 0))
        quarantined = domain.qty(quarantined_by_item.get(code, 0))
        net_fleet = max(0.0, domain.qty(owned - quarantined))
        subhire_qty = domain.qty(subhire_by_item.get(code, 0))
        item_bookings = bookings_by_item.get(code, [])
        item_holds = holds_by_item.get(code, [])
        demand = peak_demand_in_window(item_bookings, w_start, w_end)
        committed = demand["peak_qty"]
        total_supply = domain.qty(net_fleet + subhire_qty)
        available = domain.qty(total_supply - committed)
        shortage = max(0.0, domain.qty(committed - total_supply))

        hold_demand = peak_demand_in_window(item_holds, w_start, w_end) if item_holds else {"peak_qty": 0.0}
        held_qty = hold_demand["peak_qty"]
        if item_holds:
            combined_demand = peak_demand_in_window(item_bookings + item_holds, w_start, w_end)
            peak_combined = combined_demand["peak_qty"]
            active_hold_labels = sorted(
                {
                    h["hold_label"]
                    for h in item_holds
                    if h.get("hold_label") and _overlaps(h["start"], h["end"], w_start, w_end)
                }
            )
        else:
            peak_combined = committed
            active_hold_labels = []
        available_after_holds = domain.qty(total_supply - peak_combined)
        shortage_incl_holds = max(0.0, domain.qty(peak_combined - total_supply))

        if shortages_only and shortage <= 0:
            continue
        rows.append(
            {
                "item_code": code,
                "item_name": item.get("item_name") or code,
                "owned_qty": owned,
                "quarantined_qty": quarantined,
                "net_fleet_qty": net_fleet,
                "subhire_qty": subhire_qty,
                "committed_qty": committed,
                "available_qty": available,
                "shortage_qty": shortage,
                "held_qty": held_qty,
                "available_after_holds_qty": available_after_holds,
                "shortage_incl_holds_qty": shortage_incl_holds,
                "active_holds": ", ".join(active_hold_labels),
                "peak_at": demand["peak_at"],
                "conflicting_projects": ", ".join(demand["conflicting_projects"]),
            }
        )
    rows.sort(key=lambda row: (-row["shortage_qty"], -row["shortage_incl_holds_qty"], row["item_code"]))
    return rows
