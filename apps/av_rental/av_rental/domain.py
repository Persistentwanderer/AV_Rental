"""Hire maths for nested gear lists.

No Frappe imports. Planned quantities and planned windows are inputs. Issue,
partial return, extend, damage, missing, and found are events. Effective
on-hire, logistics rollups, and warehouse pull sheets are derived.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime
from math import isfinite

EVENT_ISSUE = "Issue"
EVENT_RETURN = "Partial Return"
EVENT_EXTEND = "Extend"
EVENT_DAMAGE = "Damage"
EVENT_MISSING = "Missing"
EVENT_FOUND = "Found"
EVENT_TYPES = (
    EVENT_ISSUE,
    EVENT_RETURN,
    EVENT_EXTEND,
    EVENT_DAMAGE,
    EVENT_MISSING,
    EVENT_FOUND,
)

STATUS_PLANNED = "Planned"
STATUS_ISSUED = "Issued"
STATUS_PARTIAL = "Partially Returned"
STATUS_RETURNED = "Returned"

LINE_TYPE_CATALOG = "Catalog Item"
LINE_TYPE_TEMP = "Temporary Equipment"
LINE_TYPE_COMMENT = "Comment / Section"
LINE_TYPES = (
    LINE_TYPE_CATALOG,
    LINE_TYPE_TEMP,
    LINE_TYPE_COMMENT,
)


def is_comment_line(line) -> bool:
    return (line.get("line_type") or LINE_TYPE_CATALOG) == LINE_TYPE_COMMENT


def is_temporary_line(line) -> bool:
    return (line.get("line_type") or LINE_TYPE_CATALOG) == LINE_TYPE_TEMP


def usage_window(line) -> tuple[datetime | None, datetime | None]:
    """Return (usage_start, usage_end) if both are present and valid, else (planned_out, planned_in)."""
    u_start = parse_dt(line.get("usage_start"))
    u_end = parse_dt(line.get("usage_end"))
    if u_start is not None and u_end is not None and u_end > u_start:
        return (u_start, u_end)
    return (parse_dt(line.get("planned_out")), parse_dt(line.get("planned_in")))


def subproject_tree(projects, root: str) -> list[str]:
    """Cycle-safe DFS returning root and all descendant subproject names."""
    by_parent: dict[str | None, list[str]] = defaultdict(list)
    known: set[str] = set()
    for row in projects:
        name = row["name"]
        known.add(name)
        parent = row.get("parent_rental_project") or None
        by_parent[parent].append(name)
    if root not in known:
        raise DomainError(f"Unknown rental project {root}")
    ordered: list[str] = []
    stack = [root]
    seen: set[str] = set()
    while stack:
        current = stack.pop()
        if current in seen:
            raise DomainError("Rental project parent cycle")
        seen.add(current)
        ordered.append(current)
        stack.extend(reversed(by_parent.get(current, [])))
    return ordered


def suggest_companions(lines, companions_by_item: dict[str, list[dict]]) -> list[dict]:
    """Compute missing companion suggestions for a Gear List.

    Scales companion quantities by each parent line's qty, subtracts matching
    items/types already present on the list, and returns only positive shortfalls
    sorted with required companions first.
    """
    existing_by_item: dict[str, float] = defaultdict(float)
    existing_by_type: dict[str, float] = defaultdict(float)
    needed: dict[tuple[str, str], dict] = {}

    for line in lines:
        if is_comment_line(line):
            continue
        code = (line.get("item_code") or "").strip()
        gtype = (line.get("gear_item_type") or "").strip()
        line_qty = qty(line.get("qty"))
        if code:
            existing_by_item[code] += line_qty
        if gtype:
            existing_by_type[gtype] += line_qty

    for line in lines:
        if is_comment_line(line):
            continue
        code = (line.get("item_code") or "").strip()
        line_qty = qty(line.get("qty"))
        if not code or line_qty <= 0:
            continue
        for comp in companions_by_item.get(code) or []:
            c_item = (comp.get("companion_item_code") or "").strip()
            c_type = (comp.get("companion_type") or "").strip()
            c_prod = (comp.get("companion_product") or "").strip()
            per_unit = qty(comp.get("qty") or 1)
            if per_unit <= 0 or (not c_item and not c_type):
                continue
            key = (c_item, c_type)
            req_qty = qty(line_qty * per_unit)
            if key not in needed:
                needed[key] = {
                    "companion_type": c_type,
                    "companion_product": c_prod,
                    "companion_item_code": c_item,
                    "companion_item_name": comp.get("companion_item_name") or c_item or c_type,
                    "required_qty": 0.0,
                    "existing_qty": 0.0,
                    "suggested_qty": 0.0,
                    "is_required": int(bool(comp.get("is_required"))),
                    "notes": (comp.get("notes") or "").strip(),
                    "sources": [],
                }
            entry = needed[key]
            entry["required_qty"] = qty(entry["required_qty"] + req_qty)
            if comp.get("is_required"):
                entry["is_required"] = 1
            if not entry["companion_product"] and c_prod:
                entry["companion_product"] = c_prod
            if not entry["notes"] and comp.get("notes"):
                entry["notes"] = str(comp["notes"]).strip()
            src_label = line.get("item_name") or code
            if src_label not in entry["sources"]:
                entry["sources"].append(src_label)

    suggestions = []
    for (c_item, c_type), entry in needed.items():
        if c_item:
            have = qty(existing_by_item.get(c_item, 0.0))
        else:
            have = qty(existing_by_type.get(c_type, 0.0))
        shortfall = max(0.0, qty(entry["required_qty"] - have))
        if shortfall <= 0:
            continue
        entry["existing_qty"] = have
        entry["suggested_qty"] = shortfall
        suggestions.append(entry)

    suggestions.sort(key=lambda r: (-r["is_required"], r["companion_type"], r["companion_item_code"]))
    return suggestions


class DomainError(ValueError):
    """A hire action that would break the planned baseline or the qty rules."""


def parse_dt(value):
    """Return a naive datetime, or None when value is empty."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=None)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day)
    text = str(value).strip().replace("T", " ")
    if text.endswith("Z"):
        text = text[:-1]
    if "+" in text[10:]:
        text = text.split("+", 1)[0].strip()
    for fmt in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise DomainError(f"Unrecognised datetime {value!r}")


def qty(value) -> float:
    try:
        amount = float(value or 0)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DomainError("Quantity must be numeric") from exc
    if not isfinite(amount):
        raise DomainError("Quantity must be finite")
    return round(amount, 4)


def load_weight(value) -> float:
    try:
        weight = float(value or 0)
    except (TypeError, ValueError, OverflowError) as exc:
        raise DomainError("Weight must be numeric") from exc
    if not isfinite(weight) or weight < 0:
        raise DomainError("Weight must be finite and non-negative")
    return weight


def subtree_names(gear_lists, root: str) -> list[str]:
    """Depth-first names for root and its descendants. Rejects cycles."""
    by_parent: dict[str | None, list[str]] = defaultdict(list)
    known: set[str] = set()
    for row in gear_lists:
        name = row["name"]
        known.add(name)
        parent = row.get("parent_gear_list") or None
        by_parent[parent].append(name)
    if root not in known:
        raise DomainError(f"Unknown gear list {root}")
    ordered: list[str] = []
    stack = [root]
    seen: set[str] = set()
    while stack:
        current = stack.pop()
        if current in seen:
            raise DomainError("Gear list cycle")
        seen.add(current)
        ordered.append(current)
        stack.extend(reversed(by_parent.get(current, [])))
    return ordered


def events_for_line(events, line_name: str) -> list[dict]:
    return [event for event in events if event.get("rental_line") == line_name]


def sum_type(events, event_type: str) -> float:
    return qty(sum(qty(event.get("qty")) for event in events if event.get("event_type") == event_type))


def issued_qty(events) -> float:
    return sum_type(events, EVENT_ISSUE)


def returned_qty(events) -> float:
    return sum_type(events, EVENT_RETURN)


def damaged_qty(events) -> float:
    return sum_type(events, EVENT_DAMAGE)


def missing_qty(events) -> float:
    return sum_type(events, EVENT_MISSING)


def found_qty(events) -> float:
    return sum_type(events, EVENT_FOUND)


def unresolved_missing_qty(events) -> float:
    return max(0.0, qty(missing_qty(events) - found_qty(events)))


def on_hire_qty(events) -> float:
    return qty(issued_qty(events) - returned_qty(events))


def returnable_qty(events) -> float:
    """Qty currently out on site that can still be returned or extended."""
    return max(0.0, qty(on_hire_qty(events) - unresolved_missing_qty(events)))


def effective_expected_in(line, events):
    """Latest extension for the line, otherwise the planned return."""
    baseline = parse_dt(line.get("planned_in"))
    latest = None
    for event in events:
        if event.get("event_type") != EVENT_EXTEND:
            continue
        until = parse_dt(event.get("extended_until"))
        if until is None:
            continue
        if latest is None or until > latest:
            latest = until
    return latest or baseline


def validate_event(line, prior_events, new_event) -> dict:
    """Return a normalised event or raise DomainError. Does not mutate inputs."""
    event_type = new_event.get("event_type")
    if event_type not in EVENT_TYPES:
        raise DomainError(f"Unknown event type {event_type}")
    if is_comment_line(line):
        raise DomainError(f"Cannot record hire event on comment/section line {line.get('name')}")
    amount = qty(new_event.get("qty"))
    if amount <= 0:
        raise DomainError("Qty must be positive")
    reason = (new_event.get("reason") or "").strip()
    if not reason:
        raise DomainError("Reason is required")
    actor = (new_event.get("actor") or "").strip()
    if not actor:
        raise DomainError("Actor is required")
    timestamp = parse_dt(new_event.get("event_timestamp"))
    if timestamp is None:
        raise DomainError("Timestamp is required")

    line_events = events_for_line(prior_events, line["name"])
    issued = issued_qty(line_events)
    returned = returned_qty(line_events)
    damaged = damaged_qty(line_events)
    unresolved_missing = unresolved_missing_qty(line_events)
    planned = qty(line["qty"])
    on_hire = qty(issued - returned)
    available_on_site = max(0.0, qty(on_hire - unresolved_missing))
    is_consumable = bool(line.get("is_consumable"))
    extended_until = None

    if event_type == EVENT_ISSUE:
        if qty(issued + amount - planned) > 0:
            raise DomainError(
                f"Cannot issue {amount:g} of {line['name']}; "
                f"planned {planned:g}, already issued {issued:g}"
            )
    elif event_type == EVENT_RETURN:
        if is_consumable:
            raise DomainError(f"Cannot return consumable line {line['name']}")
        if qty(amount - available_on_site) > 0:
            raise DomainError(
                f"Cannot return {amount:g} of {line['name']}; "
                f"returnable on hire {available_on_site:g}"
            )
    elif event_type == EVENT_DAMAGE:
        # Damage is an incident against issued gear. It does not take gear off hire.
        if qty(damaged + amount - issued) > 0:
            raise DomainError(
                f"Cannot record damage of {amount:g} on {line['name']}; only {issued:g} issued"
            )
    elif event_type == EVENT_MISSING:
        if is_consumable:
            raise DomainError(f"Cannot mark consumable line {line['name']} as missing")
        if qty(amount - available_on_site) > 0:
            raise DomainError(
                f"Cannot mark {amount:g} missing on {line['name']}; "
                f"only {available_on_site:g} unaccounted on hire"
            )
    elif event_type == EVENT_FOUND:
        if qty(amount - unresolved_missing) > 0:
            raise DomainError(
                f"Cannot mark {amount:g} found on {line['name']}; "
                f"only {unresolved_missing:g} currently missing"
            )
    elif event_type == EVENT_EXTEND:
        if is_consumable:
            raise DomainError(f"Cannot extend consumable line {line['name']}")
        if available_on_site <= 0:
            raise DomainError(f"{line['name']} has nothing on hire to extend")
        if qty(amount - available_on_site) > 0:
            raise DomainError(
                f"Cannot extend {amount:g} of {line['name']}; "
                f"returnable on hire {available_on_site:g}"
            )
        extended_until = parse_dt(new_event.get("extended_until"))
        if extended_until is None:
            raise DomainError("Extend requires extended_until")
        current = effective_expected_in(line, line_events)
        if current is not None and extended_until <= current:
            raise DomainError("extended_until must be later than the current expected return")

    serial_numbers = (new_event.get("serial_numbers") or "").strip() or None

    return {
        "rental_line": line["name"],
        "gear_list": line["gear_list"],
        "rental_project": line["rental_project"],
        "event_type": event_type,
        "qty": amount,
        "reason": reason,
        "actor": actor,
        "event_timestamp": timestamp,
        "extended_until": extended_until,
        "batch_id": new_event.get("batch_id"),
        "scope": new_event.get("scope") or "Line",
        "serial_numbers": serial_numbers,
    }


def fulfilment_status(lines, events) -> str:
    """Derived list status from the lines passed in (usually a subtree).

    Consumables issued out are not expected back, so once all reusable items
    have returned, the list reaches Returned.
    """
    total_issued = 0.0
    reusable_issued = 0.0
    reusable_returned = 0.0
    events_by_line: dict[str, list] = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            events_by_line[event["rental_line"]].append(event)
    for line in lines:
        if is_comment_line(line):
            continue
        line_events = events_by_line.get(line["name"], [])
        line_issued = issued_qty(line_events)
        total_issued += line_issued
        if line.get("is_consumable"):
            continue
        reusable_issued += line_issued
        reusable_returned += returned_qty(line_events)
    total_issued = qty(total_issued)
    reusable_issued = qty(reusable_issued)
    reusable_returned = qty(reusable_returned)
    if total_issued <= 0:
        return STATUS_PLANNED
    if reusable_issued <= 0:
        # Only consumables were issued; nothing waits to come back.
        return STATUS_RETURNED
    reusable_on_hire = qty(reusable_issued - reusable_returned)
    if reusable_on_hire <= 0:
        return STATUS_RETURNED
    if reusable_returned > 0:
        return STATUS_PARTIAL
    return STATUS_ISSUED


def status_updates(gear_lists, lines, events, scope_root: str) -> dict[str, str]:
    """New list_status values for scope_root and its descendants only.

    Sibling lists and ancestors outside the subtree are absent from the result.
    Planned dates are never part of the result.
    """
    scope = subtree_names(gear_lists, scope_root)
    updates = {}
    for name in scope:
        subtree = set(subtree_names(gear_lists, name))
        sub_lines = [line for line in lines if line["gear_list"] in subtree]
        updates[name] = fulfilment_status(sub_lines, events)
    return updates


def list_path(name: str, lists_by_name: dict) -> str:
    parts: list[str] = []
    seen: set[str] = set()
    current = name
    while current and current not in seen:
        seen.add(current)
        row = lists_by_name.get(current)
        if not row:
            break
        parts.append(row.get("list_name") or current)
        current = row.get("parent_gear_list") or None
    return " / ".join(reversed(parts))


def rollup_logistics(gear_lists, lines, root: str | None = None) -> dict:
    """Aggregate weight (kg), power (W), estimated 230V amps, and unit counts."""
    if root is not None:
        allowed = set(subtree_names(gear_lists, root))
        scoped_lines = [line for line in lines if line["gear_list"] in allowed]
    else:
        scoped_lines = list(lines)

    unweighed = []
    total_weight = 0.0
    total_power = 0.0
    total_units = 0.0
    for line in scoped_lines:
        if is_comment_line(line):
            continue
        amount = qty(line.get("qty"))
        total_units += amount
        if amount < 0:
            raise DomainError("Load quantity cannot be negative")
        weight = load_weight(line.get("unit_weight_kg"))
        if amount and not weight:
            unweighed.append(line.get("name") or line.get("item_code") or line["gear_list"])
        total_weight += amount * weight
        total_power += amount * float(line.get("unit_power_watts") or 0)

    total_weight = round(total_weight, 2)
    total_power = round(total_power, 2)
    return {
        "line_count": len(scoped_lines),
        "unweighed_lines": unweighed,
        "total_units": qty(total_units),
        "total_weight_kg": total_weight,
        "total_power_watts": total_power,
        "estimated_amps_230v": round(total_power / 230.0, 2) if total_power > 0 else 0.0,
    }


def expand_kit(kit_items, multiplier: float, gear_list_meta: dict, include_optional: bool = False) -> list[dict]:
    """Expand a Gear Kit into Rental Line payloads for one Gear List."""
    scale = qty(multiplier)
    if scale <= 0:
        raise DomainError("Kit multiplier must be positive")
    if not kit_items:
        raise DomainError("Gear kit has no items")
    payloads: list[dict] = []
    for item in kit_items:
        if item.get("is_optional") and not include_optional:
            continue
        item_qty = qty(item.get("qty"))
        if item_qty <= 0:
            raise DomainError(f"Kit item {item.get('item_code')} qty must be positive")
        payloads.append(
            {
                "gear_list": gear_list_meta["name"],
                "rental_project": gear_list_meta["rental_project"],
                "item_code": item["item_code"],
                "item_name": item.get("item_name"),
                "qty": qty(item_qty * scale),
                "warehouse": gear_list_meta.get("warehouse"),
                "planned_out": gear_list_meta.get("planned_out"),
                "planned_in": gear_list_meta.get("planned_in"),
                "is_primary": bool(item.get("is_primary")),
                "is_consumable": bool(item.get("is_consumable")),
                "daily_rate": float(item.get("daily_rate") or 0),
                "unit_weight_kg": float(item.get("unit_weight_kg") or 0),
                "unit_power_watts": float(item.get("unit_power_watts") or 0),
                "description": item.get("notes") or "",
                "show_on_customer_documents": int(item.get("show_on_customer_documents") if item.get("show_on_customer_documents") is not None else 1),
                "returnable": int(item.get("returnable") if item.get("returnable") is not None else 1),
                "is_locked": int(item.get("is_locked") if item.get("is_locked") is not None else (0 if item.get("is_optional") else 1)),
                "allow_removal": int(item.get("allow_removal") or 0),
                "shortage_severity": item.get("shortage_severity") or "Blocking",
            }
        )
    if not payloads:
        raise DomainError("No non-optional items found in gear kit")
    return payloads


def effective_rows(gear_lists, lines, events) -> list[dict]:
    """Read-only on-hire rows. One row per rental line."""
    events_by_line: dict[str, list] = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            events_by_line[event["rental_line"]].append(event)
    lists_by_name = {row["name"]: row for row in gear_lists}
    rows = []
    for line in lines:
        line_events = events_by_line.get(line["name"], [])
        gear = lists_by_name.get(line["gear_list"], {})
        parent = gear.get("parent_gear_list")
        parent_row = lists_by_name.get(parent) if parent else None
        rows.append(
            {
                "rental_project": line.get("rental_project"),
                "gear_list": line["gear_list"],
                "gear_list_name": gear.get("list_name") or line["gear_list"],
                "list_path": list_path(line["gear_list"], lists_by_name),
                "parent_gear_list": parent,
                "parent_list_name": (parent_row or {}).get("list_name"),
                "rental_line": line["name"],
                "parent_rental_line": line.get("parent_rental_line"),
                "line_type": line.get("line_type") or LINE_TYPE_CATALOG,
                "item_code": line.get("item_code"),
                "item_name": line.get("item_name"),
                "is_consumable": int(bool(line.get("is_consumable"))),
                "is_subrented": int(bool(line.get("is_subrented"))),
                "sub_hire_order": line.get("sub_hire_order") or "",
                "added_in_warehouse": int(bool(line.get("added_in_warehouse"))),
                "planned_qty": 0.0 if is_comment_line(line) else qty(line["qty"]),
                "issued_qty": issued_qty(line_events),
                "returned_qty": returned_qty(line_events),
                "damaged_qty": damaged_qty(line_events),
                "missing_qty": unresolved_missing_qty(line_events),
                "on_hire_qty": on_hire_qty(line_events),
                "unit_weight_kg": 0.0 if is_comment_line(line) else float(line.get("unit_weight_kg") or 0),
                "unit_power_watts": 0.0 if is_comment_line(line) else float(line.get("unit_power_watts") or 0),
                "line_total": 0.0 if is_comment_line(line) else round(float(line.get("line_total") or 0), 2),
                "planned_out": parse_dt(line.get("planned_out")),
                "planned_in": parse_dt(line.get("planned_in")),
                "usage_start": parse_dt(line.get("usage_start")),
                "usage_end": parse_dt(line.get("usage_end")),
                "effective_expected_in": effective_expected_in(line, line_events),
                "list_status": gear.get("list_status"),
            }
        )
    rows.sort(key=lambda row: (row["list_path"], row.get("item_code") or ""))
    return rows


def pull_sheet_rows(
    gear_lists,
    lines,
    events,
    stock_by_item: dict[str, float] | None = None,
    outstanding_only: bool = False,
    source_filter: str = "All",
) -> list[dict]:
    """Warehouse pick list rows sorted by list path and item code."""
    stock_map = stock_by_item or {}
    events_by_line: dict[str, list] = defaultdict(list)
    for event in events:
        if event.get("rental_line"):
            events_by_line[event["rental_line"]].append(event)
    lists_by_name = {row["name"]: row for row in gear_lists}
    norm_source = (source_filter or "All").strip()
    rows = []
    for line in lines:
        comment = is_comment_line(line)
        is_sub = bool(line.get("is_subrented"))
        if not comment:
            if norm_source == "Owned Only" and is_sub:
                continue
            if norm_source == "Sub-Rented Only" and not is_sub:
                continue
        line_events = events_by_line.get(line["name"], [])
        planned = 0.0 if comment else qty(line.get("qty"))
        issued = 0.0 if comment else issued_qty(line_events)
        to_pull = 0.0 if comment else max(0.0, qty(planned - issued))
        if outstanding_only and not comment and to_pull <= 0:
            continue
        gear = lists_by_name.get(line["gear_list"], {})
        item_code = line.get("item_code") or ""
        unit_weight = 0.0 if comment else float(line.get("unit_weight_kg") or 0)
        unit_power = 0.0 if comment else float(line.get("unit_power_watts") or 0)
        rows.append(
            {
                "list_path": list_path(line["gear_list"], lists_by_name),
                "gear_list": line["gear_list"],
                "gear_list_name": gear.get("list_name") or line["gear_list"],
                "list_type": gear.get("list_type") or "",
                "prep_status": gear.get("prep_status") or "",
                "vehicle_ref": gear.get("vehicle_ref") or "",
                "rental_line": line["name"],
                "parent_rental_line": line.get("parent_rental_line"),
                "line_type": line.get("line_type") or LINE_TYPE_CATALOG,
                "item_code": item_code,
                "item_name": line.get("item_name") or line.get("description") or item_code,
                "is_consumable": 0 if comment else int(bool(line.get("is_consumable"))),
                "is_subrented": int(is_sub),
                "sub_hire_order": line.get("sub_hire_order") or "",
                "added_in_warehouse": int(bool(line.get("added_in_warehouse"))),
                "planned_qty": planned,
                "issued_qty": issued,
                "to_pull_qty": to_pull,
                "warehouse": line.get("warehouse") or gear.get("warehouse") or "",
                "warehouse_stock_qty": 0.0 if comment else qty(stock_map.get(item_code, 0.0)),
                "serial_no": (line.get("serial_no") or "").strip(),
                "total_weight_kg": round(planned * unit_weight, 2),
                "total_power_watts": round(planned * unit_power, 2),
                "planned_out": parse_dt(line.get("planned_out")),
                "usage_start": parse_dt(line.get("usage_start")),
                "usage_end": parse_dt(line.get("usage_end")),
            }
        )
    rows.sort(key=lambda row: (row["list_path"], row.get("parent_rental_line") or "", row["item_code"]))
    return rows
