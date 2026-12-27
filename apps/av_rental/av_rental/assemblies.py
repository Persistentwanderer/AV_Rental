"""Composite / sub-assembly unit engine & Frankenstein kit strategy. Pure Python.

Rental items such as LED panels (head + driver/PSU + dimmer + feeder cable),
COBs, HMIs, wireless video kits, drones, and cinema camera packages are booked
as a single line item during normal planning so Gear Lists stay uncluttered.

Each serialized `Rental Unit` tracks its hidden internal sub-components. When
components fail across two units (e.g. Unit 1 has a dead PSU, Unit 2 has a dead
LED panel), `find_frankenstein_candidates` / `build_frankenstein_plan` assemble
one working "Frankenstein" kit and park the faulty parts on the donor carcass,
cutting fleet outage in half while recording exact serial provenance.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable, Mapping

from av_rental import domain

UNIT_STATUS_READY = "Ready"
UNIT_STATUS_INCOMPLETE = "Incomplete"
UNIT_STATUS_QUARANTINED = "Donor / Quarantined"
UNIT_STATUS_RETIRED = "Retired"

COMP_OPERATIONAL = "Operational"
COMP_FAULTY = "Faulty"
COMP_MISSING = "Missing"
COMP_IN_REPAIR = "In Repair"


def _required_counts(required_roles: Iterable[Mapping]) -> tuple[dict[str, float], dict[str, str]]:
    counts: dict[str, float] = {}
    labels: dict[str, str] = {}
    for role in required_roles or ():
        code = (role.get("role_code") or "").strip().upper()
        if not code:
            continue
        labels[code] = role.get("component_role") or code
        if int(role.get("is_critical", 1)):
            counts[code] = counts.get(code, 0.0) + max(1.0, domain.qty(role.get("qty") or 1))
    return counts, labels


def _infer_roles_from_unit(unit: Mapping) -> list[dict]:
    """Derive required roles from the unit's own component list when no template is supplied."""
    totals: dict[str, dict] = {}
    for comp in unit.get("components") or ():
        code = (comp.get("role_code") or "").strip().upper()
        if not code:
            continue
        entry = totals.setdefault(
            code,
            {
                "role_code": code,
                "component_role": comp.get("component_role") or code,
                "qty": 0.0,
                "is_critical": int(comp.get("is_critical", 1)),
            },
        )
        entry["qty"] += 1.0
    return list(totals.values())


def evaluate_unit_health(unit: Mapping, required_roles: Iterable[Mapping] | None = None) -> dict:
    """Evaluate readiness, Frankenstein provenance, and missing/faulty roles for one Rental Unit."""
    roles = list(required_roles) if required_roles is not None else _infer_roles_from_unit(unit)
    unit_code = (unit.get("unit_code") or unit.get("name") or "").strip()
    components = list(unit.get("components") or ())

    req_counts, role_labels = _required_counts(roles)
    op_by_role: dict[str, list[dict]] = defaultdict(list)
    faulty: list[dict] = []
    borrowed: list[dict] = []

    for comp in components:
        code = (comp.get("role_code") or "").strip().upper()
        cond = comp.get("condition") or COMP_OPERATIONAL
        home = (comp.get("home_unit") or unit_code).strip()
        if cond == COMP_OPERATIONAL:
            op_by_role[code].append(dict(comp))
            if home and unit_code and home != unit_code:
                borrowed.append(
                    {
                        "role_code": code,
                        "component_role": comp.get("component_role") or role_labels.get(code, code),
                        "component_serial_no": comp.get("component_serial_no") or "",
                        "home_unit": home,
                    }
                )
        else:
            faulty.append(
                {
                    "role_code": code,
                    "component_role": comp.get("component_role") or role_labels.get(code, code),
                    "component_serial_no": comp.get("component_serial_no") or "",
                    "condition": cond,
                    "home_unit": home,
                }
            )

    missing_roles = []
    for role_code, needed in req_counts.items():
        have = len(op_by_role.get(role_code, ()))
        if have < needed:
            short = int(needed - have)
            label = role_labels.get(role_code, role_code)
            missing_roles.append(f"{label} (x{short})" if short > 1 else label)

    is_ready = len(missing_roles) == 0 and unit.get("status") != UNIT_STATUS_RETIRED
    is_frankenstein = len(borrowed) > 0

    if unit.get("status") == UNIT_STATUS_RETIRED:
        status = UNIT_STATUS_RETIRED
    elif is_ready:
        status = UNIT_STATUS_READY
    elif unit.get("status") == UNIT_STATUS_QUARANTINED and not op_by_role:
        status = UNIT_STATUS_QUARANTINED
    elif not any(comp.get("condition") == COMP_OPERATIONAL for comp in components) and components:
        status = UNIT_STATUS_QUARANTINED
    else:
        status = UNIT_STATUS_INCOMPLETE

    # Normal intact units stay completely silent (empty provenance string).
    provenance_summary = ""
    if is_frankenstein:
        parts = []
        for comp in components:
            if (comp.get("condition") or COMP_OPERATIONAL) != COMP_OPERATIONAL:
                continue
            code = (comp.get("role_code") or "").strip().upper()
            label = comp.get("component_role") or role_labels.get(code, code)
            serial = comp.get("component_serial_no") or "?"
            home = (comp.get("home_unit") or unit_code).strip()
            if home and unit_code and home != unit_code:
                parts.append(f"{label} ({serial} from {home})")
            else:
                parts.append(f"{label} ({serial})")
        provenance_summary = "FRANKENSTEIN: " + " + ".join(parts)

    return {
        "unit_code": unit_code,
        "is_ready": is_ready,
        "status": status,
        "is_frankenstein": is_frankenstein,
        "borrowed_components": borrowed,
        "faulty_components": faulty,
        "missing_roles": missing_roles,
        "provenance_summary": provenance_summary,
    }


def effective_quarantined_units(units: Iterable[Mapping], required_roles: Iterable[Mapping] | None = None) -> int:
    """Count units that are NOT Ready (used to prove Frankenstein rescue lowers fleet outage)."""
    return sum(1 for unit in units if not evaluate_unit_health(unit, required_roles)["is_ready"])


def find_frankenstein_candidates(
    units: Iterable[Mapping],
    required_roles: Iterable[Mapping] | None = None,
) -> dict:
    """Detect recoverable complete kits across broken/incomplete units of the same Item."""
    unit_list = list(units or ())
    if not unit_list:
        return {"can_assemble": False, "recoverable_units": 0, "plans": [], "leftover_faulty": []}

    roles = list(required_roles) if required_roles is not None else _infer_roles_from_unit(unit_list[0])
    req_counts, role_labels = _required_counts(roles)
    if not req_counts:
        return {"can_assemble": False, "recoverable_units": 0, "plans": [], "leftover_faulty": []}

    broken_units = []
    for unit in unit_list:
        if unit.get("status") == UNIT_STATUS_RETIRED:
            continue
        health = evaluate_unit_health(unit, roles)
        if not health["is_ready"]:
            broken_units.append(unit)

    pool: dict[str, list[dict]] = defaultdict(list)
    leftover_faulty: list[dict] = []
    for unit in broken_units:
        ucode = unit.get("unit_code") or unit.get("name") or ""
        for comp in unit.get("components") or ():
            rcode = (comp.get("role_code") or "").strip().upper()
            if (comp.get("condition") or COMP_OPERATIONAL) == COMP_OPERATIONAL:
                pool[rcode].append({"unit_code": ucode, "component": dict(comp)})
            else:
                leftover_faulty.append(
                    {
                        "unit_code": ucode,
                        "role_code": rcode,
                        "component_serial_no": comp.get("component_serial_no") or "",
                        "condition": comp.get("condition"),
                    }
                )

    recoverable = min(int(len(pool.get(code, ())) // need) for code, need in req_counts.items())
    if recoverable <= 0:
        return {
            "can_assemble": False,
            "recoverable_units": 0,
            "plans": [],
            "leftover_faulty": leftover_faulty,
        }

    # Build concrete plans picking a host unit that owns the most operational critical parts.
    remaining_pool: dict[str, list[dict]] = {k: list(v) for k, v in pool.items()}
    plans = []
    for _ in range(recoverable):
        selected: dict[str, list[dict]] = defaultdict(list)
        owner_counts: dict[str, int] = defaultdict(int)
        for code, need in req_counts.items():
            for _i in range(int(need)):
                entry = remaining_pool[code].pop(0)
                selected[code].append(entry)
                owner_counts[entry["unit_code"]] += 1

        host_code = max(owner_counts.items(), key=lambda kv: (kv[1], kv[0]))[0]
        donors = sorted({u for u in owner_counts if u != host_code})
        borrowed = []
        for code, entries in selected.items():
            for entry in entries:
                if entry["unit_code"] != host_code:
                    comp = entry["component"]
                    borrowed.append(
                        {
                            "role_code": code,
                            "component_role": comp.get("component_role") or role_labels.get(code, code),
                            "component_serial_no": comp.get("component_serial_no") or "",
                            "from_unit": entry["unit_code"],
                            "home_unit": comp.get("home_unit") or entry["unit_code"],
                        }
                    )
        plans.append(
            {
                "host_unit": host_code,
                "donor_units": donors,
                "borrowed_components": borrowed,
                "summary": f"Assemble {host_code} using "
                + ", ".join(
                    f"{b['component_role']} ({b['component_serial_no']}) from {b['from_unit']}"
                    for b in borrowed
                ),
            }
        )

    return {
        "can_assemble": True,
        "recoverable_units": len(plans),
        "plans": plans,
        "leftover_faulty": leftover_faulty,
    }


def build_frankenstein_plan(
    host_unit: Mapping,
    donor_units: Iterable[Mapping],
    required_roles: Iterable[Mapping] | None = None,
) -> dict:
    """Create explicit component transfer mutations to turn host_unit into a Ready Frankenstein unit."""
    host_code = (host_unit.get("unit_code") or host_unit.get("name") or "").strip()
    donors = list(donor_units or ())
    if not host_code:
        raise domain.DomainError("host_unit must have a unit_code")
    if not donors:
        raise domain.DomainError("At least one donor unit is required to assemble a Frankenstein kit")

    roles = list(required_roles) if required_roles is not None else _infer_roles_from_unit(host_unit)
    req_counts, role_labels = _required_counts(roles)

    host_comps = [dict(c, home_unit=c.get("home_unit") or host_code) for c in (host_unit.get("components") or ())]
    donor_maps = {}
    for donor in donors:
        dcode = (donor.get("unit_code") or donor.get("name") or "").strip()
        if not dcode or dcode == host_code:
            continue
        donor_maps[dcode] = [
            dict(c, home_unit=c.get("home_unit") or dcode) for c in (donor.get("components") or ())
        ]

    if not donor_maps:
        raise domain.DomainError("No valid donor units distinct from host_unit")

    transfers: list[dict] = []
    parked_faulty: list[dict] = []
    primary_donor = sorted(donor_maps.keys())[0]

    # Count working critical components already on host.
    def _working(comps, rcode):
        return [
            c for c in comps
            if (c.get("role_code") or "").strip().upper() == rcode
            and (c.get("condition") or COMP_OPERATIONAL) == COMP_OPERATIONAL
        ]

    for rcode, needed in req_counts.items():
        short = int(needed - len(_working(host_comps, rcode)))
        if short <= 0:
            continue
        for dcode, dcomps in donor_maps.items():
            for comp in list(dcomps):
                if short <= 0:
                    break
                if (comp.get("role_code") or "").strip().upper() != rcode:
                    continue
                if (comp.get("condition") or COMP_OPERATIONAL) != COMP_OPERATIONAL:
                    continue
                dcomps.remove(comp)
                host_comps.append(comp)
                transfers.append(
                    {
                        "role_code": rcode,
                        "component_role": comp.get("component_role") or role_labels.get(rcode, rcode),
                        "component_serial_no": comp.get("component_serial_no") or "",
                        "from_unit": dcode,
                        "to_unit": host_code,
                        "home_unit": comp.get("home_unit") or dcode,
                    }
                )
                short -= 1
            if short <= 0:
                break
        if short > 0:
            raise domain.DomainError(
                f"Cannot assemble {host_code}: still missing operational {role_labels.get(rcode, rcode)} (x{short})"
            )

    # Park faulty/missing/in-repair components from host onto primary donor carcass so host is clean & Ready.
    for comp in list(host_comps):
        if (comp.get("condition") or COMP_OPERATIONAL) != COMP_OPERATIONAL:
            host_comps.remove(comp)
            donor_maps[primary_donor].append(comp)
            parked_faulty.append(
                {
                    "role_code": (comp.get("role_code") or "").strip().upper(),
                    "component_serial_no": comp.get("component_serial_no") or "",
                    "from_unit": host_code,
                    "to_unit": primary_donor,
                    "condition": comp.get("condition"),
                }
            )

    updated_host = {**dict(host_unit), "unit_code": host_code, "components": host_comps}
    host_health = evaluate_unit_health(updated_host, roles)
    updated_host["status"] = host_health["status"]
    updated_host["is_frankenstein"] = host_health["is_frankenstein"]
    updated_host["frankenstein_summary"] = host_health["provenance_summary"]

    updated_donors = []
    for donor in donors:
        dcode = (donor.get("unit_code") or donor.get("name") or "").strip()
        if dcode not in donor_maps:
            continue
        ud = {**dict(donor), "unit_code": dcode, "components": donor_maps[dcode]}
        dhealth = evaluate_unit_health(ud, roles)
        ud["status"] = UNIT_STATUS_QUARANTINED if not dhealth["is_ready"] else dhealth["status"]
        ud["is_frankenstein"] = dhealth["is_frankenstein"]
        ud["frankenstein_summary"] = dhealth["provenance_summary"]
        updated_donors.append(ud)

    return {
        "host_unit": updated_host,
        "donor_units": updated_donors,
        "transfers": transfers,
        "parked_faulty": parked_faulty,
        "provenance_summary": host_health["provenance_summary"],
    }


def build_restore_plan(
    frankenstein_unit: Mapping,
    home_units: Iterable[Mapping],
    required_roles: Iterable[Mapping] | None = None,
) -> dict:
    """Return every borrowed component from a Frankenstein unit back to its home_unit."""
    host_code = (frankenstein_unit.get("unit_code") or frankenstein_unit.get("name") or "").strip()
    roles = list(required_roles) if required_roles is not None else _infer_roles_from_unit(frankenstein_unit)
    units_by_code: dict[str, dict] = {
        host_code: {
            **dict(frankenstein_unit),
            "unit_code": host_code,
            "components": [dict(c) for c in (frankenstein_unit.get("components") or ())],
        }
    }
    for hu in home_units or ():
        hcode = (hu.get("unit_code") or hu.get("name") or "").strip()
        if hcode and hcode != host_code:
            units_by_code[hcode] = {
                **dict(hu),
                "unit_code": hcode,
                "components": [dict(c) for c in (hu.get("components") or ())],
            }

    returned = []
    for code, unit in list(units_by_code.items()):
        for comp in list(unit["components"]):
            home = (comp.get("home_unit") or code).strip()
            if home and home != code and home in units_by_code:
                unit["components"].remove(comp)
                units_by_code[home]["components"].append(comp)
                returned.append(
                    {
                        "component_serial_no": comp.get("component_serial_no") or "",
                        "role_code": (comp.get("role_code") or "").strip().upper(),
                        "from_unit": code,
                        "to_unit": home,
                    }
                )

    results = {}
    for code, unit in units_by_code.items():
        health = evaluate_unit_health(unit, roles)
        unit["status"] = health["status"]
        unit["is_frankenstein"] = health["is_frankenstein"]
        unit["frankenstein_summary"] = health["provenance_summary"]
        results[code] = unit

    return {"returned_components": returned, "units": results}
