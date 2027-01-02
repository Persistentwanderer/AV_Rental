"""Shared rental calendar, project costs and Day Board calculations."""
from datetime import datetime, timedelta

from av_rental import domain


def fulfilment(method, address):
    """Older requests and projects may have no agreed method."""
    method = "" if method is None else method
    address = "" if address is None else address
    if method not in ("", "Collection", "Delivery") or not isinstance(address, str):
        raise domain.DomainError("Choose collection or delivery")
    address = address.strip()
    if method == "Delivery":
        if not address or len(address) > 500 or any(c in address for c in "<>\x00"):
            raise domain.DomainError("Enter a plain text delivery address of up to 500 characters")
    elif address:
        raise domain.DomainError("Clear the delivery address or choose delivery")
    return method, address


def working_seconds(start, end, holidays):
    """Exclude the overlap with each local non-working day exactly once."""
    total = (end - start).total_seconds()
    for day in set(holidays):
        left = datetime.combine(day, datetime.min.time())
        right = left + timedelta(days=1)
        total -= max(0, (min(end, right) - max(start, left)).total_seconds())
    return max(0, total)


def intersects_closure(start, end, holidays):
    return any(start.date() <= day and datetime.combine(day, datetime.min.time()) < end for day in holidays)


def after_turnaround(start, hours, holidays):
    """Consume turnaround only during working periods, keeping stock reserved throughout."""
    if hours <= 0:
        return start
    end = start + timedelta(hours=hours)
    for day in sorted(set(holidays)):
        left = datetime.combine(day, datetime.min.time())
        right = left + timedelta(days=1)
        if left >= end:
            break
        if start < right:
            end += right - max(start, left)
    return end


def project_charges(services, additional_costs):
    rows = []
    cost = 0
    for group, records in (("Services", services), ("Additional Costs", additional_costs)):
        for row in records or ():
            qty = domain.qty(row.get("qty"))
            unit_cost = domain.qty(row.get("unit_cost"))
            rate = domain.qty(row.get("rate"))
            if qty <= 0 or min(rate, unit_cost) < 0:
                raise domain.DomainError("Enter a positive quantity and non-negative costs and rates")
            cost += round(qty * unit_cost, 2)
            if not rate:
                continue
            if not row.get("item_code"):
                raise domain.DomainError("Choose an Item for every charge billed to the customer")
            rows.append(dict(group=group, item_code=row.get("item_code"), description=row.get("description"),
                             qty=qty, rate=rate, amount=round(qty * rate, 2)))
    return dict(charge_rows=rows, charge_total=round(sum(r["amount"] for r in rows), 2),
                project_cost=round(cost, 2))


def day_allocations(day, gear_lists, orders, shifts):
    """Clip intervals to the visible day. Touching allocations never conflict."""
    start = domain.parse_dt(day).replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    rows = []

    def add(kind, label, resource, source, left, right):
        if not resource or not left or not right:
            return
        left = max(domain.parse_dt(left), start)
        right = min(domain.parse_dt(right), end)
        if right <= left:
            return
        rows.append(dict(kind=kind, label=label, resource=resource, name=source["name"],
                         start=left.strftime("%H:%M"), end=right.strftime("%H:%M") if right < end else "24:00",
                         offset=(left-start).total_seconds()/864, width=(right-left).total_seconds()/864,
                         conflict=False))

    for gl in gear_lists:
        add("Gear List", gl["list_name"], gl.get("fleet_vehicle") or gl.get("vehicle_ref"), gl,
            gl.get("planned_out"), gl.get("planned_in"))
    for order in orders:
        if order.get("status") in ("Cancelled", "Returned to Supplier"):
            continue
        add("Sub Hire Order", order["item_code"], order.get("fleet_vehicle") or order.get("vehicle_ref"), order,
            order.get("pickup_window_start") or order.get("needed_from"),
            order.get("pickup_window_end") or order.get("needed_until"))
    for shift in shifts:
        if shift.get("status") != "Declined":
            add("Rental Crew Assignment", shift.get("role"), shift.get("external_crew_ref") or shift.get("crew_label"),
                shift, shift.get("start_at"), shift.get("end_at"))
    rows.sort(key=lambda r: (r["resource"], r["offset"]))
    last = {}
    for row in rows:
        key = (row["kind"] == "Rental Crew Assignment", row["resource"])
        other = last.get(key)
        if other and other["offset"] + other["width"] > row["offset"] + 1e-8:
            other["conflict"] = row["conflict"] = True
        if not other or other["offset"] + other["width"] <= row["offset"] + row["width"]:
            last[key] = row
    return rows
