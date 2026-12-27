# Safety & Security Testing Protocol

Thorough verification protocol covering security, data integrity, and physical/operational safety for `AV_Rental` (ERPNext + Frappe custom app).

## Quick Automated Run

```bash
# Run full security, compliance, utilization, domain, metadata, syntax & hygiene checks
./scripts/verify-security.sh

# Pure domain & feature unit test suite only
./scripts/verify-domain.sh
```

> **Note:** Automated checks run **without** a live ERPNext container. Live runtime verification steps below (marked _Live Site_) should be executed against a staging ERPNext instance before any shared or public deployment.

---

## Domain 1: Authentication, RBAC & Broken Access Control (OWASP A01)

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| SEC-01 | Every `@frappe.whitelist()` method in `api.py` enforces an explicit RBAC guard (`_require_perm`, `_require_roles`, `_require_event_create`, `_require_finance_read`, or `_snapshot`). | Automated (`test_security.py`) | 100% endpoint coverage; 0 unguarded methods. |
| SEC-02 | `ignore_permissions=True` is forbidden outside admin/scheduler/catalog-seed/backfill/atomize helpers. | Automated (`test_security.py`) | Zero `ignore_permissions=True` in user-facing rental, hold, damage, or finance mutations. |
| SEC-03 | `Warehouse Technician` and `Service Technician` cannot delete `Rental Project` or `Rental Hold` and cannot read `project_cashflow_rows`. | Automated (`ROLE_MATRIX`) + _Live Site_ | HTTP 403 / `PermissionError` returned for unauthorized role calls. |
| SEC-04 | Unauthenticated (Guest) requests to all `av_rental.api.*` methods return HTTP 401/403. | _Live Site_ | No method uses `allow_guest=True`. |
| SEC-05 | Cross-project / sibling-list isolation: calling `issue_lines` or `partial_return` with `gear_list=Truck A` and a `rental_line` from `Truck B` fails cleanly. | Automated (`test_domain.py`) + _Live Site_ | Raises validation error; Truck B unchanged. |

## Domain 2: Audit-Trail Immutability & Tamper Resistance

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| AUD-01 | No role (including `System Manager` and `Rental Manager`) has `write`, `delete`, `cancel`, or `amend` permission on `Rental Event`. | Automated (`test_metadata.py`, `test_security.py`) | All disallowed permission flags absent or `0`. |
| AUD-02 | Controller `RentalEvent` blocks updates (`before_save`, `on_update`) and deletes (`on_trash`). | Automated (source check) + _Live Site_ | Saving or deleting an existing event raises exception. |
| AUD-03 | Baseline fields (`planned_out`, `planned_in`, `qty`) stay untouched when Extend/Damage/Partial Return events occur. | Automated (`test_domain.py`) | Verified across Harbour Lights Festival invariants. |
| AUD-04 | `refresh_logistics` uses `update_modified=False` so incident actions do not bump sibling/project timestamps. | _Live Site_ | `modified` timestamp unchanged on untouched records. |

## Domain 3: Injection, XSS & Barcode SVG Safety (OWASP A03)

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| INJ-01 | Parameterized SQL only: zero f-string, `.format()`, `%`, or `+` interpolation inside `frappe.db.sql(...)`. | Automated (`test_security.py`) | AST/regex check finds 0 violations. |
| INJ-02 | Client JS avoids `eval()`, `new Function()`, and raw `.innerHTML =`. HTML dialogs & print windows escape all dynamic strings with `frappe.utils.escape_html`. | Automated (`test_security.py`) | Zero dangerous sinks across `apps/av_rental/av_rental/public/js/*.js` and report JS. |
| INJ-03 | Code 128B SVG barcode generator XML-escapes `<script>`, quotes, and attributes in captions, subcaptions, and labels. | Automated (`test_security.py`) | Output parses cleanly as strict XML with no injected `<script>` element or event attribute. |
| INJ-04 | Barcode scanner input strips ASCII control characters (`\x00-\x1f`, `\x7f`) and rejects tampered Mod-36 checksums. | Automated (`test_security.py`, `test_barcodes.py`) | `checksum_valid is False` on tampered code; control bytes stripped. |
| INJ-05 | Non-ASCII barcode payloads raise `ValueError` instead of crashing or corrupting SVG. | Automated (`test_security.py`) | Raises `ValueError`. |

## Domain 4: SSRF & Media Pipeline Security (OWASP A10)

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| SSRF-01 | `sync-manufacturer-photos.py` rejects `file://`, `javascript:`, `ftp://`, `data:`, `localhost`, `*.local`, `*.internal`, `metadata.google.internal`, loopback (`127.0.0.1`, `::1`), RFC1918 (`10.x`, `172.16.x`, `192.168.x`), and cloud metadata (`169.254.169.254`). | Automated (`test_security.py`) | `is_safe_public_url()` returns `False` for every payload. |
| SSRF-02 | DNS resolution check (`resolve_dns=True`) blocks hostnames resolving to private/non-global IPs before opening a socket. | Automated (code audit) | Enforced in `_http_get()`. |
| MED-01 | Zero generated `.svg` product photos under `apps/av_rental/av_rental/public/images/products/`. | Automated (`test_catalog.py`) | Empty match. |
| MED-02 | Magic-byte validation rejects HTML/SVG/EXE payloads renamed to `.jpg`/`.png`/`.webp`. | Automated (`test_security.py`) | `detect_raster_ext()` returns `None`. |
| MED-03 | Generic site-wide `og-image` logo banners are blocked from product photo ingestion. | Automated (`test_security.py`) | `_is_candidate_image_url()` returns `False`. |

## Domain 5: Business Logic & Financial Abuse

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| BIZ-01 | Negative quantities, negative repair costs, negative deposits, negative replacement values, or discounts >100% are rejected. | Automated (`test_security.py`, `test_compliance.py`, `test_pricing.py`) | Raises `DomainError` / `ValidationError`. |
| BIZ-02 | Returning more than issued, returning consumables, or issuing more than planned fails. | Automated (`test_domain.py`, `test_security.py`) | Raises `DomainError`. |
| BIZ-03 | Expired, released, or already-converted holds cannot be re-challenged, extended, or converted; `expires_in_hours` bounded `(0, 8760]`, `challenge_hours` bounded `(0, 720]`. | Automated (`test_holds.py`) + API guard | Rejected cleanly. |
| BIZ-04 | Cyclic `Gear List` parent hierarchies (`A -> B -> A`) are detected and rejected. | Automated (`test_domain.py`, `test_security.py`) | Raises `DomainError`. |
| BIZ-05 | Sub-components (`CMP-<SKU>-<ROLE>`) always have `is_sales_item=0` and `av_is_internal_component=1` so they cannot be billed separately. | Automated (`test_assemblies.py`) | Confirmed on generated payloads. |
| BIZ-06 | `damage_waiver_pct` is bounded `[0, 100]` and billed accurately on draft `Sales Invoice`. | Automated (`test_compliance.py`) | Exact rounding verified. |

## Domain 6: Physical & Operational Safety Gates

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| SAF-01 | Overweight trucks/flightcases (`total_weight_kg > max_payload_kg`) raise a blocking compliance failure and Desk headline warning. | Automated (`test_compliance.py`) | `blocking=True`, `overweight_kg > 0`. |
| SAF-02 | Failed or overdue PAT electrical, calibration, drone airworthiness, or pressure-vessel inspections flag `blocking=True`, and a `Failed` inspection auto-quarantines the `Rental Unit`. | Automated (`test_compliance.py`) + `rental_unit.py` | `status = Donor / Quarantined`, `inspection_status = Failed`. |
| SAF-03 | Expired, missing (without waiver), or underinsured COI fails compliance when `replacement_at_risk > 0`. | Automated (`test_compliance.py`) | `blocking=True` with accurate shortfall. |
| SAF-04 | When `block_dispatch_on_compliance_fail = 1`, `EVENT_ISSUE` is blocked server-side until all blocking compliance/safety issues clear. | _Live Site_ | Raises `ValidationError` listing every blocking issue. |
| SAF-05 | Frankenstein rescue only combines compatible operational parts and immediately flags provenance (`FRANKENSTEIN: ...`) on the unit, pull sheet, and scanner. | Automated (`test_assemblies.py`) | Provenance shown only when `is_frankenstein == 1`. |
| SAF-06 | ATA Carnet / Customs Manifest excludes consumables and reconciles total qty, weight, and declared value. | Automated (`test_compliance.py`) | Totals match row sums exactly. |

## Domain 7: Container, Network & Secret Hygiene

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| INF-01 | `compose.yaml` binds the frontend port strictly to `127.0.0.1:` (never `0.0.0.0:`). | Automated (`test_security.py`) | Verified in `compose.yaml`. |
| INF-02 | MariaDB and Redis services publish **zero** host ports. | Automated (`test_security.py`) | Verified in `compose.yaml`. |
| INF-03 | `Dockerfile` runs as non-root `USER frappe`. | Automated (`test_security.py`) | Verified in `Dockerfile`. |
| INF-04 | `.env` is listed in `.gitignore`. | Automated (`test_security.py`) | Verified in `.gitignore`. |
| INF-05 | Zero committed credentials / tokens (`AKIA...`, `ghp_...`, `sk-...`, private key PEM headers). | Automated (`test_security.py`) | 0 matches across tracked source/docs. |
| INF-06 | Before any public deployment: replace `change-me` passwords in `.env`, terminate TLS (HTTPS + HSTS) via reverse proxy, enable fail2ban / rate limiting, restrict SSH to key-only. | _Live Site_ | Documented pre-flight sign-off. |

## Domain 8: Concurrency, Idempotency & Disaster Recovery (_Live Site_)

1. **Double-click / duplicate submit test:** Trigger `convert_hold_to_project` twice concurrently on the same hold -> confirm only **one** `Rental Project` is created (`existing: True` on second call).
2. **Simultaneous last-unit booking test:** Attempt two concurrent `1st Hold` / `Confirm` bookings on the last available unit -> confirm availability report surfaces the shortage accurately.
3. **Backup & restore drill:** Run `bench --site avrental.localhost backup --with-files`, restore into a disposable DB, and verify `./scripts/run-demo.sh` invariants and `Rental Event` count match 100%.

## Domain 9: Supply-Chain & Static Analysis Hygiene

1. **Syntax & script safety:** `python3 -m py_compile` on all `.py` files and `bash -n scripts/*.sh` (included in `./scripts/verify-security.sh`).
2. **Dependency pinning:** `compose.yaml` pins `frappe/erpnext:v16.54.0`, `mariadb:11.8`, and `redis:8.6-alpine` (no floating `:latest` tags).
3. **Recommended CI additions (optional):** `pip-audit`, `bandit -r apps/av_rental`, `trivy image` against the built ERPNext image, and `gitleaks detect`.

## Domain 10: Pre-Production Go / No-Go Sign-Off Checklist

- [ ] `./scripts/verify-security.sh` exits `0` with 0 failures.
- [ ] All `.env` secrets rotated away from `change-me` placeholders.
- [ ] TLS/HTTPS reverse proxy verified (`HTTP -> HTTPS` redirect + HSTS).
- [ ] Guest access test confirms all `av_rental.api.*` routes return 401/403.
- [ ] Role isolation smoke test executed for `Warehouse Technician`, `Service Technician`, `Sales User`, and `Rental Manager`.
- [ ] Automated daily encrypted backups + off-site copy tested via full restore.
- [ ] Dispatch compliance gate (`block_dispatch_on_compliance_fail`) tested with an expired COI, overweight truck, and failed PAT inspection.
- [ ] All `TODO — Justification needed` prompts in [project-development-log.md](./project-development-log.md) reviewed by project owner.
