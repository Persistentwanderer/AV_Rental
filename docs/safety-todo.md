# ERPNext safety review and repair backlog

Reviewed `erpnext` at `3d8b37e`. **Keep the affected workflows in demo use until their checks pass.** The changes below cover all 15 P0 areas. Open acceptance checks still block release of the affected workflows.

## Scope and design decisions

- **Keep the event model.** A line records the original plan. Events record custody and incidents. A return changes the outstanding quantity, while damage records a separate incident. Keep subtree actions local to the selected truck. A shared serial or stock constraint can reject an action without rewriting a sibling.
- **Keep ERPNext in charge of stock and accounting.** Distinguish reservations, actual custody, and posted stock movements. A warehouse card, a workshop preset, and a draft Stock Entry each describe different things. Draft invoices still need human review.
- **Check the integration as well as the rules.** Pure Python is useful for deterministic calculations. The Frappe controller must enforce invariants for every supported write path. Desk, reports and scanners should agree on the result.
- **Limit claims to this branch.** Crew records, route estimates, RFID tag lookup and authenticated quotes exist here. The standalone Go implementation, vendor hardware, a public portal, payment capture and autonomous invoicing are outside this review. A feature mapped to ERPNext Core still needs a site test for the intended role.

## How to use this list

P0 items block operational use of the affected workflows. P1 items should be resolved before relying on the corresponding integration. These are review priorities. The [feature checklist](rentman-parity-todo.md) counts each original feature once, even when several share one repair. Close an item with a regression test and, where it crosses Frappe, a disposable-site result recording the revision, role, inputs and persisted outcome. Keep the [deployment checks](security-and-safety-testing-protocol.md) separate.

### Verification on the working tree based on `3d8b37e`

- [Offline regressions](../apps/av_rental/tests/test_safety.py) passed as part of 104 tests. The translation, Python, shell, changed JavaScript and Compose checks passed locally.
- [Disposable site checks](../apps/av_rental/av_rental/site_checks.py) ran on ERPNext v16.54.0 with MariaDB. A clean install, migration and two runs of the two-truck demo passed. Later schema changes were migrated and retested on the disposable stack. The main and [acceptance](../apps/av_rental/av_rental/acceptance_checks.py) suites check writes before rolling back fixtures. The concurrency and [Chromium](../scripts/verify-browser.py) suites commit on `safety.localhost`. Use the [test protocol](security-and-safety-testing-protocol.md) for reproduction.
- The [P1 workflow suite](../apps/av_rental/av_rental/p1_checks.py) passed six rollback scenarios on the migrated local site, including a failed QC hold surviving a dated inspection pass and billing a loss without releasing custody. Chromium also exercised staff packing notes, persisted packing preferences, the signed-in RFQ form, inspection and product list actions and draft sub-hire and transfer actions. These checks do not replace the eight outstanding external checks.
- The [P2 site suite](../apps/av_rental/av_rental/p2_checks.py) passed seven scenarios on the migrated test stack. The browser exercised scanner presence, ZPL download, draft import, the equipment chart and selected CSV export. A generated ERPNext invoice passed the pinned German KoSIT profile. Physical devices, production data, provider integration and hosted CI still require the checks below.
- The [Desk workflow suite](../apps/av_rental/av_rental/desk_checks.py) passed four rollback scenarios on a separate local ERPNext v16.54.0 site. The Warehouse Technician could apply an approved swap, issue a tagged unit once and return it. The server rejected an unapproved substitute, a second issue and ambiguous RFID matches. Chromium verified mobile-sized reader input, bulk issue, Day Board return, project tabs, quote preview and QR display. All 107 offline tests passed. Reader inputs were simulated. The eight external checks remain open.
- [Invoice preview #143](p2-workflows.md#electronic-invoice-validation-143) passed the expanded eight-case P2 suite and Chromium on an isolated local site. The preview rejected a malformed UBL element, incorrect Factur-X and Peppol totals, and an unsupported Peppol endpoint scheme. Entering a missing buyer reference cleared the corresponding error. The 112 offline tests passed. No real invoice was sent. The eight external checks remain open.
- Checked boxes record the implemented change and evidence. Open boxes identify remaining release checks. The accounting and stock tests submitted documents only inside disposable transactions. No production data or live payment calls were used.

### Follow-up on the 11 acceptance checks

The clean Compose build passed installation, migration, both demo runs, five acceptance scenarios, the original site suite, concurrency checks and four Chromium flows locally. S04, S07 and S09 passed their remaining checks. The initial run left eight external checks. Hosted CI has since passed. The seven hardware, historical and provider checks still require external evidence. The local browser used Playwright 1.60 and the installed Chromium headless shell. The browser fixture provisioned temporary accounts and marked initial setup complete on the test site.

| Dependency | Outstanding verification |
| --- | --- |
| Warehouse hardware | S01, S02 and S05 need the actual device, scanner configuration and warehouse account. |
| Historical data | S10, S13 and S14 need original records. No existing AV Rental site or historical export was available locally. Run the [read-only review](security-and-safety-testing-protocol.md#historical-records) on a migrated copy before relying on imported data. |
| Payment provider | S12 needs provider sandbox evidence for the locally simulated state changes. |
| Hosted CI | S16 passed on the published revision. See the run below. |

## P0 · Dispatch, custody and workshop

<a id="s01"></a>

### S01 · Apply dispatch checks at the write boundary

- [x] Reject independent Rental Event inserts. All issue actions use the server gate and the event controller checks physical custody even with commercial checks disabled. The server records actor and time. The site rejected direct insertion and an overweight list, line and scan without writing events. Exact capacity passed and a return succeeded. A bad second serial rolled back the first movement and its seal change.
- [x] Chromium sent two barcodes and Enter keystrokes as Warehouse Technician. A retired unit blocked the mixed batch. Reissuing only the ready unit succeeded. Desk clears input on Enter and waits for pending lookups before enabling Commit.
- [ ] Repeat the mixed scan with the intended production warehouse role and scanner.
- **Pass when** list, line, scan batch and permitted direct inserts all reject a quarantined unit. With the gate enabled, each path also rejects overweight loads and failed commercial checks. A rejected batch leaves no events or status changes. A return remains possible. Verify valid issues still preserve Truck B and Show.

<a id="s02"></a>

### S02 · Match the physical unit and its seal (#055)

- [x] Validate individual serials, recorded custody, item, readiness, inspection and seal. ERPNext stock serials must be active at the origin. Bulk gear remains quantity-based. Tests reject a failed unit, missing seal, duplicate scan and repeat issue. A ready unit of the same SKU could leave while the failed unit remained blocked. A mismatched return closed custody, recorded a broken seal and quarantined the unit.
- [x] As Warehouse Technician, the server resolved ERPNext-only serials at two depots and rejected issued and wrong-depot stock. Each mixed batch rolled back, leaving the list Planned. The test submitted Material Receipts at both depots and a Material Issue for the unavailable unit.
- [ ] Repeat with a physical scanner and stock posted through ERPNext at both depots.
- **Pass when** one ready and one failed unit of the same SKU can be distinguished. Only the ready unit can leave. Duplicate, mismatched and already-out serials cannot increase issued quantity. A broken seal stops release. A mismatched return is received into quarantine with an incident, without losing the custody record.

<a id="s03"></a>

### S03 · Make bench QC authoritative and quarantine durable

- [x] Validate every checklist answer against the saved template, store its version and inspector and prevent direct record creation. Failed QC persisted across an unrelated edit and component replacement. With and without a linked ticket the site subtracted one unit. Resolving the ticket alone did not authorize dispatch. A passing recheck cleared the QC block. A simulated ticket failure rolled back both QC and unit state.
- **Pass when** missing, duplicate and unknown checklist rows cannot pass. A critical failure stays quarantined after an unrelated edit or component swap. With or without a ticket, availability drops by exactly one until an authorized recheck clears the hold. Test ticket creation failure and rollback. Do this before #164 or #169.

<a id="s04"></a>

### S04 · Restore Day Board returns (#080)

- [x] Match outstanding custody within the caller’s visible projects and request a line selection for ambiguous scans. A damaged serial returned to a different warehouse created a ticket and draft transfer. A second return failed. An invalid warehouse caused the earlier test transaction to roll back the return and seal change.
- [x] Chromium tested the Day Board as Warehouse Technician. The same SKU on two trucks prompted for a line with no default. The chooser showed truck names. Selecting Truck B changed its card to Returned while Truck A remained Issued.
- **Pass when** a valid scan returns exactly one unit. Test the same SKU on two trucks, an already returned serial, and a damaged return to another warehouse. The last case creates one return, one incident, a linked quarantine ticket and one draft transfer together. A failure leaves none of them committed.

<a id="s05"></a>

### S05 · Preserve baseline and event integrity

- [x] Lock original line identity before comment and consumable changes, check the original project for descendants and use locking reads for movements. Scanner requests with the same UUID and payload replay their event IDs. Concurrent issue and return each wrote exactly one event. The site rejected conversion to a comment or consumable and moving a parent with issued descendants to a different project.
- [x] A Chromium test sent keyboard-wedge input, discarded a successful HTTP response and clicked Commit again. The server replayed the same event ID.
- [ ] Repeat the lost-response scenario using a physical scanner.
- **Pass when** an issued reusable line cannot become a comment or consumable, and a parent cannot move descendants with events to another project. Two sessions issuing the final unit, or returning it twice, leave one valid movement. A retried batch returns its original result. A fresh legitimate partial movement still works.

<a id="s06"></a>

### S06 · Detect incomplete load data

- [x] Require positive capacity for Truck and Case / Rack lists. Flag unknown weights for capped loads and reject negative or nonfinite inputs. Tests include nested temporary gear and an ordinary uncapped department. A 10 kg load failed at 9 kg and passed at 10 kg with the project gate enabled.
- **Pass when** a capped truck with an unweighed item cannot show a verified safe load. Include nested cases, temporary items and warehouse additions. Check an exact-limit load, an overweight load, missing data and an ordinary uncapped department.

## P0 · Access and bookings

<a id="s07"></a>

### S07 · Apply the intended visibility rules to reports

- [x] Scope project details to permitted records while counting competing demand. Sales User saw the assigned timeline and was denied the demo timeline. Direct access and lists also respected assignments for projects, gear lists, lines and events. Availability Viewer had report permission and saw “Unavailable” without project labels. Rental Manager opened the board. Warehouse Technician, Service Technician and Stock User retain broader operational access.
- [x] The Desk CSV exporter respected project assignments even for an explicit list of selected records. A combined Sales User and Availability Viewer saw no project details. A manager saw both projects. All 12 linked DocTypes now share the project access rule. Hidden holds still reduced availability but were excluded from challenge details. An unassigned user could not ignore another user’s hold.
- **Pass when** an assigned user sees only authorized project details and a viewer sees quantities and plain “Unavailable” without names, hold labels, contact details or finance data. Verify with two projects under distinct owners and an authorized manager control. Record any intentionally broader warehouse access.

<a id="s08"></a>

### S08 · Repair nine role-check calls

- [x] Corrected the nine role checks in workshop settings, presets, stock, library search, routing, RMA analysis, RFID, QC and alerts. Each ran as Rental Manager and denied Availability Viewer. Offline checks enforce the helper signature.
- **Pass when** each method runs for a permitted non-Administrator and returns a controlled permission denial for a disallowed role. Add a call-signature check alongside the current guard-name check in `test_security.py`. Test QC and alerts before relying on the workshop flow.

<a id="s09"></a>

### S09 · Calculate supply and demand over the same time intervals (#021)

- [x] Sweep coincident bookings, holds and effective sub-hire supply. Scope partner stock to the receiving list’s depot, falling back to its project. The populated site timeline ran. The report, hold and timeline rules detected a shortage of one when supply ended at 10:00 and demand began at 10:00. Blocked and late deliveries have regression cases.
- [x] The report and timeline agreed at both depots on the spring and autumn Europe/London clock changes. The test compares local 00–06 and 06–12 slots with one time-limited supply at one depot.
- **Pass when** zero owned, one confirmed sub-hire from 08:00–10:00 and one booking from 10:00–12:00 show a shortage of one over 08:00–12:00. The local rule returned zero. Check blocked, late and other-depot supply. The report, hold check and timeline must agree for identical intervals.

<a id="s10"></a>

### S10 · Keep outstanding demand reserved

- [x] Reserve unissued committed quantities through the planned window. Release returns after turnaround and keep missing or overdue units unavailable until reconciliation. The two-of-eight regression reserves eight, then seven after one return and turnaround. Serialized quarantines are counted once.
- [x] The read-only review found one unnumbered ticket on a clean festival demo. It matches the single damaged WASH-AURA in the demo’s bulk fleet. There were no incomplete serial events before introducing test serials. An imported event with a missing serial and an unmatched ticket were both flagged in regression tests.
- [ ] Reconcile historical jobs with missing serials or unnumbered tickets before trusting imported stock totals.
- **Pass when** issuing two of eight still reserves eight, returning one releases only that unit after turnaround, and an unresolved missing unit remains unavailable beyond its due date. Do not double-count the same unit as both out and quarantined.

<a id="s11"></a>

### S11 · Recheck holds at the time of change

- [x] Recheck expiry under lock and reassess supply and conflicting demand before conversion, ignoring the converting hold. Expired extension and conversion failed without the scheduler. Retrying returned the original project. Two second holds competing for one available unit produced one confirmed allocation in separate transactions.
- **Pass when** a hold expiring at noon cannot be extended or converted at noon even with the hourly scheduler stopped. Two attempts on one hold produce one project. Competing requests for the last unit cannot silently produce two confirmed allocations. Keep a second hold non-blocking until resolved.

## P0 · Commercial records

<a id="s12"></a>

### S12 · Reconcile deposits and coverage at dispatch and extension

- [x] Use received funds and documented same-currency authorizations. The site accepted a current authorization and excluded expired, duplicate and dry-run records. A status label alone cannot meet a deposit and a refunded balance gives no credit. The site accepted coverage expiring on the planned return and blocked a later extension with the gate enabled.
- [x] A captured reference gave no additional credit beside received funds. Changing the project to Refunded blocked dispatch even with a recorded receipt. This test used local records.
- [ ] Reconcile captured, refunded, expired and duplicated provider references with a payment sandbox before enabling real authorizations.
- **Pass when** an unsupported Held label or refunded deposit cannot clear a required deposit. Test a valid documented hold, an expiry exactly at return and an extension beyond coverage. Show the uncovered period and require resolution under the configured policy.

<a id="s13"></a>

### S13 · Keep signed contracts tied to the accepted version (#120, #122, #239)

- [x] Require a logged-in designated signer, a valid token, explicit acceptance and the displayed revision. The site rejected an expired token, a replaced token, stale terms and a duplicate signature. The quote page content rendered with the correct revision, token and signature controls. A designated user without project write permission signed. A subsequent project edit left the archived contract unchanged.
- [x] A Website User followed the quote login redirect in Chromium, signed on the canvas, submitted acceptance and saw the saved signature digest after reload. Fixed handling of the checkbox value sent as text.
- [x] The clean demo contained no signed projects missing an archive. A simulated legacy signature appeared in the review and printing refused to reconstruct the terms.
- [ ] Review historical signatures without archived terms separately.
- **Pass when** a price change between display and signing requires fresh review. Later changes cannot alter a signed printout. Verify the intended customer can sign without broad project write access. Reject expired, superseded or duplicate submissions. Keep guest access disabled.

<a id="s14"></a>

### S14 · Reconcile every invoice with one project balance (#136, #138, #149)

- [x] Link new Sales Invoices to the project and reconcile legacy links, drafts and posted amounts. Block excess billing and unmapped charges. Include waiver, extension, missing and repair amounts. Two separate 200 drafts reduced the queue and final draft by 400 in the site test. Retrying a milestone returned the original invoice.
- [x] ERPNext posted and cancelled a taxed milestone invoice, then recreated it with a new ID and the correct queue balance. A full draft reconciled line discount, custom extension curve, missing gear and a waiver.
- [x] The clean demo contained no unlinked invoice candidates. A deliberately unlinked older partial was identified by its project reference. The review preserved its unlinked state.
- [ ] Reconcile older unlinked drafts manually.
- **Pass when** two separate drafts of 200 each against a project total of 1,000 leave 600 for the final draft. Retry, cancel and recreate a milestone and verify all links and queue balances. Test a waiver, missing item, uncoded equipment and an extension with a custom factor curve. Keep draft and posted amounts distinct.

## P0 · Warehouse transitions

<a id="s15"></a>

### S15 · Use one warehouse transition rule (#075)

- [x] Use configured transitions for both status APIs and form saves. Pending to Loaded was denied on all three paths. A custom Testing state survived reload and moving the card left custody Planned.
- **Pass when** a prohibited transition fails consistently from both actions and the form. A permitted custom transition persists after reload. Moving a card alone never issues or returns gear.

## P1 · Regression coverage

<a id="s16"></a>

### S16 · Exercise integration paths in CI

- [x] Added separate offline and disposable ERPNext jobs, including installation, migration, two demo runs, role checks, timeline, returns, invoice balances and independent database sessions. The shell check runs once per script.
- [x] The fresh local stack ran the same back-end cases and browser scenarios as the workflow. Socket.IO now authenticates against the internal ERPNext service. The browser test checks for connection errors.
- [x] [GitHub Actions run 53176168805](https://github.com/Persistentwanderer/AV_Rental/actions/runs/53176168805) passed on `042fd89`, whose files match the `7b0c0f5` merge into main. All 183 offline tests, the ERPNext install, migration, double demo, independent sessions and Chromium checks passed. The Warehouse Technician retried the same scan after a lost response and received the original event ID.
- [ ] Attach the separate staging evidence for S01, S02, S05, S10, S12, S13 and S14. The CI site uses generated records and simulated reader input.
- **Pass when** a broken API call fails CI even when its pure helper passes. Record test evidence by revision and keep staging-only checks visibly pending until performed.
