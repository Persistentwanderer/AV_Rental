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

    Consumables, comment/section rows, and temporary uncatalogued equipment do
    not draw from reusable owned catalog fleet availability.
    """
    if line.get("is_consumable") or domain.is_comment_line(line) or domain.is_temporary_line(line):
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


def turnaround_hours_for(settings: dict | None, item_code: str, category: str = "") -> int:
    """Return effective return-to-shelf turnaround hours (SKU > Category > Default)."""
    if not settings:
        return 0
    sku_map = settings.get("sku_turnaround_hours") or {}
    if item_code in sku_map and sku_map[item_code] is not None:
        return max(0, int(sku_map[item_code]))
    cat_map = settings.get("category_turnaround_hours") or {}
    if category and category in cat_map and cat_map[category] is not None:
        return max(0, int(cat_map[category]))
    return max(0, int(settings.get("default_turnaround_hours") or 0))


def redact_availability_rows(rows: list[dict], can_view_project_names: bool = False) -> list[dict]:
    """Replace booking/hold titles with plain 'Unavailable' for redacted viewer accounts."""
    if can_view_project_names:
        return rows
    out = []
    for row in rows:
        cp = dict(row)
        cp["conflicting_projects"] = "Unavailable" if float(cp.get("committed_qty") or 0) > 0 else ""
        cp["active_holds"] = "Unavailable" if float(cp.get("held_qty") or 0) > 0 else ""
        out.append(cp)
    return out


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
        if subhire.get("logistics_blocked"):
            continue
        s_start = domain.parse_dt(subhire.get("effective_available_from") or subhire.get("needed_from"))
        s_end = domain.parse_dt(subhire.get("effective_available_until") or subhire.get("needed_until"))
        if s_start and s_end and s_end > s_start and _overlaps(s_start, s_end, w_start, w_end):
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


def six_hour_availability_timeline(
    items,
    owned_by_item: dict[str, float],
    bookings,
    subhires,
    quarantined_by_item: dict[str, float],
    window_start,
    window_end,
    holds=None,
    as_of=None,
    max_slots: int = 240,
) -> dict:
    """Build a 6-hour granularity availability strip across [window_start, window_end)."""
    raw_start = domain.parse_dt(window_start)
    w_end = domain.parse_dt(window_end)
    if raw_start is None or w_end is None or w_end <= raw_start:
        raise domain.DomainError("Availability window end must be after start")

    # Align start down to nearest 6-hour boundary (00:00, 06:00, 12:00, 18:00).
    aligned_hour = (raw_start.hour // 6) * 6
    cursor = raw_start.replace(hour=aligned_hour, minute=0, second=0, microsecond=0)
    slots = []
    while cursor < w_end and len(slots) < max_slots:
        slot_end = cursor + timedelta(hours=6)
        slots.append(
            {
                "index": len(slots),
                "start": cursor,
                "end": slot_end,
                "label": cursor.strftime("%Y-%m-%d %H:%M"),
                "hour": cursor.hour,
            }
        )
        cursor = slot_end

    bookings_by_item: dict[str, list] = defaultdict(list)
    for booking in bookings:
        code = booking.get("item_code")
        if code:
            bookings_by_item[code].append(booking)

    holds_by_item: dict[str, list] = defaultdict(list)
    if holds is not None:
        from av_rental import holds as holds_mod

        ref_dt = domain.parse_dt(as_of) if as_of is not None else raw_start
        for h_entry in holds_mod.hold_bookings(holds, ref_dt):
            holds_by_item[h_entry["item_code"]].append(h_entry)

    subhires_by_item: dict[str, list] = defaultdict(list)
    for subhire in subhires:
        code = subhire.get("item_code")
        if not code or subhire.get("status") not in ("Confirmed", "Received") or subhire.get("logistics_blocked"):
            continue
        subhires_by_item[code].append(subhire)

    rows = []
    for item in items:
        code = item["item_code"]
        owned = domain.qty(owned_by_item.get(code, 0))
        quarantined = domain.qty(quarantined_by_item.get(code, 0))
        net_fleet = max(0.0, domain.qty(owned - quarantined))
        item_bookings = bookings_by_item.get(code, [])
        item_holds = holds_by_item.get(code, [])
        item_subs = subhires_by_item.get(code, [])
        cells = []
        for slot in slots:
            s_start, s_end = slot["start"], slot["end"]
            sub_qty = 0.0
            for sh in item_subs:
                sh_start = domain.parse_dt(sh.get("effective_available_from") or sh.get("needed_from"))
                sh_end = domain.parse_dt(sh.get("effective_available_until") or sh.get("needed_until"))
                if sh_start and sh_end and sh_end > sh_start and _overlaps(sh_start, sh_end, s_start, s_end):
                    sub_qty += domain.qty(sh.get("qty"))
            supply = domain.qty(net_fleet + sub_qty)
            committed = peak_demand_in_window(item_bookings, s_start, s_end)["peak_qty"]
            held = peak_demand_in_window(item_holds, s_start, s_end)["peak_qty"] if item_holds else 0.0
            available = domain.qty(supply - committed)
            shortage = max(0.0, domain.qty(committed - supply))
            if shortage > 0:
                status = "shortage"
            elif supply > 0 and committed + held > supply:
                status = "held"
            elif supply > 0 and available <= max(1.0, supply * 0.2) and committed > 0:
                status = "tight"
            else:
                status = "ok"
            cells.append(
                {
                    "slot_index": slot["index"],
                    "start": slot["label"],
                    "committed_qty": committed,
                    "held_qty": held,
                    "available_qty": available,
                    "shortage_qty": shortage,
                    "status": status,
                }
            )
        rows.append(
            {
                "item_code": code,
                "item_name": item.get("item_name") or code,
                "net_fleet_qty": net_fleet,
                "cells": cells,
            }
        )
    rows.sort(key=lambda r: r["item_code"])
    return {
        "slots": [{"index": s["index"], "label": s["label"], "hour": s["hour"]} for s in slots],
        "rows": rows,
    }
