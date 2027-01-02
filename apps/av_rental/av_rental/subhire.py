"""Supplier comparison and movements. No Frappe imports."""
from av_rental import domain, pricing


def compare_offers(qty, start, end, offers, *, convert=False):
    start, end = domain.parse_dt(start), domain.parse_dt(end)
    if not start or not end or start >= end:
        raise domain.DomainError("Choose a valid sub-hire period")
    required = domain.qty(qty)
    if required <= 0 or required != round(required, 2) or not offers:
        raise domain.DomainError("Enter a positive quantity and at least one supplier")
    factor = pricing.charge_factor(pricing.hire_days(start, end), pricing.PROFILE_3_DAY_WEEK)
    seen, rows = set(), []
    allocated = 0
    for row in offers:
        supplier = (row.get("supplier") or "").strip().casefold()
        if not supplier or supplier in seen:
            raise domain.DomainError("Choose distinct suppliers")
        seen.add(supplier)
        offered, rate, share = (domain.qty(row.get(k)) for k in ("offered_qty", "supplier_rate", "allocated_qty"))
        if any(n != round(n, 2) for n in (offered, rate, share)):
            raise domain.DomainError("Use at most two decimal places for supplier quotes")
        if min(offered, rate, share) < 0 or share > offered:
            raise domain.DomainError("Check quantities and rates against the supplier offer")
        if share and not rate:
            raise domain.DomainError("Enter a daily rate for each selected supplier")
        allocated += share
        rows.append(dict(quoted_cost=round(offered * rate * factor, 2),
                         allocated_cost=round(share * rate * factor, 2)))
    remaining = round(required - allocated, 2)
    if remaining < 0 or (convert and remaining != 0):
        raise domain.DomainError("Allocate exactly the requested quantity before creating orders")
    return dict(rows=rows, remaining=remaining, total=round(sum(r["allocated_cost"] for r in rows), 2))


def movements(orders, day, now):
    """Upcoming movements and unfinished work carried forward on today's board."""
    day = domain.parse_dt(day).date()
    result = []
    for order in orders:
        status = order.get("status")
        if status not in ("Confirmed", "Received"):
            continue
        inbound = status == "Confirmed"
        due = domain.parse_dt((order.get("courier_eta") if order.get("fulfillment_mode") == "Courier Shipping"
                               else order.get("pickup_window_start")) or order.get("needed_from"))
        for direction, at in (("in", due), ("out", domain.parse_dt(order.get("needed_until")))):
            if direction == "in" and not inbound:
                continue
            if not at or (at.date() != day and not (at.date() < day == now.date())):
                continue
            result.append(dict(direction=direction, due=str(at), overdue=at < now, order=order["name"],
                               supplier=order["supplier"], project=order["rental_project"], item=order["item_code"],
                               qty=order["qty"], status=status, modified=str(order["modified"])))
    return sorted(result, key=lambda r: (r["due"], r["order"], r["direction"]))
