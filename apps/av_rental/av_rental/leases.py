"""Supplier lease agreements: term supply and period billing.

Pure Python. A confirmed lease adds the linked quantity to fleet supply from
the start date until the end date, or until the gear is returned when the
agreement is open-ended. Costs are one charge per started billing period.

ERPNext Subscription bills customers. A Purchase Order is a one-off buy.
This module owns the operational lease; each period can raise a draft
Purchase Order so accounts still review the supplier cost in ERPNext.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from av_rental import domain

BILLING_PERIODS = ("Weekly", "Four-weekly", "Monthly", "Show or season")
ACTIVE_STATUSES = ("Confirmed", "Received")
OPEN_END = datetime(2099, 12, 31, 23, 59, 59)


def _add_months(start: datetime, months: int) -> datetime:
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, _days_in_month(year, month))
    return start.replace(year=year, month=month, day=day)


def _days_in_month(year: int, month: int) -> int:
    if month == 12:
        nxt = datetime(year + 1, 1, 1)
    else:
        nxt = datetime(year, month + 1, 1)
    return (nxt - datetime(year, month, 1)).days


def period_end(start: datetime, billing_period: str, term_end: datetime | None = None) -> datetime:
    if billing_period == "Weekly":
        end = start + timedelta(days=7)
    elif billing_period == "Four-weekly":
        end = start + timedelta(days=28)
    elif billing_period == "Monthly":
        end = _add_months(start, 1)
    elif billing_period == "Show or season":
        if term_end is None:
            raise domain.DomainError("A show or season lease needs an end date")
        end = term_end
    else:
        raise domain.DomainError(f"Unknown billing period {billing_period}")
    if term_end is not None and end > term_end and billing_period != "Show or season":
        return term_end
    return end


def billing_periods(start, end, billing_period: str, rate_per_period, as_of=None) -> list[dict]:
    """Return one charge for each billing period that has started by `as_of`.

    An open-ended lease (`end` blank) bills through `as_of`. A closed term bills
    every period that starts before the end, including a short final period.
    """
    start_dt = domain.parse_dt(start)
    end_dt = domain.parse_dt(end) if end else None
    as_of_dt = domain.parse_dt(as_of) if as_of else (end_dt or start_dt)
    if start_dt is None or as_of_dt is None:
        raise domain.DomainError("Lease billing needs a start date")
    if end_dt is not None and end_dt <= start_dt:
        raise domain.DomainError("Lease end must be after start")
    if billing_period not in BILLING_PERIODS:
        raise domain.DomainError(f"Unknown billing period {billing_period}")
    rate = round(float(rate_per_period or 0), 2)
    # Closed terms bill the whole agreed term. Open terms bill periods started by as_of.
    bill_until = end_dt if end_dt is not None else as_of_dt
    if bill_until <= start_dt:
        return []
    rows = []
    cursor = start_dt
    guard = 0
    while cursor < bill_until and guard < 600:
        guard += 1
        nxt = period_end(cursor, billing_period, end_dt)
        if nxt <= cursor:
            break
        rows.append(
            {
                "period_start": cursor,
                "period_end": nxt,
                "amount": rate,
                "billing_period": billing_period,
            }
        )
        if billing_period == "Show or season":
            break
        cursor = nxt
    return rows


def period_cost(start, end, billing_period: str, rate_per_period, as_of=None) -> float:
    return round(sum(row["amount"] for row in billing_periods(start, end, billing_period, rate_per_period, as_of)), 2)


def lease_window(lease: dict) -> tuple[datetime, datetime] | None:
    """Supply window. Return is due at the end; open leases stay in supply until returned."""
    if lease.get("status") not in ACTIVE_STATUSES:
        return None
    start = domain.parse_dt(lease.get("start_date"))
    if start is None:
        return None
    returned = domain.parse_dt(lease.get("returned_at")) if lease.get("returned_at") else None
    end = domain.parse_dt(lease.get("end_date")) if lease.get("end_date") else None
    if returned:
        end = returned if end is None else min(end, returned)
    if end is None:
        end = OPEN_END
    if end <= start:
        return None
    return start, end


def supply_rows(leases: list[dict]) -> list[dict]:
    """Flatten lease agreements into availability supply rows, one per linked item."""
    rows = []
    for lease in leases or []:
        window = lease_window(lease)
        if not window:
            continue
        start, end = window
        for item in lease.get("items") or []:
            qty = domain.qty(item.get("qty"))
            if not item.get("item_code") or qty <= 0:
                continue
            rows.append(
                {
                    "item_code": item["item_code"],
                    "qty": qty,
                    "status": "Confirmed",
                    "needed_from": start,
                    "needed_until": end,
                    "effective_available_from": start,
                    "effective_available_until": end,
                    "logistics_blocked": 0,
                    "lease_agreement": lease.get("name") or "",
                    "return_due": None if lease.get("end_date") in (None, "") and not lease.get("returned_at") else end,
                    "warehouse": lease.get("warehouse") or "",
                }
            )
    return rows


def reminder_dates(lease: dict, reminder_days: int = 14) -> dict:
    """Renewal reminder and return-due dates for staff follow-up."""
    end = domain.parse_dt(lease.get("end_date")) if lease.get("end_date") else None
    days = max(0, int(reminder_days or 0))
    renewal = end - timedelta(days=days) if end else None
    return {
        "renewal_reminder_on": renewal,
        "return_due_on": end,
        "open_ended": end is None,
    }


def validate_agreement(lease: dict) -> list[str]:
    errors = []
    start = domain.parse_dt(lease.get("start_date"))
    end = domain.parse_dt(lease.get("end_date")) if lease.get("end_date") else None
    if start is None:
        errors.append("Start date is required")
    if end is not None and start is not None and end <= start:
        errors.append("End date must be after start date")
    if lease.get("billing_period") not in BILLING_PERIODS:
        errors.append("Billing period is required")
    if float(lease.get("rate_per_period") or 0) < 0:
        errors.append("Rate per period cannot be negative")
    minimum = int(lease.get("minimum_term_days") or 0)
    if minimum and start and end and (end - start).days < minimum:
        errors.append("Lease term is shorter than the minimum term")
    if lease.get("billing_period") == "Show or season" and end is None:
        errors.append("A show or season lease needs an end date")
    if lease.get("insurance_certificate_required") and lease.get("status") in ACTIVE_STATUSES:
        if not lease.get("insurance_certificate_on_file"):
            errors.append("Insurance certificate is required before the lease can be confirmed")
    items = lease.get("items") or []
    if not items:
        errors.append("Link at least one item")
    for item in items:
        if domain.qty(item.get("qty")) <= 0:
            errors.append("Lease item qty must be positive")
        serials = [s.strip() for s in str(item.get("serial_numbers") or "").replace(",", "\n").splitlines() if s.strip()]
        if serials and domain.qty(item.get("qty")) and len(serials) != int(domain.qty(item.get("qty"))):
            errors.append("Serial count must match qty when serials are entered")
    return errors
