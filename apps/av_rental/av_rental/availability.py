"""Time-window fleet availability & shortage engine. Pure Python, zero Frappe imports.

Uses a sweep-line over overlapping hire intervals to compute peak concurrent
demand, accounting for prep/turnaround buffers, active Extend events,
quarantined maintenance tickets, and confirmed sub-hire supply.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta

from av_rental import custody, domain, planning


def effective_booking_window(line, events, prep_hours: float = 0.0, turnaround_hours: float = 0.0, holidays=()):
    """Return (start_with_prep, effective_end_with_turnaround) or None if invalid."""
    start = domain.parse_dt(line.get("planned_out"))
    end = domain.effective_expected_in(line, events)
    if start is None or end is None or end <= start:
        return None
    prep = max(0.0, float(prep_hours or 0))
    turn = max(0.0, float(turnaround_hours or 0))
    return (start - timedelta(hours=prep), planning.after_turnaround(end, turn, holidays))


def booking_qty(line, events) -> float:
    """Fleet units reserved by a rental line.

    Consumables, comment/section rows, and temporary uncatalogued equipment do
    not draw from reusable owned catalog fleet availability.
    """
    if line.get("is_consumable") or domain.is_comment_line(line) or domain.is_temporary_line(line):
        return 0.0
    planned = domain.qty(line.get("qty"))
    return max(0.0, domain.qty(planned - domain.returned_qty(events)))


def reservation_intervals(line, events, project, as_of, quarantined=()):
    """Split pending, overdue, missing and returned quantities without losing turnaround."""
    turn = max(0.0, float(project.get("turnaround_hours") or 0))
    holidays = project.get("holidays", ())
    window = effective_booking_window(line, events, project.get("prep_buffer_hours"), turn, holidays)
    if not window or line.get("is_consumable") or domain.is_comment_line(line) or domain.is_temporary_line(line):
        return []
    start, end = window
    now = domain.parse_dt(as_of)
    due = domain.effective_expected_in(line, events)
    outstanding = domain.on_hire_qty(events)
    missing = domain.unresolved_missing_qty(events)
    pending = max(0, domain.qty(booking_qty(line, events) - outstanding))
    rows = []

    def reserve(amount, until, returned_at=None):
        if amount > 0 and until > start:
            rows.append({"item_code": line["item_code"], "qty": amount, "start": start,
                         "end": until, "turnaround_start": returned_at or (due if until == end else None),
                         "project": project.get("project_title") or line.get("rental_project")})

    # A serial already removed from fleet supply must not also consume capacity.
    out_codes, missing_codes = custody.outstanding(events)
    outstanding -= len(out_codes.intersection(quarantined))
    missing -= len(missing_codes.intersection(quarantined))
    if project.get("project_status") not in ("Closed", "Cancelled"):
        reserve(pending, end)
    reserve(outstanding - missing, datetime.max if due <= now else end)
    reserve(missing, datetime.max)
    for event in events:
        if event.get("event_type") == domain.EVENT_RETURN and event.get("event_timestamp"):
            held = set(custody.serials(event.get("serial_numbers"))).intersection(quarantined)
            received = domain.parse_dt(event["event_timestamp"])
            reserve(domain.qty(event["qty"]) - len(held), planning.after_turnaround(received, turn, holidays), received)
    return rows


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


def _capacity(bookings, holds, supply, fleet, start, end):
    """Sweep half-open intervals together. Apply simultaneous changes as one delta."""
    deltas = defaultdict(lambda: [0.0, 0.0, 0.0])
    deltas[start]
    for index, rows in enumerate((bookings, holds, supply)):
        for row in rows:
            left, right = domain.parse_dt(row.get("start")), domain.parse_dt(row.get("end"))
            qty = domain.qty(row.get("qty"))
            if not left or not right or qty <= 0 or max(start, left) >= min(end, right):
                continue
            deltas[max(start, left)][index] += qty
            if right < end:
                deltas[right][index] -= qty
    booked = held = partner = peak_supply = 0.0
    free = after = float("inf")
    worst = start
    for timestamp in sorted(deltas):
        b, h, p = deltas[timestamp]
        booked, held, partner = booked + b, held + h, partner + p
        free = min(free, fleet + partner - booked)
        if fleet + partner - booked - held < after:
            after = fleet + partner - booked - held
            worst = timestamp
        peak_supply = max(peak_supply, partner)
    return domain.qty(free), domain.qty(after), domain.qty(peak_supply), worst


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

    subhire_by_item: dict[str, list] = defaultdict(list)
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
            subhire_by_item[item_code].append({"start": s_start, "end": s_end, "qty": subhire.get("qty")})

    rows = []
    for item in items:
        code = item["item_code"]
        owned = domain.qty(owned_by_item.get(code, 0))
        quarantined = domain.qty(quarantined_by_item.get(code, 0))
        net_fleet = max(0.0, domain.qty(owned - quarantined))
        item_bookings = bookings_by_item.get(code, [])
        item_holds = holds_by_item.get(code, [])
        demand = peak_demand_in_window(item_bookings, w_start, w_end)
        committed = demand["peak_qty"]
        available, available_after_holds, subhire_qty, worst = _capacity(
            item_bookings, item_holds, subhire_by_item[code], net_fleet, w_start, w_end
        )
        shortage = max(0.0, -available)
        shortage_incl_holds = max(0.0, -available_after_holds)

        hold_demand = peak_demand_in_window(item_holds, w_start, w_end) if item_holds else {"peak_qty": 0.0}
        held_qty = hold_demand["peak_qty"]
        active_hold_labels = sorted({
            h["hold_label"] for h in item_holds
            if h.get("hold_label") and _overlaps(h["start"], h["end"], w_start, w_end)
        })

        reasons = set()
        if shortage_incl_holds:
            if quarantined:
                reasons.add("Quarantined")
            for booking in item_bookings:
                if domain.parse_dt(booking["start"]) <= worst < domain.parse_dt(booking["end"]):
                    turn = booking.get("turnaround_start")
                    reasons.add("Turnaround" if turn and worst >= turn else "Booked")
            if any(h["start"] <= worst < h["end"] for h in item_holds):
                reasons.add("Hold")
        if shortages_only and shortage_incl_holds <= 0:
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
                "shortage_reasons": ", ".join(sorted(reasons)),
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

    # Reuse the exact report calculation, clipping the first and last cells to the request.
    by_code = {}
    for slot in slots:
        stats = availability_rows(
            items, owned_by_item, bookings, subhires, quarantined_by_item,
            max(slot["start"], raw_start), min(slot["end"], w_end),
            holds=holds, as_of=as_of or raw_start,
        )
        for row in stats:
            code = row["item_code"]
            entry = by_code.setdefault(code, {
                "item_code": code, "item_name": row["item_name"],
                "net_fleet_qty": row["net_fleet_qty"], "cells": [],
            })
            if row["shortage_qty"]:
                status = "shortage"
            elif row["shortage_incl_holds_qty"]:
                status = "held"
            elif row["committed_qty"] and row["available_qty"] <= max(1, row["net_fleet_qty"] * 0.2):
                status = "tight"
            else:
                status = "ok"
            entry["cells"].append({
                "slot_index": slot["index"], "start": slot["label"], "status": status,
                **{k: row[k] for k in ("committed_qty", "held_qty", "available_qty", "shortage_qty",
                                      "available_after_holds_qty", "shortage_incl_holds_qty")},
            })
    rows = list(by_code.values())
    rows.sort(key=lambda r: r["item_code"])
    return {
        "slots": [{"index": s["index"], "label": s["label"], "hour": s["hour"]} for s in slots],
        "rows": rows,
    }
