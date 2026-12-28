"""Warehouse day board, status configuration, transports timeline, cross-docking, and return routing.

Pure Python, zero Frappe imports.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta

from av_rental import domain

LOCKED_WAREHOUSE_STATUSES = (
    "Pending",
    "In Prep",
    "Prepped",
    "Loaded",
    "Out on Hire",
    "Returned",
)


def default_warehouse_statuses() -> list[dict]:
    """Default Kanban workflow statuses (locked system milestones + transitions)."""
    return [
        {
            "status_name": "Pending",
            "display_order": 1,
            "color": "gray",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
        {
            "status_name": "In Prep",
            "display_order": 2,
            "color": "blue",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
        {
            "status_name": "Prepped",
            "display_order": 3,
            "color": "purple",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
        {
            "status_name": "Loaded",
            "display_order": 4,
            "color": "orange",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
        {
            "status_name": "Out on Hire",
            "display_order": 5,
            "color": "yellow",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
        {
            "status_name": "Returned",
            "display_order": 6,
            "color": "green",
            "is_locked": 1,
            "allowed_next_statuses": "",
        },
    ]


def validate_warehouse_statuses(statuses: list[dict] | None) -> list[dict]:
    """Validate status config: locked statuses must stay present & locked; no duplicates."""
    if not statuses:
        return default_warehouse_statuses()

    seen: set[str] = set()
    normalized: list[dict] = []
    valid_colors = {"gray", "blue", "orange", "yellow", "green", "red", "purple"}
    locked_set = set(LOCKED_WAREHOUSE_STATUSES)

    for idx, row in enumerate(statuses, start=1):
        name = (row.get("status_name") or "").strip()
        if not name:
            raise domain.DomainError("Warehouse status name cannot be empty")
        if name in seen:
            raise domain.DomainError(f"Duplicate warehouse status {name!r}")
        seen.add(name)
        color = (row.get("color") or "gray").strip().lower()
        if color not in valid_colors:
            color = "gray"
        order = int(row.get("display_order") if row.get("display_order") is not None else idx)
        is_locked = 1 if (name in locked_set or int(bool(row.get("is_locked")))) else 0
        allowed_raw = (row.get("allowed_next_statuses") or "").strip()
        normalized.append(
            {
                "status_name": name,
                "display_order": order,
                "color": color,
                "is_locked": is_locked,
                "allowed_next_statuses": allowed_raw,
            }
        )

    missing_locked = [s for s in LOCKED_WAREHOUSE_STATUSES if s not in seen]
    if missing_locked:
        raise domain.DomainError(
            f"Locked system warehouse statuses cannot be removed: {', '.join(missing_locked)}"
        )

    normalized.sort(key=lambda r: (r["display_order"], r["status_name"]))
    for idx, row in enumerate(normalized, start=1):
        row["display_order"] = idx
    return normalized


def validate_prep_transition(
    current_status: str,
    next_status: str,
    statuses_config: list[dict] | None = None,
) -> None:
    """Ensure next_status exists and respects allowed_next_statuses rules if set."""
    cfg = validate_warehouse_statuses(statuses_config)
    by_name = {r["status_name"]: r for r in cfg}
    target = (next_status or "").strip()
    if target not in by_name:
        raise domain.DomainError(f"Unknown warehouse status {target!r}")
    curr = (current_status or "").strip()
    if not curr or curr == target:
        return
    curr_cfg = by_name.get(curr)
    if not curr_cfg:
        return
    raw_allowed = (curr_cfg.get("allowed_next_statuses") or "").strip()
    if not raw_allowed:
        return
    allowed = [s.strip() for s in raw_allowed.split(",") if s.strip()]
    if allowed and target not in allowed:
        raise domain.DomainError(
            f"Transition from {curr!r} to {target!r} is not allowed (allowed: {', '.join(allowed)})"
        )


def _to_target_date(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    parsed = domain.parse_dt(value)
    if parsed is None:
        return date.today()
    return parsed.date()


def detect_cross_docking_windows(
    gear_lists: list[dict],
    lines: list[dict],
    events: list[dict],
    target_date,
    turnaround_hours_by_item: dict[str, float] | None = None,
    max_gap_hours: float = 24.0,
) -> list[dict]:
    """Identify direct incoming-to-outgoing turnaround windows around target_date."""
    t_date = _to_target_date(target_date)
    day_start = datetime(t_date.year, t_date.month, t_date.day) - timedelta(hours=12)
    day_end = datetime(t_date.year, t_date.month, t_date.day) + timedelta(hours=36)
    turn_map = turnaround_hours_by_item or {}

    events_by_line: dict[str, list] = defaultdict(list)
    for ev in events:
        if ev.get("rental_line"):
            events_by_line[ev["rental_line"]].append(ev)

    lists_by_name = {gl["name"]: gl for gl in gear_lists}
    incoming_by_item: dict[str, list[dict]] = defaultdict(list)
    outgoing_by_item: dict[str, list[dict]] = defaultdict(list)

    for line in lines:
        if domain.is_comment_line(line) or line.get("is_consumable") or domain.is_temporary_line(line):
            continue
        code = (line.get("item_code") or "").strip()
        if not code:
            continue
        line_events = events_by_line.get(line["name"], [])
        eff_in = domain.effective_expected_in(line, line_events)
        p_out = domain.parse_dt(line.get("planned_out"))
        planned = domain.qty(line.get("qty"))
        issued = domain.issued_qty(line_events)
        on_hire = domain.on_hire_qty(line_events)
        ret_qty = on_hire if on_hire > 0 else (planned if issued <= 0 else 0.0)
        gl = lists_by_name.get(line.get("gear_list"), {})

        if eff_in and day_start <= eff_in <= day_end and ret_qty > 0:
            incoming_by_item[code].append(
                {
                    "project": line.get("rental_project") or "",
                    "gear_list": line.get("gear_list") or "",
                    "list_name": gl.get("list_name") or line.get("gear_list") or "",
                    "item_name": line.get("item_name") or code,
                    "at": eff_in,
                    "qty": ret_qty,
                }
            )
        if p_out and day_start <= p_out <= day_end and planned > 0 and issued < planned:
            outgoing_by_item[code].append(
                {
                    "project": line.get("rental_project") or "",
                    "gear_list": line.get("gear_list") or "",
                    "list_name": gl.get("list_name") or line.get("gear_list") or "",
                    "item_name": line.get("item_name") or code,
                    "at": p_out,
                    "qty": domain.qty(planned - issued),
                }
            )

    windows = []
    for code, inc_list in incoming_by_item.items():
        out_list = outgoing_by_item.get(code) or []
        req_turn = float(turn_map.get(code, 0) or 0)
        for inc in inc_list:
            for out in out_list:
                if inc["project"] and inc["project"] == out["project"]:
                    continue
                gap_hours = round((out["at"] - inc["at"]).total_seconds() / 3600.0, 2)
                if gap_hours < 0 or gap_hours > float(max_gap_hours):
                    continue
                if req_turn > 0 and gap_hours < req_turn:
                    severity = "tight"
                elif gap_hours <= 4.0:
                    severity = "direct"
                else:
                    severity = "ok"
                windows.append(
                    {
                        "item_code": code,
                        "item_name": inc["item_name"] or out["item_name"],
                        "overlapping_qty": domain.qty(min(inc["qty"], out["qty"])),
                        "from_project": inc["project"],
                        "from_gear_list": inc["gear_list"],
                        "from_list_name": inc["list_name"],
                        "returning_at": inc["at"].strftime("%Y-%m-%d %H:%M"),
                        "to_project": out["project"],
                        "to_gear_list": out["gear_list"],
                        "to_list_name": out["list_name"],
                        "departing_at": out["at"].strftime("%Y-%m-%d %H:%M"),
                        "gap_hours": gap_hours,
                        "required_turnaround_hours": req_turn,
                        "severity": severity,
                    }
                )
    windows.sort(key=lambda w: (w["gap_hours"], w["item_code"]))
    return windows


def build_transports_timeline(
    target_date,
    gear_lists: list[dict],
    sub_hires: list[dict] | None = None,
    shipments: list[dict] | None = None,
) -> list[dict]:
    """Merge daily van dispatches/returns, sub-hire pickups, and shipments chronologically."""
    t_date = _to_target_date(target_date)
    events: list[dict] = []

    for gl in gear_lists:
        p_out = domain.parse_dt(gl.get("planned_out"))
        p_in = domain.parse_dt(gl.get("planned_in"))
        veh = (gl.get("vehicle_ref") or "").strip()
        if p_out and p_out.date() == t_date:
            events.append(
                {
                    "time": p_out.strftime("%H:%M"),
                    "timestamp": p_out.strftime("%Y-%m-%d %H:%M"),
                    "kind": "Dispatch",
                    "ref": gl["name"],
                    "title": gl.get("list_name") or gl["name"],
                    "vehicle_ref": veh,
                    "project": gl.get("rental_project") or "",
                    "status": gl.get("prep_status") or "Pending",
                }
            )
        if p_in and p_in.date() == t_date:
            events.append(
                {
                    "time": p_in.strftime("%H:%M"),
                    "timestamp": p_in.strftime("%Y-%m-%d %H:%M"),
                    "kind": "Return",
                    "ref": gl["name"],
                    "title": gl.get("list_name") or gl["name"],
                    "vehicle_ref": veh,
                    "project": gl.get("rental_project") or "",
                    "status": gl.get("list_status") or "Planned",
                }
            )

    for sh in sub_hires or []:
        pickup = domain.parse_dt(sh.get("pickup_window_start") or sh.get("needed_from"))
        if pickup and pickup.date() == t_date and sh.get("status") != "Cancelled":
            events.append(
                {
                    "time": pickup.strftime("%H:%M"),
                    "timestamp": pickup.strftime("%Y-%m-%d %H:%M"),
                    "kind": "Sub-Hire Pickup" if sh.get("fulfillment_mode") != "Courier Shipping" else "Sub-Hire Courier",
                    "ref": sh.get("name") or "",
                    "title": f"{sh.get('item_code') or ''} x{domain.qty(sh.get('qty')):g}",
                    "vehicle_ref": (sh.get("vehicle_ref") or "").strip(),
                    "project": sh.get("rental_project") or "",
                    "status": sh.get("status") or "Requested",
                }
            )

    for ship in shipments or []:
        at = domain.parse_dt(ship.get("shipped_at") or ship.get("expected_delivery") or ship.get("modified"))
        if at and at.date() == t_date:
            events.append(
                {
                    "time": at.strftime("%H:%M"),
                    "timestamp": at.strftime("%Y-%m-%d %H:%M"),
                    "kind": "Shipment",
                    "ref": ship.get("name") or "",
                    "title": ship.get("carrier") or ship.get("tracking_number") or ship.get("name") or "Shipment",
                    "vehicle_ref": ship.get("carrier") or "",
                    "project": ship.get("rental_project") or "",
                    "status": ship.get("status") or "",
                }
            )

    events.sort(key=lambda e: (e["timestamp"], e["kind"], e["ref"]))
    return events


def build_day_board(
    target_date,
    gear_lists: list[dict],
    lines: list[dict],
    events: list[dict],
    sub_hires: list[dict] | None = None,
    shipments: list[dict] | None = None,
    statuses_config: list[dict] | None = None,
    turnaround_hours_by_item: dict[str, float] | None = None,
) -> dict:
    """Assemble the daily Warehouse Day Board with Kanban columns, transports, and cross-docking."""
    t_date = _to_target_date(target_date)
    cfg = validate_warehouse_statuses(statuses_config)
    valid_status_names = {r["status_name"] for r in cfg}

    lines_by_list: dict[str, list] = defaultdict(list)
    for line in lines:
        if not domain.is_comment_line(line):
            lines_by_list[line["gear_list"]].append(line)

    events_by_line: dict[str, list] = defaultdict(list)
    for ev in events:
        if ev.get("rental_line"):
            events_by_line[ev["rental_line"]].append(ev)

    columns_map: dict[str, list[dict]] = {r["status_name"]: [] for r in cfg}
    total_cards = 0

    for gl in gear_lists:
        if gl.get("is_group"):
            continue
        p_out = domain.parse_dt(gl.get("planned_out"))
        p_in = domain.parse_dt(gl.get("planned_in"))
        list_status = gl.get("list_status") or domain.STATUS_PLANNED
        prep_status = (gl.get("prep_status") or "Pending").strip()
        is_today = bool(
            (p_out and p_out.date() == t_date)
            or (p_in and p_in.date() == t_date)
            or list_status in (domain.STATUS_ISSUED, domain.STATUS_PARTIAL)
        )
        if not is_today:
            continue

        if prep_status not in valid_status_names:
            prep_status = "Out on Hire" if list_status in (domain.STATUS_ISSUED, domain.STATUS_PARTIAL) else (
                "Returned" if list_status == domain.STATUS_RETURNED else "Pending"
            )

        gl_lines = lines_by_list.get(gl["name"], [])
        planned_qty = 0.0
        issued_qty = 0.0
        weight_kg = 0.0
        subrent_count = 0
        for line in gl_lines:
            q = domain.qty(line.get("qty"))
            planned_qty += q
            issued_qty += domain.issued_qty(events_by_line.get(line["name"], []))
            weight_kg += q * float(line.get("unit_weight_kg") or 0)
            if line.get("is_subrented"):
                subrent_count += 1

        card = {
            "gear_list": gl["name"],
            "list_name": gl.get("list_name") or gl["name"],
            "rental_project": gl.get("rental_project") or "",
            "list_status": list_status,
            "prep_status": prep_status,
            "vehicle_ref": gl.get("vehicle_ref") or "",
            "warehouse": gl.get("warehouse") or "",
            "planned_out": p_out.strftime("%Y-%m-%d %H:%M") if p_out else "",
            "planned_in": p_in.strftime("%Y-%m-%d %H:%M") if p_in else "",
            "line_count": len(gl_lines),
            "planned_qty": domain.qty(planned_qty),
            "issued_qty": domain.qty(issued_qty),
            "total_weight_kg": round(weight_kg, 2),
            "subrented_count": subrent_count,
        }
        columns_map[prep_status].append(card)
        total_cards += 1

    columns = [
        {
            "status_name": r["status_name"],
            "display_order": r["display_order"],
            "color": r["color"],
            "is_locked": r["is_locked"],
            "cards": columns_map[r["status_name"]],
        }
        for r in cfg
    ]

    transports = build_transports_timeline(t_date, gear_lists, sub_hires=sub_hires, shipments=shipments)
    cross_docking = detect_cross_docking_windows(
        gear_lists,
        lines,
        events,
        t_date,
        turnaround_hours_by_item=turnaround_hours_by_item,
    )
    return {
        "target_date": t_date.isoformat(),
        "columns": columns,
        "transports": transports,
        "cross_docking": cross_docking,
        "summary": {
            "total_cards": total_cards,
            "transport_count": len(transports),
            "cross_dock_count": len(cross_docking),
            "tight_cross_dock_count": sum(1 for w in cross_docking if w["severity"] in ("tight", "direct")),
        },
    }


def plan_alternate_warehouse_return(
    gear_list_doc: dict,
    lines_by_name: dict[str, dict],
    specs: list[dict],
    target_warehouse: str,
) -> dict:
    """Plan return events + Stock Entry Material Transfers when returning to a different warehouse."""
    dest = (target_warehouse or "").strip()
    if not dest:
        raise domain.DomainError("Target warehouse is required")
    return_specs = []
    transfer_items = []
    for spec in specs or []:
        line_name = spec.get("rental_line")
        q = domain.qty(spec.get("qty"))
        if not line_name or q <= 0:
            continue
        line = lines_by_name.get(line_name)
        if not line:
            raise domain.DomainError(f"Unknown rental line {line_name}")
        if domain.is_comment_line(line):
            continue
        src_wh = (line.get("warehouse") or gear_list_doc.get("warehouse") or "").strip()
        return_specs.append({"rental_line": line_name, "qty": q})
        if (
            src_wh
            and src_wh != dest
            and line.get("item_code")
            and not domain.is_temporary_line(line)
            and not line.get("is_consumable")
        ):
            transfer_items.append(
                {
                    "rental_line": line_name,
                    "item_code": line["item_code"],
                    "qty": q,
                    "s_warehouse": src_wh,
                    "t_warehouse": dest,
                }
            )
    if not return_specs:
        raise domain.DomainError("No valid lines supplied for alternate warehouse return")
    return {
        "return_specs": return_specs,
        "transfer_items": transfer_items,
        "target_warehouse": dest,
    }
