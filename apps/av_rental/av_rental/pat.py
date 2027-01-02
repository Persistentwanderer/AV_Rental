"""Printable PAT evidence for issued equipment. This never updates inspection records."""

from collections import Counter, defaultdict

from av_rental import compliance, custody, domain


def _evidence(unit, today, expected):
    if not unit or unit.get("inspection_type") != "PAT Electrical":
        return "", "", "No PAT record"
    last = domain.parse_dt(unit.get("last_inspection_date"))
    due = domain.parse_dt(unit.get("next_inspection_due"))
    dates = (last.date().isoformat() if last else "", due.date().isoformat() if due else "")
    if unit.get("inspection_status") == compliance.INSPECTION_FAILED:
        return *dates, "Failed"
    if not last or not due or last > today or due <= last:
        return *dates, "Check dates"
    if due < today:
        return *dates, "Overdue"
    if unit.get("inspection_status") not in (compliance.INSPECTION_CURRENT, compliance.INSPECTION_DUE_SOON):
        return *dates, "Check result"
    if not expected:
        return *dates, "Check return date"
    if due.date() < expected.date():
        return *dates, "Due before return"
    return *dates, "Current"


def inspection_rows(lists, lines, events, units, as_of):
    """Match issued serials by item and line. Keep missing and bulk stock visible for review."""
    today = domain.parse_dt(as_of).replace(hour=0, minute=0, second=0, microsecond=0)
    names = {row["name"]: row.get("list_name") or row["name"] for row in lists}
    history = defaultdict(list)
    for event in events:
        history[event["rental_line"]].append(event)
    by_serial = defaultdict(list)
    for unit in units:
        by_serial[(unit["item_code"], unit["serial_no"].strip().upper())].append(unit)

    rows = []
    counts = Counter()
    for line in lines:
        movements = history[line["name"]]
        qty = domain.on_hire_qty(movements)
        if qty <= 0 or line.get("is_consumable"):
            continue
        out, missing = custody.outstanding(movements)
        expected = domain.effective_expected_in(line, movements)
        base = {
            "gear_list": names.get(line["gear_list"], line["gear_list"]),
            "item_code": line["item_code"], "item_name": line.get("item_name") or "",
            "expected_return": expected.date().isoformat() if expected else "",
        }
        # A partial return without serials cannot establish which certificate still applies.
        if len(out) != qty or len(missing) != domain.unresolved_missing_qty(movements) or not missing <= out:
            rows.append(dict(base, qty=qty, serial_no="", last_test="", due="",
                             status="Check serials" if out or missing else "No serial recorded"))
            continue
        for serial in sorted(out):
            key = (line["item_code"], serial)
            counts[key] += 1
            matches = by_serial[key]
            last, due, status = _evidence(matches[0] if len(matches) == 1 else None, today, expected)
            if serial in missing:
                status = "Missing"
            elif len(matches) > 1:
                status = "Check serials"
            rows.append(dict(base, qty=1, serial_no=serial, last_test=last, due=due, status=status))
    for row in rows:
        if counts[(row["item_code"], row["serial_no"])] > 1:
            row.update(status="Check serials", last_test="", due="")
    return sorted(rows, key=lambda row: (row["gear_list"], row["item_code"], row["serial_no"]))
