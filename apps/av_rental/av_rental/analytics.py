"""Time-window planning metrics. These are rental estimates, not ledger postings."""
from collections import defaultdict
from datetime import timedelta
from itertools import groupby

from av_rental import domain


def period(first, last):
    start, stop = domain.parse_dt(first), domain.parse_dt(last)
    if not start or not stop or start.date() > stop.date():
        raise domain.DomainError("Choose a valid date range")
    return (start.replace(hour=0, minute=0, second=0, microsecond=0),
            stop.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1))


def allocation(start, end, window):
    """Return overlapping 24-hour days and the fraction of this hire inside the window."""
    a, b = domain.parse_dt(start), domain.parse_dt(end)
    if not a or not b or b <= a:
        return 0, 0
    seconds = max(0, (min(b, window[1]) - max(a, window[0])).total_seconds())
    return seconds / 86400, seconds / (b - a).total_seconds()


def supplier_rows(orders, window):
    suppliers = {}
    for order in orders:
        if order["status"] == "Cancelled":
            continue
        days, fraction = allocation(order["needed_from"], order["needed_until"], window)
        if not days:
            continue
        key = order["supplier"]
        row = suppliers.setdefault(key, dict(supplier=key, orders=0, received=0, on_time=0,
                                             blocked=0, sub_days=0, sub_cost=0))
        row["orders"] += 1
        row["blocked"] += int(bool(order.get("logistics_blocked")))
        row["sub_cost"] += fraction * float(order.get("estimated_cost") or 0)
        row["sub_days"] += days * domain.qty(order["qty"])
        receipt = domain.parse_dt(order.get("received_at"))
        if receipt:
            row["received"] += 1
            row["on_time"] += int(receipt <= domain.parse_dt(order["needed_from"]))
    for row in suppliers.values():
        row["reliability"] = round(100 * row["on_time"] / row["received"], 1) if row["received"] else None
        row["sub_cost"] = round(row["sub_cost"], 2)
        row["sub_days"] = round(row["sub_days"], 2)
    return sorted(suppliers.values(), key=lambda r: (-r["sub_cost"], r["supplier"]))


def equipment_data(lines, orders, tickets, window, now):
    rows = []

    def add(source, doc, **metrics):
        rows.append(dict(source=source, reference=doc["name"], item_code=doc["item_code"], **metrics))

    for line in lines:
        if line.get("is_consumable") or domain.is_comment_line(line) or not line.get("item_code"):
            continue
        days, fraction = allocation(*domain.usage_window(line), window)
        if fraction:
            units = days * domain.qty(line["qty"])
            add("Rental Line", line, revenue=round(float(line["line_total"] or 0) * fraction, 2),
                planned_days=units, owned_days=0 if line.get("is_subrented") else units,
                daily_rate=float(line.get("daily_rate") or 0), discount=float(line.get("discount_pct") or 0))
    for order in orders:
        days, fraction = allocation(order["needed_from"], order["needed_until"], window)
        if fraction and order["status"] != "Cancelled":
            add("Sub Hire Order", order, sub_cost=round(float(order["estimated_cost"] or 0) * fraction, 2),
                sub_days=days * domain.qty(order["qty"]))
    for ticket in tickets:
        start = domain.parse_dt(ticket["reported_on"])
        if not start:
            continue
        end = ticket.get("resolved_on") if ticket["status"] == "Resolved" else now
        days, _fraction = allocation(start, end, window)
        opened = window[0] <= start < window[1]
        if days or opened:
            add("Gear Maintenance Ticket", ticket, repair_days=days * domain.qty(ticket["qty"]),
                repair_cost=float(ticket.get("repair_cost") or 0) if opened else 0)
    return rows


SUMS = ("revenue", "sub_cost", "repair_cost", "sub_days", "repair_days", "planned_days", "owned_days")


def equipment_list(data, stock, window):
    """Recompute ratios from underlying rows for each section, including the grand total."""
    period_days = (window[1] - window[0]).days

    def aggregate(rows, **labels):
        metrics = {key: sum(r.get(key, 0) for r in rows) for key in SUMS}
        capacity = period_days * sum(max(0, stock.get(sku, 0)) for sku in {r["item_code"] for r in rows})
        for key in ("daily_rate", "discount"):
            metrics[key] = (sum(r[key] * r["planned_days"] for r in rows if key in r)
                            / metrics["planned_days"] if metrics["planned_days"] else None)
        metrics["usage"] = 100 * metrics["owned_days"] / capacity if capacity else None
        metrics["unusable"] = 100 * metrics["repair_days"] / capacity if capacity else None
        return dict(labels, **{k: round(v, 2) if v is not None else None for k, v in metrics.items()})

    out = []
    ordered = sorted(data, key=lambda r: (r["item_group"], r["item_code"]))
    for group, records in groupby(ordered, key=lambda r: r["item_group"]):
        records = list(records)
        for sku, rows in groupby(records, key=lambda r: r["item_code"]):
            out.append(aggregate(list(rows), item_group=group, item_code=sku))
        out.append(aggregate(records, item_group=group, total="Subtotal"))
    if ordered:
        out.append(aggregate(ordered, total="Grand Total"))
    return out


def project_groups(projects):
    counts = defaultdict(int)
    for project in projects:
        counts[(project.get("project_type") or "", project["project_status"])] += 1
    return [dict(project_type=kind, project_status=status, projects=n)
            for (kind, status), n in sorted(counts.items())]
