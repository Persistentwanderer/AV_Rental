# Feature gap analysis: competitor rental-house software

This note compares the ERPNext / Frappe `av_rental` app on the `erpnext` branch with Rentman and ten other rental-house products. It lists features the app can or should implement, and it uses Irish rental-house websites as a second source for catalogue and customer-facing gaps.

Prepared 31 December 2026 in British English. The original research is retained below with a follow-up on the PAT inspection list. The companion table is [feature-gap-analysis.csv](./feature-gap-analysis.csv).

## How to read this

| Status | Meaning |
| --- | --- |
| **Implemented** | The hire workflow exists in `apps/av_rental` and is wired into Desk, reports or the website. |
| **Partial** | An engine, DocType or draft ERPNext bridge exists, but a competitor-grade workflow is incomplete, demo-only, or still waiting on hardware, payments or e-invoice delivery. |
| **Missing** | No matching DocType, hook or report. |
| **Provided by stock ERPNext** | ERPNext or Frappe already covers the need; configuration or a Desk shortcut is enough. |

| Priority | Meaning |
| --- | --- |
| **Must have** | Blocks ordinary Irish AV / lighting / film dry-hire, customer trust, or near-term VAT practice. |
| **Should have** | Competitors treat it as normal rental-house work; the house will feel the gap within a season. |
| **Nice to have** | Useful later, or only for a larger multi-depot operation. |
| **Skip** | Out of scope for this dry-hire desk (marketplace, lockers, telematics, rent-to-buy). |
| **Already covered** | Implemented, or stock ERPNext with no further rental work required. |

Effort is **S** (days of focused app work), **M** (a DocType plus Desk and tests), or **L** (provider integration, hardware, or a customer portal).

The earlier [Rentman parity checklist](./rentman-parity-todo.md) marks all 259 Rentman rows as covered. That checklist is a coverage map, not an operational certificate. The [safety backlog](./safety-todo.md) tracks hardware, payment-sandbox and historical-data checks alongside hosted CI results. This analysis therefore marks several “covered” Rentman items as **Partial** where a competitor workflow is only half-present (for example RFID lookup without a reader, e-invoice validation without Peppol send, or a signed-in RFQ form without a public catalogue).

Open pull request [#4](https://github.com/Persistentwanderer/AV_Rental/pull/4) (`cursor/expand-gear-catalogue-cbcb`) expands the gear catalogue, adds `Gear Product Set Content` and `Gear Product Spare Part`, and atomises combination SKUs. Those items are treated as **in progress**, not as finished `erpnext` behaviour.

Freelance crew marketplaces are out of scope. Internal staff roles, shifts and warehouse users are in scope.

## Sources

Competitor packages:

- Rentman rental-house specification: 259 live-verified features, nine modules, `feature-matrix.csv`.
- Competitor package: Current RMS, Flex, HireHop, Booqable, EasyJob, RentalPoint, Locasyst, Point of Rental, IntelliEvent, Goodshuffle Pro, plus a 47-row comparison matrix.

Irish rental-house websites used for catalogue and customer-journey gaps (checked 31 December 2026):

| House | What the site shows |
| --- | --- |
| [Film Equipment Hire Ireland](https://filmequipmenthire.com/) | Public catalogue, dated rental list, kit-list upload, collection or delivery, FEH FLEX weekly packages, airport handover. |
| [Cine Electric](https://cine-electric.ie/film-tv-lighting/) | Film lighting departments: HMI, tungsten, Kino Flo, LED kits, metalwork, stands, filters. |
| [BUMPER](https://www.bumper.ie/production-solutions) | Dry hire of grip, generators, power, DMX, truss; PAT and repair as services; rent-to-buy. |
| [Soundworks](https://soundworks.ie/hire/) | Event catalogue with prices ex VAT, delivery and collection, follow spots, uplighters, snow and haze. |
| [AV Hire / AV Star Systems](https://www.avhire.ie/products) | Broad AV catalogue: 16A/32A power, LED-wall frames, conference AV, lighting. |
| [Cue One](https://www.cueone.ie/hire) | Galway dry hire of lighting, AV, staging and power. |
| [AVL Ireland](https://avl.ie/concert-production/) | Concert LED and lighting, dry hire or full service, in-house repair. |

Ireland VAT modernisation: [Revenue Peppol page](https://www.revenue.ie/en/corporate/consultations-and-submissions/modernising-vat/einvoicing/peppol/index.aspx) and the 21 October 2026 paper *VAT Modernisation: Implementation of eInvoicing in Ireland*. Finance Bill (No. 2) 2026 is the legislative vehicle and remains subject to enactment. Phase One mandatory issue is 1 November 2028 for VAT-registered large corporates; **all** Irish businesses must be able to **receive** e-invoices from that date. Phase Two (1 November 2029) extends domestic issue to VAT-registered businesses in intra-EU trade. Phase Three (1 July 2030) is ViDA cross-border EU B2B.

## What this app already does

`av_rental` sits on ERPNext v16. ERPNext keeps Customer, Item, Serial No, Warehouse, Quotation, Sales Invoice, Purchase Order and Stock Entry. The hire-specific model is nested gear lists plus append-only `Rental Event` rows.

Already strong, relative to the competitor set:

- Nested planning (`Rental Project`, `Gear List` tree, `Rental Line`) with prep and turnaround buffers.
- Pencil holds (`Rental Hold`) with expiry, challenge and conversion.
- Availability sweep-line, shortage reasons and resolve actions.
- Custody: issue, partial return, extend, damage, missing, found; serial, seal, inspection and QC gates.
- Kits, companions, substitutes, barcodes/QR, packing list and Day Board.
- Sub-hire orders, partner houses, draft purchase orders.
- Factor-group pricing, discount groups, invoice moments, draft invoices, online quote signing.
- PAT / safety inspection fields, quarantine tickets, lost-gear billing.
- Reports: availability, utilization, cashflow, missing/overdue, revenue, sub-hire, repair history.
- Self-hosted Compose stack, EN/FR/ES/DE UI, Frappe API and webhook recipes.
- Local Peppol BIS 3.0, Factur-X and UBL **validation** on Sales Invoice preview.

Stock ERPNext already supplies Customer/Contact, Asset depreciation, Stock Reconciliation, credit notes, Payment Entry, Task, 2FA/SSO, Data Import and the general ledger.

## Counts

143 de-duplicated features.

| Status | Count |
| --- | ---: |
| Implemented | 51 |
| Partial | 52 |
| Missing | 32 |
| Provided by stock ERPNext | 8 |
| **Total** | **143** |

| Priority | Count |
| --- | ---: |
| Already covered | 57 |
| Must have | 14 |
| Should have | 46 |
| Nice to have | 21 |
| Skip | 5 |
| **Total** | **143** |

“Already covered” is 51 Implemented plus 6 of the 8 ERPNext-provided rows. Two ERPNext-provided rows (asset depreciation, internal tasks) are **Should have** because they still need configuration or a Desk shortcut.

## Original 15 priorities and progress

These were the original Must-have rows, in the order a small Irish dry-hire desk would feel them.

1. **Guest catalogue browse** — Irish rental websites are public; `/rental_request` currently redirects guests to login.
2. **Customer webshop or online catalogue** — published SKUs, photos, daily rates, dated list.
3. **Incoming rental requests without a staff-created account first** — keep staff review and a non-blocking 2nd Hold.
4. **Customer COI upload** — productions send insurance PDFs; staff should not retype policy numbers.
5. **Job-level PAT inspection list** is available in Project Documents.
6. **Irish VAT invoice content** — VAT number, euro, 23% default (and 13.5% / 9% where they apply).
7. **Irish VAT rates on structured invoices** — do not reuse the German 7%/19% XRechnung exporter.
8. **Structured e-invoice validation kept current** — Peppol BIS / EN 16931 already preview; extend to Irish profiles, credit notes and mixed rates.
9. **Sage and AccountsIQ export** — common Irish SME ledgers; Xero/QuickBooks files already exist as review-only downloads.
10. **Security deposit and card pre-authorisation** — finish provider sandbox evidence (safety S12).
11. **Payment capture, payment links and reminders** — deposit invoices customers can actually pay.
12. **Customer online payment** — same payment work, on the portal.
13. **Barcode scanning hardware acceptance** — software path exists; live jobs need a real scanner.
14. **Global check-in across active jobs** — unsorted festival returns.
15. **Combination default contents** — land PR #4 so a lens set reserves each prime.

## Gap detail by domain

Implementation notes assume ERPNext stays upstream. Prefer new DocTypes, `hooks.py` schedulers, Script Reports and draft ERPNext documents. Do not post stock or invoices automatically.

### Projects and planning

**Partial — incoming rental requests.** Competitors: Rentman, HireHop, RentalPoint, Locasyst, Booqable, Goodshuffle Pro. FEH lets a customer pick dates and build a list before anyone confirms stock. The app has `Rental Request` and `/rental_request`, but the page requires login. **Must have, M.** Keep `Create 2nd Hold`. Add a guest or magic-link submit that creates a Website User or a tokenised request.

**Partial — kit-list upload.** Staff can import SKU and quantity onto an empty draft (`p2-workflows.md`). FEH also accepts PDF, spreadsheet, Word or a photographed list. **Should have, M.** Reuse the existing parser on `Rental Request`; treat image OCR as a later Nice-to-have.

**Partial — job-to-job transfer.** Day Board already detects tight cross-dock windows (`warehouse.detect_cross_docking_windows`). Flex and RentalPoint scan kit from one live job onto another. **Should have, L.** One custody batch: Partial Return on job A, Issue on job B, same serial, existing dispatch gates.

**Missing — volume and install-time totals.** Locasyst and EasyJob. **Should have, M.** Add `volume_m3` and `install_minutes` on Item / product reference; roll up on `Gear List`.

**Missing — priority reservation.** HireHop. **Nice to have, M.** A confirmed-job priority that pushes shortages onto lower-priority bookings.

**Missing — recurring projects.** EasyJob. **Nice to have, S.** Scheduler clones a template.

**Partial — minute-level availability.** HireHop, Goodshuffle Pro. **Nice to have, S.** Datetimes already exist; expose hour slots only for same-day collection.

### Inventory and equipment

**Partial — combination default contents.** Rentman, Flex, RentalPoint. `erpnext` has `Gear Product Assembly` and `Gear Kit`. PR #4 adds set contents. **Must have, M** after that PR lands: booking a combination must reserve component stock.

**Partial — spare parts.** HireHop, Flex, Point of Rental. PR #4 adds catalogue spare rows. Tickets still store a cost, not a spare issue. **Should have, M.** Link `Gear Product Spare Part` to `Gear Maintenance Ticket` and ERPNext stock.

**Partial — multi-warehouse transfers.** ERPNext Warehouse is real; the app creates a **draft** Stock Entry. Current RMS uses a transfer number, note and confirm step. **Should have, M.** Availability should treat in-transit stock as unavailable at the source and not yet available at the destination.

**Provided by stock ERPNext — depreciation.** HireHop, Point of Rental. **Should have, S.** Create Asset records for cameras and fixtures; use ERPNext depreciation schedules.

**Partial — photos.** 132 verified photos against 459 SKUs on `erpnext` (PR #4 grows the SKU count). Irish catalogues are photo-led. **Should have, M.** Finish genuine manufacturer photos only.

**Partial — RFID tags.** Lookup exists. **Nice to have, M** after barcode hardware is proven.

**Partial — rental and sales stock.** ERPNext can sell; the app is dry-hire first. **Nice to have, S.**

**Provided by stock ERPNext — guided import.** **Should have, S.** Publish a rental import template: SKU, serial, warehouse, PAT due.

**Missing — barcode info pages.** EasyJob. **Nice to have, S.** Authenticated page from a scan: handling notes and PAT status.

**Partial — permanent containers.** Case / Rack lists and list barcodes exist; scanning the case does not yet issue every packed serial. Current RMS, HireHop, Flex, EasyJob, RentalPoint. **Should have, M.**

### Warehouse and tracking

**Partial — barcode scanning.** Software dialog, camera and HID wedge exist. Safety S01/S02/S05 still need a physical scanner. **Must have, S.**

**Partial — mobile warehouse.** Desk mobile scanner, not a native app. **Should have, M.** A PWA around the existing dialog is enough.

**Missing — global check-in.** Current RMS Global check-in, HireHop Scan All In. **Must have, M.** Resolve an outstanding serial across visible projects, then call the existing return gate.

**Missing — offline scanning.** Point of Rental One. **Nice to have, L.** Queue batches and replay with the existing request UUID.

**Partial — driver handover.** Handoff sign-off, pickup pass and drop-off receipt exist. EasyJob, RentalPoint, HireHop add photos and a driver worksheet. **Should have, M.**

**Partial — pickup pass.** `Rental Pickup Pass` exists. **Should have, S.** Show it to the collecting customer.

**Missing — 3D / running-metre load.** EasyJob. **Nice to have, L.** Start with case dimensions.

**Missing — smart lockers.** Point of Rental UnlockIt. **Skip.**

RFID scanning remains **Partial / Nice to have**. Simultaneous scanning, Day Board, seals, QC, extra kit and alternate-warehouse returns are **Implemented**.

### Shortages and subrentals

Shortage detection, resolution and external sub-hire are **Implemented**.

**Partial — purchase orders.** Draft PO from `Sub Hire Order`. HireHop adds authorise, send and expected arrival. **Should have, S.**

**Missing — multi-supplier RFQ.** Locasyst, IntelliEvent, EasyJob. **Should have, M.** New `Sub Hire RFQ` with partner quotes; convert the winner to `Sub Hire Order`.

**Partial — subs in/out board.** Day Board transports and Subrental Analytics exist. **Should have, S.** Inbound/outbound partner cards with one-click receive.

**Partial — internal depot hire.** Draft transfer only. **Should have, M.**

**Missing — public marketplace.** Flex, HireHop, EasyJob. **Skip.** Keep the private partner directory.

### Quoting, invoicing and financials

Quotes, online signing, factor groups, discounts, invoice moments, waiver, COI gate, profitability and loss billing are **Implemented**. ERPNext remains the ledger.

**Partial — deposits and card auth.** Fields and `Rental Deposit Hold` exist; Stripe is simulated; S12 sandbox is open. **Must have, M.**

**Missing — payment capture and links.** Current RMS, Flex, HireHop, Booqable, RentalPoint, Point of Rental, Goodshuffle Pro. README states payment capture is outside the verified workflow. **Must have, L.** ERPNext Payment Request plus a PCI-compliant provider. Never store card numbers.

**Partial — e-invoice validation.** UBL 2.3, Factur-X EN 16931 XML and Peppol BIS 3.0 preview exist. PDF/A-3 and network delivery do not. Rentman, EasyJob and Locasyst go further on country profiles. **Must have, L** to finish an Irish send path; validation itself should stay.

**Partial — Irish VAT on structured invoices.** XRechnung export requires a German seller and 7% or 19%. Irish standard VAT is 23%. **Must have, M.** New IE Peppol profile in `invoice_exchange.py`.

**Partial — Peppol delivery and Revenue reporting.** `Invoice Delivery Update` stores manual status. **Should have, L.** After the IE profile validates, connect a Peppol Access Point. Phase One issue duty is aimed at large corporates in November 2028; receive-capability applies to all businesses then.

**Missing — receive supplier e-invoices.** Locasyst. **Should have, M.** Required for all Irish businesses from 1 November 2028.

**Partial — Xero / QuickBooks / Exact.** Review-only files; Xero dates are US format. **Should have, S** if the accountant is not on ERPNext.

**Missing — Sage and AccountsIQ.** Current RMS, HireHop, Point of Rental. **Must have, M** for Irish accountants who are not on Xero.

**Provided by stock ERPNext — credit notes.** **Should have, S.** Draft a credit note when a billed loss is later Found.

**Partial — credit limit.** Gate exists. **Should have, S.** Show ERPNext credit limit on the project.

**Partial — multi-currency.** **Nice to have, M.** UK co-productions.

**Missing — batch invoicing.** HireHop, Locasyst. **Should have, S.** Loop `pending_invoice_queue`.

**Missing — recurring invoices.** HireHop. **Nice to have, S.** ERPNext Auto Repeat.

**Missing — hide accessories on the quote.** Goodshuffle Pro. **Nice to have, S.**

**Partial — freight.** Routing estimates exist. Soundworks quotes delivery separately. **Should have, S.**

**Missing — FEH FLEX-style weekly packages.** **Nice to have, M.**

### Maintenance, repairs and inspections

Repair tickets, PAT fields, quarantine and lost-gear billing are **Implemented**. Irish productions expect PAT-tested electrical kit.

**Implemented for outstanding issues.** On a saved Rental Project, open **Project Documents → PAT inspection list → Open** and choose **Print**. The report uses the current Rental Unit record for each issued serial and its effective return date. Returned items, planned lines and consumables are excluded. Check exceptions such as bulk stock, missing records and expiry during hire against the original test documents. The list supplies no new certification or historical test archive.

**Partial — LOLER / rigging.** Current RMS and HireHop store inspector, certificate and SWL. Inspection types today: PAT, lens, drone, pressure vessel, general QC. **Should have, S.**

**Missing — PATGuard / Seaward CSV import.** Current RMS, HireHop. **Should have, M.**

**Partial — stocktaking.** ERPNext Stock Reconciliation ignores on-hire and sealed cases. **Should have, M.** Scan session that drafts reconciliation.

**Missing — hours-based maintenance.** Flex, EasyJob, HireHop, IntelliEvent. **Nice to have, M.**

**Missing — consume spare parts.** **Should have, M** after PR #4.

**Partial — planned downtime.** **Should have, S.** Dated service hold.

### Contacts, CRM and communication

Customer records are **Provided by stock ERPNext**.

**Partial — email history on the job.** **Should have, M.** Link Frappe Communication to `Rental Project`.

**Partial — venues.** **Should have, S.** Reusable Venue DocType.

**Missing — customer COI upload.** **Must have, S.** Attach on the quote or request page; staff still confirm cover versus replacement value.

**Provided by stock ERPNext — pipeline CRM.** **Nice to have, S.**

**Missing — Mailchimp.** **Skip.**

### Vehicles, tasks and internal staff

Vehicles, roles and personal schedules are **Implemented**. Self-hosting already avoids per-seat warehouse licences.

**Provided by stock ERPNext — tasks.** **Should have, S.** Project shortcut to ERPNext Task.

**Partial — routes.** `routing.py` optimises sub-hire pickups. **Should have, M.** Extend to customer delivery and collection.

**Missing — telematics.** **Skip.**

**Missing — timesheets.** **Nice to have, M.** ERPNext Timesheet.

**Provided by stock ERPNext — 2FA / SSO.** **Should have, S.** Enable before live customer data.

### Statistics, integrations and configuration

The report suite, utilization, audit trail, self-hosting and localisation are **Implemented**. Webhooks are documented.

**Partial — public API.** Frappe REST exists. **Should have, S.** A short rental API note.

**Partial — WooCommerce / website sync.** Published products feed the signed-in request form. **Should have, M.**

**Missing — iCal.** **Nice to have, S.**

**Partial — local AI.** **Nice to have, S.** Keep Ollama opt-in.

### Webshop and customer portal

**Partial — catalogue.** Publish flags exist; the request page is signed-in. **Must have, M.**

**Missing — guest browse.** **Must have, S.**

**Missing — live availability on the catalogue.** Booqable, RentalPoint, Point of Rental, HireHop. **Should have, L.** Show availability; staff still confirm before a 1st Hold.

**Implemented — embeddable RFQ iframe.**

**Partial — customer portal.** Quote page only. **Should have, M.** Quotes, contract, PAT pack, invoice PDF.

**Missing — customer online payment.** **Must have, L.**

### Ireland and EU compliance

**Partial — Irish VAT invoice content.** **Must have, S.** Company tax ID, euro, 23% default.

**Implemented — PAT as a hire condition.** Add the job pack above.

**Partial — UK / NI carnet and VAT.** Carnet manifest exists. **Should have, M.** Customs checklist on the project.

## Catalogue gaps from rental-house websites

These are hire items and services Irish houses advertise, compared with [gear-catalog-reference.md](./gear-catalog-reference.md) on `erpnext` (459 SKUs). PR #4 grows that catalogue; re-check after it merges.

| Gap | Website evidence | App today | Priority |
| --- | --- | --- | --- |
| Tungsten fixture bodies | Cine Electric lists tungsten lighting, not only lamps | Lamps exist; few fixture bodies | Should have |
| Follow spots, uplighters, battery practicals | Soundworks, AV Star Systems | Cinema/touring LED and movers | Should have |
| LED walls, processors, ground support | AVL, AV Hire | Projectors and monitors; no LED tiles | Should have |
| Truss, staging, pipe and drape | BUMPER, Cue One, Soundworks | Stands and clamps; no truss/drape SKUs | Should have |
| 16A/32A site power and adapters | AV Hire, BUMPER | LEX distro and Socapex; thin 16A loom range | Should have |
| Metalwork (gaffer clamps, turtle bases) | Cine Electric | Some clamps and C-stands | Should have |
| Snow, bubble, low fog, UV | Soundworks | Haze, fog, fans | Nice to have |
| Profoto / studio flash | FEH | None | Nice to have |
| Conference TVs and projection packages | Soundworks, AV Hire | High-end monitors and laser projectors | Nice to have |
| Billable PAT and workshop services | BUMPER, AVL | Services child table; no seeded service Items | Should have |
| Collection versus nationwide delivery | FEH, Soundworks, AVL | Venue address; no fulfilment flag | Should have |
| Rent-to-buy | BUMPER | None | Skip |

Cinema cameras, lenses, HMI heads, SkyPanels, Astera, grip stands, generators and location audio are already represented. The website gap is the **working stock** around that hero kit: metalwork, distro, truss, event lighting and LED volume.

## Roadmap

Safety checks in [safety-todo.md](./safety-todo.md) stay in front of live use. Catalogue work in PR #4 can land in parallel.

### Phase 1 — MVP gaps (run a real Irish dry-hire week)

- Close barcode hardware acceptance.
- Land PR #4 set contents and spare-part rows; reserve combination components.
- Guest catalogue browse and dated rental request, staff-confirmed 2nd Hold.
- Customer COI upload.
- [x] Print a job PAT inspection list from outstanding issues.
- Irish VAT on print and Peppol preview (23% / 13.5% / 9%).
- Deposit sandbox evidence.
- Sage / AccountsIQ review-only export beside Xero.
- Seed missing working-stock SKUs: metalwork, 16A looms, a small truss/drape set.

### Phase 2 — warehouse, money and portal

- Global check-in across jobs.
- Sealed-case scan.
- In-transit warehouse transfers.
- Multi-supplier sub-hire RFQ and subs in/out board.
- Payment links, reminders and portal invoice PDFs.
- Batch draft invoicing.
- PAT tester CSV import and LOLER fields.
- Scan stocktake that understands on-hire kit.
- Delivery versus collection on the request; customer delivery routes.
- Driver handover photos.
- Enable 2FA.

### Phase 3 — compliance depth and scale

- Peppol Access Point send and inbound e-invoice receive (prepare before November 2028 receive-capability).
- Credit-note and mixed-rate e-invoice profiles.
- Job-to-job scanned transfer.
- Hours-based maintenance and spare-part consumption.
- PWA warehouse client; optional offline queue.
- LED wall / processor kits if the house stocks them.
- Multi-currency price lists for UK work.
- iCal feeds.

Skip unless the business changes shape: public sub-hire marketplace, smart lockers, telematics, rent-to-buy, Mailchimp.

## Implementation notes for ERPNext / Frappe

- New customer pages stay in `www/` with the same permission rules as `online_quote.py`. Guest browse can be public; writes stay authenticated or tokenised.
- Payments: ERPNext Payment Request and Payment Entry. Provider webhooks update `Rental Deposit Hold`. No PAN, no automatic capture without a sandbox record.
- E-invoicing: extend `invoice_exchange.py` and `invoice_validator.py`. Keep validation local. Delivery stays a separate Access Point step, logged on `Invoice Delivery Update`.
- Warehouse: reuse `commit_scan_batch` and `dispatch.validate_movement`. New modes (global check-in, case scan, job-to-job) must remain atomic and retry-safe.
- Maintenance: extend `Rental Unit` inspection types; Print Format for the PAT pack; Data Import or a small CSV parser for PATGuard/Seaward.
- Accounting exports: add Sage and AccountsIQ beside `quickbooks` / `xero` / `exact` in `invoice_exchange.accounting_file`. Review-only files, as today.
- Catalogue: add SKUs through `catalog_products*.py` after PR #4, with verified MPNs and genuine photos only.

## Relationship to existing docs

- [rentman-parity-todo.md](./rentman-parity-todo.md) remains the 259-row Rentman map.
- [rental-software-feature-roadmap.md](./rental-software-feature-roadmap.md) is an older mixed-branch benchmark; some rows still cite the abandoned Go app.
- [safety-todo.md](./safety-todo.md) is the operational gate.
- This file is the competitor-union gap list for planning the next `erpnext` work.
