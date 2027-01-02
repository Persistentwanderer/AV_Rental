# Safety & Security Testing Protocol

Thorough verification protocol covering security, data integrity, and physical/operational safety for `AV_Rental` (ERPNext + Frappe custom app).

## Quick Automated Run

```bash
# Run full security, compliance, utilization, domain, metadata, syntax & hygiene checks
./scripts/verify-security.sh

# Pure domain & feature unit test suite only
./scripts/verify-domain.sh
```

The commands above run offline. The [CI workflow](../.github/workflows/domain-tests.yml) also runs a fresh ERPNext site. Use a disposable checkout with no local `.env` and an unused Compose project. Keep the two committing tests last and discard the stack afterwards. Never run these tests on an operational site.

```bash
set -eo pipefail
export COMPOSE_PROJECT_NAME=av-rental-acceptance
export SITE_NAME=safety.localhost FRAPPE_SITE_NAME_HEADER=safety.localhost
docker compose up -d --build frontend
./scripts/create-site.sh
docker compose exec -T backend bench --site safety.localhost migrate
./scripts/run-demo.sh
./scripts/run-demo.sh
docker compose exec -T backend bench --site safety.localhost execute av_rental.site_checks.run
docker compose exec -T backend bench --site safety.localhost execute av_rental.acceptance_checks.run
docker compose exec -T backend bench --site safety.localhost execute av_rental.p1_checks.run
docker compose exec -T backend bench --site safety.localhost execute av_rental.p2_checks.run
docker compose exec -T backend bench --site safety.localhost execute av_rental.desk_checks.run
docker compose exec -T backend bench --site safety.localhost execute av_rental.site_checks.run_concurrently
python3 -m pip install playwright==1.60.0
python3 -m playwright install chromium
# Disposable fixture only. This replaces the test site's accounting mappings.
docker compose exec -T backend bench --site safety.localhost set-config -p av_invoice_exports "$(cat scripts/invoice-preview-fixture.json)"
docker compose exec -T backend bench --site safety.localhost execute av_rental.site_checks.browser_fixtures |
  python3 scripts/verify-browser.py http://safety.localhost:18080
```

The [site checks](../apps/av_rental/av_rental/site_checks.py), [acceptance suite](../apps/av_rental/av_rental/acceptance_checks.py), [P1 workflows](../apps/av_rental/av_rental/p1_checks.py), [P2 workflows](../apps/av_rental/av_rental/p2_checks.py) and [Desk workflows](../apps/av_rental/av_rental/desk_checks.py) roll back their fixtures. The concurrency check commits across independent database sessions. The browser fixture commits temporary logins and marks setup complete on this disposable site to reach Desk. Pipe its output directly into [Playwright](../scripts/verify-browser.py). The mixed scan deliberately receives a validation error. The retry test drops a successful HTTP response. Both tests must then succeed on a valid request.

For [invoice validation](p2-workflows.md#electronic-invoice-validation-143), the P2 suite checks permissions, changed and excluded invoices, reconciled values, endpoint schemes, malformed UBL, invalid Factur-X amounts and missing Peppol references. Chromium opens the standard invoice print preview, expands the Peppol failure, enters a buyer reference and verifies automatic and manual rechecks. The supplied seller mapping is synthetic and for the disposable site only.

After verifying the project name, remove only that disposable stack with `docker compose -p av-rental-acceptance down --volumes`. Track open release checks in the [safety backlog](safety-todo.md).

## Historical records

Run `bench --site <site> execute av_rental.reconciliation.review` after migration as Administrator or System Manager. Keep results within the rental house. This report only returns record IDs and possible invoice matches. It uses current serial tracking to flag older movements, so a SKU that later gained tracking may produce a review item for an earlier bulk issue.

- Compare incomplete serial events and unmatched ticket quantities with original scan logs and workshop records. The report uses the same repair clearance rules as availability, including legacy tickets with an unchecked quarantine flag. A bulk ticket can legitimately have no serial. Confirm it represents distinct stock before adjusting availability.
- For a signed project without archived terms, retrieve the original signed document. Do not infer accepted terms from the current quote.
- Compare unlinked invoice candidates with the ledger, customer, company, currency, milestones and net amounts. The review recognizes older rental descriptions and project codes in parentheses. Edited descriptions may require a separate ledger search. Resolve uncertain matches before billing again.

---

## Domain 1: Authentication, RBAC & Broken Access Control (OWASP A01)

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| SEC-01 | Verify role checks on whitelisted methods, including all nine calls in [S08](safety-todo.md#s08). | Automated guard-name check + _Live Site_ | Permitted non-admin roles succeed. Other roles receive a controlled denial. |
| SEC-02 | `ignore_permissions=True` is forbidden outside admin/scheduler/catalog-seed/backfill/atomize helpers. | Automated (`test_security.py`) | Zero `ignore_permissions=True` in user-facing rental, hold, damage, or finance mutations. |
| SEC-03 | `Warehouse Technician` and `Service Technician` cannot delete `Rental Project` or `Rental Hold` and cannot read `project_cashflow_rows`. | Automated (`ROLE_MATRIX`) + _Live Site_ | HTTP 403 / `PermissionError` returned for unauthorized role calls. |
| SEC-04 | Unauthenticated (Guest) requests to all `av_rental.api.*` methods return HTTP 401/403. | _Live Site_ | No `api.py` method uses `allow_guest=True`. Guest access is limited to `customer_intake.get_intake_challenge`, `get_intake_form`, `submit_customer_intake` and `submit_job_enquiry`, which may only create or complete intake records. |
| SEC-05 | Cross-project / sibling-list isolation: calling `issue_lines` or `partial_return` with `gear_list=Truck A` and a `rental_line` from `Truck B` fails cleanly. | Automated (`test_domain.py`) + _Live Site_ | Raises validation error; Truck B unchanged. |

## Domain 2: Audit-Trail Immutability & Tamper Resistance

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| AUD-01 | No role (including `System Manager` and `Rental Manager`) has `write`, `delete`, `cancel`, or `amend` permission on `Rental Event`. | Automated (`test_metadata.py`, `test_security.py`) | All disallowed permission flags absent or `0`. |
| AUD-02 | Controller `RentalEvent` blocks updates (`before_save`, `on_update`) and deletes (`on_trash`). | Automated (source check) + _Live Site_ | Initial insert succeeds. Saving or deleting an existing event raises an exception. |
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
| BIZ-03 | Verify expiry at mutation time with the scheduler paused ([S11](safety-todo.md#s11)). Check `expires_in_hours` in `(0, 8760]` and `challenge_hours` in `(0, 720]`. | Pure rules + _Live Site_ | Reject expired and released holds. Retrying conversion of an already converted hold returns the same project. |
| BIZ-04 | Cyclic `Gear List` parent hierarchies (`A -> B -> A`) are detected and rejected. | Automated (`test_domain.py`, `test_security.py`) | Raises `DomainError`. |
| BIZ-05 | Sub-components (`CMP-<SKU>-<ROLE>`) always have `is_sales_item=0` and `av_is_internal_component=1` so they cannot be billed separately. | Automated (`test_assemblies.py`) | Confirmed on generated payloads. |
| BIZ-06 | Check `damage_waiver_pct` in `[0, 100]` and reconcile full and partial draft invoices ([S14](safety-todo.md#s14)). | Pure rules + _Live Site_ | Charge the waiver once and reconcile the remaining balance. |

## Domain 6: Physical & Operational Safety Gates

| ID | Check | Automated / Live | Pass Criterion |
| --- | --- | --- | --- |
| SAF-01 | Check overweight trucks and cases, including missing weights ([S06](safety-todo.md#s06)). | Pure rules + _Live Site_ | Overweight loads block and show a Desk warning. Unknown weights remain visible. |
| SAF-02 | Check the selected unit’s inspection and bench QC outcomes ([S02](safety-todo.md#s02), [S03](safety-todo.md#s03)). | Pure rules + _Live Site_ | Failed and overdue inspections block dispatch. A failed unit stays quarantined across edits and drops out of availability exactly once. |
| SAF-03 | Expired, missing (without waiver), or underinsured COI fails compliance when `replacement_at_risk > 0`. | Automated (`test_compliance.py`) | `blocking=True` with accurate shortfall. |
| SAF-04 | Exercise list, line, scan batch and direct event creation with the dispatch gate enabled ([S01](safety-todo.md#s01)). | _Live Site_ | Reject each blocked issue with no partial writes. Verify legitimate returns still work. |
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
2. **Simultaneous last-unit booking test:** Use two sessions to confirm competing requests. Verify one allocation and a visible conflict. Repeat for concurrent issue and return actions ([S05](safety-todo.md#s05)).
3. **Backup & restore drill:** Run `bench --site avrental.localhost backup --with-files`, restore into a disposable DB, and verify `./scripts/run-demo.sh` invariants and `Rental Event` count match 100%.

## Domain 9: Supply-Chain & Static Analysis Hygiene

1. **Syntax and script safety** — Run `./scripts/verify-security.sh`. It checks each shell script individually.
2. **Dependency pinning:** `compose.yaml` pins `frappe/erpnext:v16.54.0`, `mariadb:11.8`, and `redis:8.6-alpine` (no floating `:latest` tags).
3. **Recommended CI additions (optional):** `pip-audit`, `bandit -r apps/av_rental`, `trivy image` against the built ERPNext image, and `gitleaks detect`.

## Domain 10: Pre-Production Go / No-Go Sign-Off Checklist

- [ ] Attach staging results for the [P0 safety tasks](safety-todo.md) affecting the workflows in use. Record revision, roles, test data, expected outcome and actual persisted state.
- [ ] `./scripts/verify-security.sh` exits `0` with 0 failures.
- [ ] All `.env` secrets rotated away from `change-me` placeholders.
- [ ] TLS/HTTPS reverse proxy verified (`HTTP -> HTTPS` redirect + HSTS).
- [ ] Guest access test confirms all `av_rental.api.*` routes return 401/403.
- [ ] Role isolation smoke test executed for `Warehouse Technician`, `Service Technician`, `Sales User`, and `Rental Manager`.
- [ ] Automated daily encrypted backups + off-site copy tested via full restore.
- [ ] Dispatch compliance gate (`block_dispatch_on_compliance_fail`) tested with an expired COI, overweight truck, and failed PAT inspection.
- [ ] All `TODO — Justification needed` prompts in [project-development-log.md](./project-development-log.md) reviewed by project owner.
