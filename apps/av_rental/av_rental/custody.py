"""Serialized equipment and workshop rules. No database or Desk dependencies."""
from __future__ import annotations

from collections import Counter, defaultdict

from av_rental import compliance, domain


def serials(value):
    return [s.strip().upper() for s in (value or "").replace(",", "\n").splitlines() if s.strip()]


def outstanding(events):
    """Serial balances are independent of event sorting and timestamp precision."""
    balance = Counter()
    missing = Counter()
    for event in events:
        kind = event["event_type"]
        for serial in serials(event.get("serial_numbers")):
            balance[serial] += int(kind == domain.EVENT_ISSUE) - int(kind == domain.EVENT_RETURN)
            missing[serial] += int(kind == domain.EVENT_MISSING) - int(kind == domain.EVENT_FOUND)
    return {s for s, n in balance.items() if n > 0}, {s for s, n in missing.items() if n > 0}


def check_movement(line, event, prior, tracked):
    kind = event["event_type"]
    codes = serials(event.get("serial_numbers"))
    out, missing = outstanding(prior)
    if kind not in (domain.EVENT_ISSUE, domain.EVENT_RETURN, domain.EVENT_MISSING, domain.EVENT_FOUND):
        return
    if not codes and not tracked and not out:
        return
    if len(codes) != event["qty"] or len(set(codes)) != len(codes):
        raise domain.DomainError("Provide one distinct serial per unit")
    assigned = set(serials(line.get("serial_no")))
    for code in codes:
        if kind == domain.EVENT_ISSUE:
            if code in out or (assigned and code not in assigned):
                raise domain.DomainError(f"{code} is already out or assigned to another line")
        elif code not in out or (code in missing) != (kind == domain.EVENT_FOUND):
            raise domain.DomainError(f"{code} is not eligible for this movement on this line")


def check_stock_serial(stock, item_code, warehouse):
    if stock.get("item_code") != item_code:
        raise domain.DomainError("Serial belongs to another item")
    if stock.get("status") != "Active" or not stock.get("warehouse"):
        raise domain.DomainError("Serial is not in active stock")
    if warehouse and stock["warehouse"] != warehouse:
        raise domain.DomainError("Serial is at a different warehouse")


def unit_block(unit, today):
    if unit.get("status") != "Ready":
        return f"{unit['serial_no']} is not ready for hire"
    if unit.get("seal_status") == compliance.SEAL_BROKEN:
        return f"Broken seal on {unit['serial_no']}"
    inspection = compliance.evaluate_unit_inspection(unit, as_of=today)
    if inspection["blocking"] or (unit.get("inspection_type") and not inspection["next_inspection_due"]):
        return inspection["message"]


REPAIR_FIELDS = ["serial_no", "qty", "status", "severity", "quarantined", "repair_clearance",
                 "cleared_by", "cleared_at", "clearance_reason"]


def repair_blocks(ticket):
    """An old unchecked quarantine box is not a recorded safety release."""
    return ticket.get("status") != "Resolved" and not (
        ticket.get("repair_clearance") and not ticket.get("quarantined")
        and ticket.get("severity") == "Minor" and ticket.get("status") in ("In Repair", "Awaiting Parts")
        and ticket.get("cleared_by") and ticket.get("cleared_at") and (ticket.get("clearance_reason") or "").strip()
        and len(serials(ticket.get("serial_no"))) == 1 and domain.qty(ticket.get("qty")) == 1
    )


def quarantine_inventory(units, tickets, today):
    """Count each identified unit only once, plus any unnumbered ticket quantities."""
    blocked = defaultdict(set)
    totals = defaultdict(float)
    for unit in units:
        if unit_block(unit, today):
            blocked[unit["item_code"]].add(unit["serial_no"].strip().upper())
    for ticket in tickets:
        code = ticket["item_code"]
        ids = set(serials(ticket.get("serial_no")))
        blocked[code].update(ids)
        totals[code] += max(0, domain.qty(ticket["qty"]) - len(ids))
    for code, ids in blocked.items():
        totals[code] += len(ids)
    return dict(totals), blocked


def quarantine_counts(units, tickets, today):
    return quarantine_inventory(units, tickets, today)[0]


def evaluate_qc(checklist, submitted):
    """Use only the template's prompts and critical flags. Never infer a pass."""
    if not checklist or not isinstance(submitted, list):
        raise domain.DomainError("A complete QC checklist is required")
    by_code = {}
    for entry in submitted:
        if not isinstance(entry, dict) or not isinstance(entry.get("code"), str):
            raise domain.DomainError("Invalid QC row")
        code = entry["code"]
        if code in by_code or entry.get("passed") not in (0, 1, "0", "1"):
            raise domain.DomainError("Each QC check needs a unique code and explicit pass or fail")
        by_code[code] = entry
    if len(checklist) != len(by_code) or {r["code"] for r in checklist} != set(by_code):
        raise domain.DomainError("QC results must match every template check exactly once")
    rows = []
    for check in checklist:
        entry = by_code[check["code"]]
        rows.append(dict(code=check["code"], label=check["label"], critical=int(check["critical"]),
                         passed=int(entry["passed"]), note=entry.get("note") or ""))
    return rows, [r["code"] for r in rows if r["critical"] and not r["passed"]]
