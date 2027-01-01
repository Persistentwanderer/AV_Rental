"""Compliance, COI, deposit, payload, safety inspection, and ATA Carnet engine.

Zero Frappe imports so every safety and compliance rule can be unit-tested
and fuzzed directly without a running ERPNext site.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from math import isfinite

from av_rental import domain

COI_VALID = "Valid"
COI_EXPIRED = "Expired"
COI_UNDERINSURED = "Underinsured"
COI_MISSING = "Missing"
COI_WAIVED = "Waived"

INSPECTION_CURRENT = "Current"
INSPECTION_DUE_SOON = "Due Soon"
INSPECTION_OVERDUE = "Overdue"
INSPECTION_FAILED = "Failed"
INSPECTION_UNSCHEDULED = "Unscheduled"

DEPOSIT_UNPAID = "Unpaid"
DEPOSIT_PARTIAL = "Partial"
DEPOSIT_HELD = "Held"
DEPOSIT_NOT_REQUIRED = "Not Required"
DEPOSIT_REFUNDED = "Refunded"

SEAL_UNSEALED = "Unsealed"
SEAL_SEALED = "Sealed"
SEAL_BROKEN = "Broken"
SEAL_VERIFIED = "Verified"
SEAL_STATUSES = (SEAL_UNSEALED, SEAL_SEALED, SEAL_BROKEN, SEAL_VERIFIED)


def evaluate_seal(unit: dict, presented_seal: str | None = None) -> dict:
    """Validate tamper-evident seal integrity on a Rental Unit during dispatch/return."""
    unit_code = unit.get("unit_code") or unit.get("name") or ""
    expected = (unit.get("seal_number") or "").strip().upper()
    current_status = (unit.get("seal_status") or SEAL_UNSEALED).strip()
    presented = (presented_seal or "").strip().upper() if presented_seal is not None else ""

    if not expected:
        if presented:
            return {
                "unit_code": unit_code,
                "seal_number": presented,
                "status": SEAL_SEALED,
                "blocking": False,
                "tampered": False,
                "message": f"Seal {presented} recorded on unit {unit_code}",
            }
        return {
            "unit_code": unit_code,
            "seal_number": "",
            "status": SEAL_UNSEALED,
            "blocking": False,
            "tampered": False,
            "message": f"Unit {unit_code} has no tamper seal applied",
        }

    if current_status == SEAL_BROKEN and not presented:
        return {
            "unit_code": unit_code,
            "seal_number": expected,
            "status": SEAL_BROKEN,
            "blocking": True,
            "tampered": True,
            "message": f"Unit {unit_code} tamper seal {expected} is marked BROKEN",
        }

    if presented_seal is not None:
        if presented == expected:
            return {
                "unit_code": unit_code,
                "seal_number": expected,
                "status": SEAL_VERIFIED,
                "blocking": False,
                "tampered": False,
                "message": f"Tamper seal {expected} verified intact on {unit_code}",
            }
        return {
            "unit_code": unit_code,
            "seal_number": expected,
            "presented_seal": presented,
            "status": SEAL_BROKEN,
            "blocking": True,
            "tampered": True,
            "message": (
                f"TAMPER ALERT on {unit_code}: expected seal {expected}, "
                f"got {presented or 'MISSING'}"
            ),
        }

    return {
        "unit_code": unit_code,
        "seal_number": expected,
        "status": current_status or SEAL_SEALED,
        "blocking": current_status == SEAL_BROKEN,
        "tampered": current_status == SEAL_BROKEN,
        "message": f"Unit {unit_code} seal {expected} status: {current_status or SEAL_SEALED}",
    }


def _to_date(value) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    parsed = domain.parse_dt(value)
    if parsed is not None:
        return parsed.date()
    raw = str(value).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    raise domain.DomainError(f"Invalid date value: {value!r}")


def _non_negative(value, label: str) -> float:
    try:
        num = float(value or 0)
    except (TypeError, ValueError) as exc:
        raise domain.DomainError(f"{label} must be numeric") from exc
    if not isfinite(num):
        raise domain.DomainError(f"{label} must be finite")
    if num < 0:
        raise domain.DomainError(f"{label} cannot be negative")
    return round(num, 2)


def replacement_at_risk_total(lines: list[dict]) -> float:
    """Total replacement value for all non-consumable lines on a project."""
    total = 0.0
    for line in lines:
        if line.get("is_consumable"):
            continue
        q = domain.qty(line.get("qty"))
        val = _non_negative(line.get("replacement_value"), "replacement_value")
        total += q * val
    return round(total, 2)


def evaluate_coi(
    project: dict,
    lines: list[dict],
    as_of=None,
    baseline_hire: float | None = None,
) -> dict:
    """Validate Certificate of Insurance (COI) coverage and optional Damage Waiver."""
    at_risk = replacement_at_risk_total(lines)
    waiver_pct = _non_negative(project.get("damage_waiver_pct"), "damage_waiver_pct")
    if waiver_pct > 100.0:
        raise domain.DomainError("damage_waiver_pct cannot exceed 100")

    hire_base = (
        _non_negative(baseline_hire, "baseline_hire")
        if baseline_hire is not None
        else _non_negative(project.get("estimated_hire_total"), "estimated_hire_total")
    )
    waiver_amount = round(hire_base * (waiver_pct / 100.0), 2)

    policy = (project.get("coi_policy_number") or "").strip()
    insurer = (project.get("coi_insurer") or "").strip()
    coverage = _non_negative(project.get("coi_coverage_limit"), "coi_coverage_limit")
    expiry = _to_date(project.get("coi_expiry_date"))

    ref_date = _to_date(as_of) or date.today()
    planned_end = _to_date(project.get("planned_end"))
    required_through = max(ref_date, planned_end) if planned_end else ref_date

    shortfall = round(max(0.0, at_risk - coverage), 2)

    if not policy and expiry is None and coverage <= 0:
        if waiver_pct > 0:
            return {
                "status": COI_WAIVED,
                "policy_number": "",
                "insurer": "",
                "coverage_limit": 0.0,
                "replacement_at_risk": at_risk,
                "coverage_shortfall": 0.0,
                "expiry_date": None,
                "required_through": required_through.isoformat(),
                "damage_waiver_pct": waiver_pct,
                "damage_waiver_amount": waiver_amount,
                "blocking": False,
                "message": f"COI waived via {waiver_pct:g}% Loss & Damage Waiver ({waiver_amount:.2f})",
            }
        return {
            "status": COI_MISSING,
            "policy_number": "",
            "insurer": "",
            "coverage_limit": 0.0,
            "replacement_at_risk": at_risk,
            "coverage_shortfall": at_risk,
            "expiry_date": None,
            "required_through": required_through.isoformat(),
            "damage_waiver_pct": waiver_pct,
            "damage_waiver_amount": waiver_amount,
            "blocking": at_risk > 0,
            "message": "No Certificate of Insurance (COI) on file",
        }

    if expiry is None or expiry < required_through:
        return {
            "status": COI_EXPIRED,
            "policy_number": policy,
            "insurer": insurer,
            "coverage_limit": coverage,
            "replacement_at_risk": at_risk,
            "coverage_shortfall": shortfall,
            "expiry_date": expiry.isoformat() if expiry else None,
            "required_through": required_through.isoformat(),
            "damage_waiver_pct": waiver_pct,
            "damage_waiver_amount": waiver_amount,
            "blocking": True,
            "message": (
                f"COI expired ({expiry.isoformat() if expiry else 'missing date'}) "
                f"before required end date {required_through.isoformat()}"
            ),
        }

    if coverage < at_risk:
        return {
            "status": COI_UNDERINSURED,
            "policy_number": policy,
            "insurer": insurer,
            "coverage_limit": coverage,
            "replacement_at_risk": at_risk,
            "coverage_shortfall": shortfall,
            "expiry_date": expiry.isoformat(),
            "required_through": required_through.isoformat(),
            "damage_waiver_pct": waiver_pct,
            "damage_waiver_amount": waiver_amount,
            "blocking": True,
            "message": (
                f"COI limit ({coverage:.2f}) is below replacement value at risk "
                f"({at_risk:.2f}); shortfall {shortfall:.2f}"
            ),
        }

    return {
        "status": COI_VALID,
        "policy_number": policy,
        "insurer": insurer,
        "coverage_limit": coverage,
        "replacement_at_risk": at_risk,
        "coverage_shortfall": 0.0,
        "expiry_date": expiry.isoformat(),
        "required_through": required_through.isoformat(),
        "damage_waiver_pct": waiver_pct,
        "damage_waiver_amount": waiver_amount,
        "blocking": False,
        "message": f"COI valid through {expiry.isoformat()} (limit {coverage:.2f})",
    }


def evaluate_deposit(project: dict) -> dict:
    """Validate security deposit / retainer collection status."""
    required = _non_negative(project.get("security_deposit_required"), "security_deposit_required")
    received = _non_negative(project.get("security_deposit_received"), "security_deposit_received")
    declared = (project.get("deposit_status") or DEPOSIT_NOT_REQUIRED).strip()
    if declared == DEPOSIT_REFUNDED:
        received = 0.0
    shortfall = round(max(0.0, required - received), 2)

    if required <= 0:
        status = declared if declared in (DEPOSIT_REFUNDED, DEPOSIT_HELD) else DEPOSIT_NOT_REQUIRED
        return {
            "status": status,
            "required": 0.0,
            "received": received,
            "shortfall": 0.0,
            "blocking": False,
            "message": "No security deposit required",
        }

    if received >= required:
        status = DEPOSIT_HELD
        return {
            "status": status,
            "required": required,
            "received": received,
            "shortfall": 0.0,
            "blocking": False,
            "message": f"Security deposit satisfied ({received:.2f} / {required:.2f})",
        }

    status = DEPOSIT_PARTIAL if received > 0 else DEPOSIT_UNPAID
    if declared == DEPOSIT_REFUNDED:
        status = DEPOSIT_REFUNDED
    return {
        "status": status,
        "required": required,
        "received": received,
        "shortfall": shortfall,
        "blocking": True,
        "message": f"Security deposit {status.lower()}: {received:.2f} / {required:.2f} (shortfall {shortfall:.2f})",
    }


def evaluate_credit(project: dict) -> dict:
    """Credit Limit Gate: blocks when credit_limit > 0 and open_receivables + estimate > limit."""
    limit = _non_negative(project.get("credit_limit"), "credit_limit")
    open_rec = _non_negative(project.get("open_receivables"), "open_receivables")
    est = _non_negative(project.get("estimated_hire_total"), "estimated_hire_total")
    exposure = round(open_rec + est, 2)
    if limit <= 0:
        return {
            "status": "Not Enforced",
            "credit_limit": 0.0,
            "open_receivables": open_rec,
            "projected_exposure": exposure,
            "excess": 0.0,
            "blocking": False,
            "message": "No credit limit configured",
        }
    excess = round(max(0.0, exposure - limit), 2)
    if excess > 0:
        return {
            "status": "Exceeded",
            "credit_limit": limit,
            "open_receivables": open_rec,
            "projected_exposure": exposure,
            "excess": excess,
            "blocking": True,
            "message": f"Credit limit exceeded: {exposure:.2f} / {limit:.2f} (over by {excess:.2f})",
        }
    return {
        "status": "OK",
        "credit_limit": limit,
        "open_receivables": open_rec,
        "projected_exposure": exposure,
        "excess": 0.0,
        "blocking": False,
        "message": f"Within credit limit ({exposure:.2f} / {limit:.2f})",
    }


def evaluate_vehicle_payload(gear_lists: list[dict], lines: list[dict]) -> list[dict]:
    """Compare each Gear List's subtree total weight against max_payload_kg."""
    checks: list[dict] = []
    for gl in gear_lists:
        max_kg = _non_negative(gl.get("max_payload_kg"), "max_payload_kg")
        if not max_kg and gl.get("list_type") not in ("Truck", "Case / Rack"):
            continue
        rollup = domain.rollup_logistics(gear_lists, lines, root=gl["name"])
        total_kg = round(float(rollup.get("total_weight_kg") or 0), 2)
        overweight = round(max(0.0, total_kg - max_kg), 2)
        pct = round((total_kg / max_kg) * 100.0, 1) if max_kg else None
        if not max_kg:
            status = "Capacity missing"
            overweight = None
            blocking = True
        elif rollup["unweighed_lines"]:
            status = "Weight missing"
            blocking = True
        elif overweight > 0:
            status = "Overweight"
            blocking = True
        elif pct >= 90.0:
            status = "Near Limit (>=90%)"
            blocking = False
        else:
            status = "OK"
            blocking = False
        checks.append(
            {
                "gear_list": gl["name"],
                "list_name": gl.get("list_name") or gl["name"],
                "vehicle_ref": gl.get("vehicle_ref") or "",
                "total_weight_kg": total_kg,
                "max_payload_kg": max_kg,
                "utilization_pct": pct,
                "unweighed_lines": rollup["unweighed_lines"],
                "overweight_kg": overweight,
                "status": status,
                "blocking": blocking,
            }
        )
    return checks


def compute_next_inspection_due(last_inspection_date, interval_days: int = 180) -> date | None:
    last_dt = _to_date(last_inspection_date)
    if last_dt is None:
        return None
    days = int(interval_days or 0)
    if days <= 0:
        raise domain.DomainError("inspection_interval_days must be positive")
    return last_dt + timedelta(days=days)


def evaluate_unit_inspection(unit: dict, as_of=None, warn_days: int = 14) -> dict:
    """Evaluate PAT electrical test / calibration / airworthiness compliance for a Rental Unit."""
    ref_date = _to_date(as_of) or date.today()
    unit_code = unit.get("unit_code") or unit.get("name") or ""
    insp_type = (unit.get("inspection_type") or "").strip()
    current_status = (unit.get("inspection_status") or "").strip()
    due_date = _to_date(unit.get("next_inspection_due"))
    if due_date is None and unit.get("last_inspection_date"):
        due_date = compute_next_inspection_due(
            unit.get("last_inspection_date"),
            int(unit.get("inspection_interval_days") or 180),
        )

    if current_status == INSPECTION_FAILED:
        return {
            "unit_code": unit_code,
            "inspection_type": insp_type,
            "status": INSPECTION_FAILED,
            "next_inspection_due": due_date.isoformat() if due_date else None,
            "days_remaining": (due_date - ref_date).days if due_date else None,
            "blocking": True,
            "message": f"Unit {unit_code} FAILED safety inspection ({insp_type or 'QC'})",
        }

    if due_date is None:
        return {
            "unit_code": unit_code,
            "inspection_type": insp_type,
            "status": INSPECTION_UNSCHEDULED,
            "next_inspection_due": None,
            "days_remaining": None,
            "blocking": False,
            "message": f"Unit {unit_code} has no scheduled safety inspection",
        }

    days_left = (due_date - ref_date).days
    if days_left < 0:
        return {
            "unit_code": unit_code,
            "inspection_type": insp_type,
            "status": INSPECTION_OVERDUE,
            "next_inspection_due": due_date.isoformat(),
            "days_remaining": days_left,
            "blocking": True,
            "message": f"Unit {unit_code} safety inspection OVERDUE by {abs(days_left)} day(s) ({due_date.isoformat()})",
        }
    if days_left <= int(warn_days):
        return {
            "unit_code": unit_code,
            "inspection_type": insp_type,
            "status": INSPECTION_DUE_SOON,
            "next_inspection_due": due_date.isoformat(),
            "days_remaining": days_left,
            "blocking": False,
            "message": f"Unit {unit_code} safety inspection due in {days_left} day(s) ({due_date.isoformat()})",
        }
    return {
        "unit_code": unit_code,
        "inspection_type": insp_type,
        "status": INSPECTION_CURRENT,
        "next_inspection_due": due_date.isoformat(),
        "days_remaining": days_left,
        "blocking": False,
        "message": f"Unit {unit_code} inspection valid until {due_date.isoformat()}",
    }


def assess_project_compliance(
    project: dict,
    gear_lists: list[dict],
    lines: list[dict],
    units: list[dict] | None = None,
    as_of=None,
    baseline_hire: float | None = None,
) -> dict:
    """Aggregate COI, deposit, vehicle payload, and unit safety inspection checks."""
    coi = evaluate_coi(project, lines, as_of=as_of, baseline_hire=baseline_hire)
    deposit = evaluate_deposit(project)
    payloads = evaluate_vehicle_payload(gear_lists, lines)
    inspections = [evaluate_unit_inspection(u, as_of=as_of) for u in (units or [])]

    blocking_issues: list[str] = []
    warnings: list[str] = []

    if coi["blocking"]:
        blocking_issues.append(coi["message"])
    if deposit["blocking"]:
        blocking_issues.append(deposit["message"])
    for p in payloads:
        if p["status"] == "Capacity missing":
            blocking_issues.append(f"Payload capacity missing on {p['list_name']}")
        elif p["unweighed_lines"]:
            blocking_issues.append(f"Weight missing on {p['list_name']}: " + ", ".join(p["unweighed_lines"]))
        elif p["blocking"]:
            blocking_issues.append(
                f"Payload limit exceeded on {p['list_name']} ({p['total_weight_kg']} kg > {p['max_payload_kg']} kg)"
            )
        elif p["status"].startswith("Near Limit"):
            warnings.append(
                f"Payload near limit on {p['list_name']} ({p['total_weight_kg']} / {p['max_payload_kg']} kg, {p['utilization_pct']}%)"
            )
    for insp in inspections:
        if insp["blocking"]:
            blocking_issues.append(insp["message"])
        elif insp["status"] == INSPECTION_DUE_SOON:
            warnings.append(insp["message"])

    return {
        "passed": len(blocking_issues) == 0,
        "blocking_issues": blocking_issues,
        "warnings": warnings,
        "coi": coi,
        "deposit": deposit,
        "payloads": payloads,
        "inspections": inspections,
    }


def build_carnet_manifest(
    project: dict,
    gear_lists: list[dict],
    lines: list[dict],
    brand_countries: dict[str, str] | None = None,
    product_meta: dict[str, dict] | None = None,
) -> dict:
    """Generate an ATA Carnet / Customs Manifest excluding consumables."""
    lists_by_name = {gl["name"]: gl for gl in gear_lists}
    brand_countries = brand_countries or {}
    product_meta = product_meta or {}

    rows = []
    total_qty = 0.0
    total_weight = 0.0
    total_value = 0.0

    for line in lines:
        if line.get("is_consumable"):
            continue
        code = line.get("item_code") or ""
        q = domain.qty(line.get("qty"))
        if q <= 0:
            continue
        meta = product_meta.get(code, {})
        brand = (line.get("brand") or meta.get("brand") or "").strip()
        country = (line.get("country_of_origin") or brand_countries.get(brand) or meta.get("country") or "").strip()
        unit_wt = _non_negative(line.get("unit_weight_kg") or meta.get("weight_kg"), "unit_weight_kg")
        unit_val = _non_negative(line.get("replacement_value") or meta.get("replacement_value"), "replacement_value")
        line_wt = round(q * unit_wt, 2)
        line_val = round(q * unit_val, 2)
        gl = lists_by_name.get(line.get("gear_list"), {})
        rows.append(
            {
                "list_path": domain.list_path(line["gear_list"], lists_by_name) if line.get("gear_list") in lists_by_name else (line.get("gear_list") or ""),
                "vehicle_ref": gl.get("vehicle_ref") or "",
                "item_code": code,
                "item_name": line.get("item_name") or meta.get("product_name") or code,
                "manufacturer_part_no": line.get("manufacturer_part_no") or meta.get("manufacturer_part_no") or "",
                "brand": brand,
                "country_of_origin": country,
                "serial_no": (line.get("serial_no") or "").strip(),
                "qty": q,
                "unit_weight_kg": unit_wt,
                "total_weight_kg": line_wt,
                "unit_value": unit_val,
                "total_value": line_val,
            }
        )

    rows.sort(key=lambda r: (r["list_path"], r["item_code"]))
    for idx, row in enumerate(rows, start=1):
        row["item_no"] = idx
        total_qty += row["qty"]
        total_weight += row["total_weight_kg"]
        total_value += row["total_value"]

    return {
        "project": project.get("name") or "",
        "project_title": project.get("project_title") or "",
        "customer": project.get("customer") or "",
        "venue_name": project.get("venue_name") or "",
        "planned_start": str(project.get("planned_start") or ""),
        "planned_end": str(project.get("planned_end") or ""),
        "currency": project.get("currency") or "EUR",
        "rows": rows,
        "totals": {
            "total_items": len(rows),
            "total_qty": round(total_qty, 2),
            "total_weight_kg": round(total_weight, 2),
            "total_declared_value": round(total_value, 2),
        },
    }
