"""Transactional validation for serialized rental movements."""
import frappe
from frappe.utils import nowdate, now_datetime

from av_rental import compliance, custody, domain


def validate_movement(line, event, prior, presented_seal):
    kind = event["event_type"]
    if kind not in (domain.EVENT_ISSUE, domain.EVENT_RETURN, domain.EVENT_MISSING, domain.EVENT_FOUND):
        return
    item = line.get("item_code")
    issue = kind == domain.EVENT_ISSUE
    tracked = bool(line.get("serial_no"))
    if issue and item:
        tracked = tracked or frappe.db.exists("Rental Unit", {"item_code": item}) or frappe.db.get_value(
            "Item", item, "has_serial_no"
        )
    custody.check_movement(line, event, prior, tracked)
    codes = custody.serials(event.get("serial_numbers"))
    if not codes or kind in (domain.EVENT_MISSING, domain.EVENT_FOUND):
        return
    if issue:
        # Locking reads see a competing transaction's commit, even under repeatable read.
        movements = frappe.db.sql(
            """select e.event_type, e.serial_numbers from `tabRental Event` e
               join `tabRental Line` l on l.name=e.rental_line
               where l.item_code=%s and e.event_type in ('Issue', 'Partial Return')
               and e.serial_numbers is not null for update""", (item,), as_dict=True,
        )
        out, _ = custody.outstanding(movements)
        if out.intersection(codes):
            raise domain.DomainError("A selected serial is already out on hire")
        tickets = frappe.db.get_values(
            "Gear Maintenance Ticket", {"item_code": item, "status": ["!=", "Resolved"]},
            custody.REPAIR_FIELDS, as_dict=True, for_update=True,
        )
        blocked = {s for t in tickets if custody.repair_blocks(t) for s in custody.serials(t.serial_no)}
        if blocked.intersection(codes):
            raise domain.DomainError("A selected serial has an open quarantine ticket")
    for serial in sorted(codes):
        name = frappe.db.get_value("Rental Unit", {"serial_no": serial}, "name", for_update=True)
        if issue:
            registered = frappe.db.get_value(
                "Serial No", serial, ["item_code", "status", "warehouse"], as_dict=True, for_update=True,
            )
            if registered:
                custody.check_stock_serial(registered, item, line.warehouse)
            elif not name or frappe.db.get_value("Item", item, "has_serial_no"):
                raise domain.DomainError(f"Unregistered stock serial {serial}")
        if not name:
            continue
        unit = frappe.get_doc("Rental Unit", name, for_update=True)
        if unit.item_code != item:
            raise domain.DomainError(f"Wrong item for serial {serial}")
        if issue:
            problem = custody.unit_block(unit.as_dict(), nowdate())
            if problem:
                raise domain.DomainError(problem)
            if unit.warehouse and line.warehouse and unit.warehouse != line.warehouse:
                raise domain.DomainError(f"Wrong warehouse for serial {serial}")
            if unit.is_frankenstein:
                note = f"{serial}: {unit.frankenstein_summary}"
                notes = frappe.db.get_value("Rental Line", line.name, "assigned_frankenstein_note", for_update=True) or ""
                if note not in notes.splitlines():
                    frappe.db.set_value("Rental Line", line.name, "assigned_frankenstein_note",
                                        (notes + "\n" + note).strip(), update_modified=False)
        if not unit.seal_number and unit.seal_status != compliance.SEAL_BROKEN:
            continue
        if len(codes) != 1:
            raise domain.DomainError("Record sealed units one at a time")
        result = compliance.evaluate_seal(unit.as_dict(), presented_seal or "")
        if issue and result["blocking"]:
            raise domain.DomainError(result["message"])
        if result["blocking"] or unit.seal_status == compliance.SEAL_BROKEN:
            # Receiving a suspect unit closes custody, but does not release it.
            unit.seal_status = compliance.SEAL_BROKEN
            unit.notes = ((unit.notes or "") + f"\n{now_datetime()} Return seal incident on {line.name}").strip()
        else:
            unit.seal_status = compliance.SEAL_VERIFIED
        unit.seal_verified_by = frappe.session.user
        unit.seal_verified_at = now_datetime()
        unit.save()
