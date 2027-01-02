# Feature gap analysis: competitor rental-house software

This study compares the ERPNext / Frappe `av_rental` app with Rentman and ten other rental-house products. Irish rental-house websites provide a second benchmark for catalogue and customer workflows.

The original research is dated 31 December 2026. The implementation status below reflects `main` through PR #13 (commit `e2faaff`). The companion [feature matrix](./feature-gap-analysis.csv) uses the same baseline. Open PRs are described where they affect the next implementation steps.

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

PR [#4](https://github.com/Persistentwanderer/AV_Rental/pull/4) supplied the catalogue expansion, set contents and spare-part references. PR [#10](https://github.com/Persistentwanderer/AV_Rental/pull/10) integrated component reservations, and PR [#2](https://github.com/Persistentwanderer/AV_Rental/pull/2) brought the integrated ERPNext app into `main`.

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

The original study used the 21 October 2026 paper *VAT Modernisation: Implementation of eInvoicing in Ireland*. The research recorded a planned first phase for large-corporate issuance and broad receipt capability in November 2028, followed by wider issuance in November 2029 and cross-border EU B2B under ViDA in July 2030. Check the current timetable and scope when scheduling the integration. [Revenue’s Peppol guidance](https://www.revenue.ie/en/corporate/consultations-and-submissions/modernising-vat/einvoicing/peppol/index.aspx)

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

## Progress on main

| Change | Available on main | Remaining work |
| --- | --- | --- |
| [ERPNext integration and catalogue](https://github.com/Persistentwanderer/AV_Rental/pull/2) | Expanded catalogue, component reservations on configured kits, catalogue spare-part references and load planning. Public company intake and dated job enquiries are available when enabled. | Workshop spare-part consumption, gaps in working-stock coverage and guest submission of a dated catalogue list. |
| [PAT and prep checks](https://github.com/Persistentwanderer/AV_Rental/pull/11) | Printable PAT inspection list for outstanding issued serials and corrected prep-alert visibility across project assignments. | Tester CSV import and rigging inspection records. Original certificates remain separate from the printed list. |
| [Catalogue, fulfilment and ledger review](https://github.com/Persistentwanderer/AV_Rental/pull/12) | Opt-in public catalogue with daily rates, collection or delivery choice and address through to the project, and Sage 50 and AccountsIQ review CSVs. | Transport pricing and scheduling, customer delivery routes, and account-specific destination import checks. |
| [Customer documents and collection](https://github.com/Persistentwanderer/AV_Rental/pull/13) | Private COI PDFs with review and replacement, archived signed-quote print, and customer pickup appointments with a time-limited staff QR check. | Invoice PDFs and other job documents in the customer portal, online payment and driver handover photos. |

[PR #14](https://github.com/Persistentwanderer/AV_Rental/pull/14) is open. It adds manual comparison of supplier offers, split allocations to requested sub-hire orders, supplier movements on the Day Board and full-order receipt. Sending supplier requests, partial or disputed deliveries, and recording supplier handback still need separate workflows or staff action. The matrix counts only the behaviour on `main`.

## Counts

The matrix contains 143 distinct features.

| Status | Count |
| --- | ---: |
| Implemented | 58 |
| Partial | 49 |
| Missing | 28 |
| Provided by stock ERPNext | 8 |
| **Total** | **143** |

| Priority | Count |
| --- | ---: |
| Already covered | 64 |
| Must have | 9 |
| Should have | 44 |
| Nice to have | 21 |
| Skip | 5 |
| **Total** | **143** |

The nine remaining Must-have rows cover six workflows. Payment links and customer online payment share one implementation, and printed Irish invoices, structured VAT and e-invoice validation share an invoice workstream.

| Workflow | Remaining Must-have rows |
| --- | --- |
| Warehouse hardware | Barcode and QR hardware acceptance |
| Guest requests | Dated catalogue request without a staff-created account |
| Irish invoicing | Printed VAT invoice content, Irish VAT on structured invoices and maintained e-invoice validation |
| Deposits | Provider sandbox acceptance for deposit and card pre-authorisation |
| Returns | Global check-in across active jobs |
| Payments | Capture, payment links and reminders, and customer online payment |

## Gap detail by domain

Implementation notes assume ERPNext stays upstream. Prefer new DocTypes, `hooks.py` schedulers, Script Reports and draft ERPNext documents. Do not post stock or invoices automatically.

### Projects and planning

**Partial — incoming rental requests.** Competitors: Rentman, HireHop, RentalPoint, Locasyst, Booqable, Goodshuffle Pro. FEH lets a customer pick dates and build a list before anyone confirms stock. Public `/job_enquiry` accepts a dated brief when enabled. Guests can browse the catalogue, and choosing items and dates on `/rental_request` still requires sign-in. **Must have, M.** Link a tokenised catalogue request to staff review and the existing non-blocking `Create 2nd Hold` action.

**Partial — kit-list upload.** Staff can import SKU and quantity onto an empty draft (`p2-workflows.md`). FEH also accepts PDF, spreadsheet, Word or a photographed list. **Should have, M.** Reuse the existing parser on `Rental Request`; treat image OCR as a later Nice-to-have.

**Partial — job-to-job transfer.** Day Board already detects tight cross-dock windows (`warehouse.detect_cross_docking_windows`). Flex and RentalPoint scan kit from one live job onto another. **Should have, L.** One custody batch: Partial Return on job A, Issue on job B, same serial, existing dispatch gates.

**Missing — volume and install-time totals.** Locasyst and EasyJob. **Should have, M.** Add `volume_m3` and `install_minutes` on Item / product reference; roll up on `Gear List`.

**Missing — priority reservation.** HireHop. **Nice to have, M.** A confirmed-job priority that pushes shortages onto lower-priority bookings.

**Missing — recurring projects.** EasyJob. **Nice to have, S.** Scheduler clones a template.

**Partial — minute-level availability.** HireHop, Goodshuffle Pro. **Nice to have, S.** Datetimes already exist; expose hour slots only for same-day collection.

### Inventory and equipment

**Implemented — combination default contents.** Configured gear kits and set contents reserve component stock when booked. This covers the Rentman, Flex and RentalPoint comparison.

**Implemented — spare-part catalogue references.** `Gear Product Spare Part` records part references. Workshop consumption on a maintenance ticket remains a separate **Should-have** item.

**Partial — multi-warehouse transfers.** ERPNext Warehouse is real; the app creates a **draft** Stock Entry. Current RMS uses a transfer number, note and confirm step. **Should have, M.** Availability should treat in-transit stock as unavailable at the source and not yet available at the destination.

**Provided by stock ERPNext — depreciation.** HireHop, Point of Rental. **Should have, S.** Create Asset records for cameras and fixtures; use ERPNext depreciation schedules.

**Partial — photos.** The [photo inventory](./missing-product-photos-todo.md) records 325 verified manufacturer photos across 1,207 SKUs. **Should have, M.** Prioritise genuine photos for stocked and published products.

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

**Implemented — pickup pass.** Staff can share a booked appointment with the collecting customer and check its QR against the active window on the project. See [Customer documents and collection](./customer-intake.md#customer-documents-and-collection).

**Missing — 3D / running-metre load.** EasyJob. **Nice to have, L.** Start with case dimensions.

**Missing — smart lockers.** Point of Rental UnlockIt. **Skip.**

RFID scanning remains **Partial / Nice to have**. Simultaneous scanning, Day Board, seals, QC, extra kit and alternate-warehouse returns are **Implemented**.

### Shortages and subrentals

Shortage detection, resolution and external sub-hire are **Implemented**.

**Partial — purchase orders.** Draft PO from `Sub Hire Order`. HireHop adds authorise, send and expected arrival. **Should have, S.**

**Missing on main — multi-supplier RFQ.** Locasyst, IntelliEvent, EasyJob. **Should have, M.** Open PR #14 records and compares supplier offers and allocates quantities to one or more requested sub-hire orders. Supplier outreach remains manual.

**Partial — subs in/out board.** Day Board transports and Subrental Analytics exist. **Should have, S.** Open PR #14 adds inbound and outbound supplier cards and full-order receipt. Partial receipt remains a staff exception.

**Partial — internal depot hire.** Draft transfer only. **Should have, M.**

**Missing — public marketplace.** Flex, HireHop, EasyJob. **Skip.** Keep the private partner directory.

### Quoting, invoicing and financials

Quotes, online signing, factor groups, discounts, invoice moments, waiver, COI gate, profitability and loss billing are **Implemented**. ERPNext remains the ledger.

**Partial — deposits and card auth.** Fields and `Rental Deposit Hold` exist; Stripe is simulated; S12 sandbox is open. **Must have, M.**

**Missing — payment capture and links.** Current RMS, Flex, HireHop, Booqable, RentalPoint, Point of Rental, Goodshuffle Pro. README states payment capture is outside the verified workflow. **Must have, L.** ERPNext Payment Request plus a PCI-compliant provider. Never store card numbers.

**Partial — e-invoice validation.** Local UBL 2.3, Factur-X EN 16931 XML and Peppol BIS 3.0 checks exist. Rentman, EasyJob and Locasyst go further on country profiles. **Must have, L.** Keep those checks current and validate the Irish profile. PDF/A-3 packaging and network delivery are separate gaps.

**Partial — Irish VAT on structured invoices.** XRechnung export requires a German seller and 7% or 19%. Irish standard VAT is 23%. **Must have, M.** Validate Irish tax treatments, party identifiers and totals in the Peppol preview.

**Partial — Peppol delivery and Revenue reporting.** `Invoice Delivery Update` stores manual status. **Should have, L.** After the Irish profile validates, connect a Peppol Access Point and record delivery acknowledgements.

**Missing — receive supplier e-invoices.** Locasyst. **Should have, M.** Add inbound Peppol receipt and connect reviewed supplier documents to ERPNext Purchase Invoices.

**Partial — Xero / QuickBooks / Exact.** Review-only files; Xero dates are US format. **Should have, S** if the accountant is not on ERPNext.

**Implemented — Sage 50 and AccountsIQ review exports.** Configured CSV downloads cover Sage 50 audit-trail and AccountsIQ sales-batch layouts. Verify the destination import and mappings in the accountant’s sandbox. See [review files](./p2-workflows.md#sage-50-and-accountsiq-review-files).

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

**Missing — consume spare parts.** **Should have, M.** Link maintenance tickets to the existing catalogue spare-part reference and ERPNext stock.

**Partial — planned downtime.** **Should have, S.** Dated service hold.

### Contacts, CRM and communication

Customer records are **Provided by stock ERPNext**.

**Partial — email history on the job.** **Should have, M.** Link Frappe Communication to `Rental Project`.

**Partial — venues.** **Should have, S.** Reusable Venue DocType.

**Implemented — customer COI upload.** Customer intake accepts insurance files, and signed-in quote recipients can submit a private PDF for manager review or replacement. Staff still verify the policy and record cover on the project.

**Provided by stock ERPNext — pipeline CRM.** **Nice to have, S.**

**Missing — Mailchimp.** **Skip.**

### Vehicles, tasks and internal staff

Vehicles, roles and personal schedules are **Implemented**. Self-hosting already avoids per-seat warehouse licences.

**Provided by stock ERPNext — tasks.** **Should have, S.** Project shortcut to ERPNext Task.

**Partial — routes.** `routing.py` optimises sub-hire pickups. Requests capture collection or delivery and the delivery address. **Should have, M.** Extend route planning and driver worksheets to customer delivery and collection.

**Missing — telematics.** **Skip.**

**Missing — timesheets.** **Nice to have, M.** ERPNext Timesheet.

**Provided by stock ERPNext — 2FA / SSO.** **Should have, S.** Enable before live customer data.

### Statistics, integrations and configuration

The report suite, utilization, audit trail, self-hosting and localisation are **Implemented**. Webhooks are documented.

**Partial — public API.** Frappe REST exists. **Should have, S.** A short rental API note.

**Partial — WooCommerce / website sync.** Published products feed the request form and optional guest catalogue. **Should have, M.** External store synchronisation remains open.

**Missing — iCal.** **Nice to have, S.**

**Partial — local AI.** **Nice to have, S.** Keep Ollama opt-in.

### Webshop and customer portal

**Implemented — catalogue and guest browse.** Site managers can enable public search of published SKUs and approved daily rates. Customers still sign in to choose quantities and dates in the catalogue request.

**Missing — live availability on the catalogue.** Booqable, RentalPoint, Point of Rental, HireHop. **Should have, L.** Show availability; staff still confirm before a 1st Hold.

**Implemented — embeddable RFQ iframe.**

**Partial — customer portal.** The quote page includes signed-quote printing, insurance submission status and pickup appointments. **Should have, M.** Add invoice PDFs and customer access to the applicable PAT list and other job documents.

**Missing — customer online payment.** **Must have, L.**

### Ireland and EU compliance

**Partial — Irish VAT invoice content.** **Must have, S.** Company tax ID, euro, 23% default.

**Implemented — PAT as a hire condition.** Add the job pack above.

**Partial — UK / NI carnet and VAT.** Carnet manifest exists. **Should have, M.** Customs checklist on the project.

## Catalogue gaps from rental-house websites

These are hire items and services Irish houses advertise, compared with the expanded catalogue on `main`. See the [product reference](./gear-catalog-reference.md) and [photo inventory](./missing-product-photos-todo.md). The catalogue is a master reference. Audit the products the rental house actually stocks before publishing new categories.

| Gap | Website evidence | App today | Priority |
| --- | --- | --- | --- |
| Tungsten fixture bodies | Cine Electric lists tungsten lighting, not only lamps | Lamps exist; few fixture bodies | Should have |
| Follow spots, uplighters, battery practicals | Soundworks, AV Star Systems | Cinema and touring LED and movers are present; audit follow-spot, uplighter and battery-practical coverage | Should have |
| LED walls, processors, ground support | AVL, AV Hire | Some screen processors are present; add compatible tiles, ground support and bookable wall kits where stocked | Should have |
| Truss, staging, pipe and drape | BUMPER, Cue One, Soundworks | Prolyte and Global Truss lengths are present; staging decks and pipe-and-drape sets need coverage | Should have |
| 16A/32A site power and adapters | AV Hire, BUMPER | 16A/32A distro and a 16A location package are present; check extension, adapter, reel and loom coverage | Should have |
| Metalwork (gaffer clamps, turtle bases) | Cine Electric | Some clamps and C-stands | Should have |
| Snow, bubble, low fog, UV | Soundworks | Haze, fog, fans | Nice to have |
| Profoto / studio flash | FEH | None | Nice to have |
| Conference TVs and projection packages | Soundworks, AV Hire | High-end monitors and laser projectors | Nice to have |
| Billable PAT and workshop services | BUMPER, AVL | Services child table; no seeded service Items | Should have |
| Collection versus nationwide delivery | FEH, Soundworks, AVL | The request captures collection or delivery and the address; pricing, routes and scheduling remain open | Should have |
| Rent-to-buy | BUMPER | None | Skip |

Cinema cameras, lenses, HMI heads, SkyPanels, Astera, grip stands, generators and location audio are already represented. The website gap is the **working stock** around that hero kit: metalwork, distro, truss, event lighting and LED volume.

## Roadmap

Use the [operational acceptance checklist](./safety-todo.md) before live use. The phases below give the recommended order for the remaining work, with catalogue work and provider setup able to proceed in parallel.

### Phase 1 — live dry-hire readiness

1. Close physical scanner and printer acceptance with the intended devices, labels and warehouse role. Capture the evidence for S01, S02 and S05.
2. Build global check-in across visible active jobs. Resolve outstanding serials first, then apply the existing return gates. This is the next warehouse feature after hardware acceptance.
3. Connect guest catalogue selection to a dated, tokenised request and staff-approved, non-blocking 2nd Hold. Reuse public intake and the existing request queue. Follow with customer kit-list uploads and availability display.
4. Verify Irish VAT particulars and totals on printed invoices and the local structured preview. In parallel, gather deposit and card-authorisation sandbox evidence for S12, including retries, expiry, capture and refunds.
5. Audit the stocked catalogue in parallel. Fill remaining working-stock gaps in metalwork, 16A/32A looms and adapters, staging and drape, and event lighting. Prioritise manufacturer photos for the published range.

### Phase 2 — warehouse, payments and customer portal

1. Review PR #14 in parallel with Phase 1. After supplier comparisons and full receipt land, address supplier purchasing follow-through, partial and disputed receipts, and handback from the Day Board.
2. Extend returns to sealed cases and scan-based stocktake that accounts for on-hire equipment. Add in-transit depots to the transfer and availability workflow.
3. After the invoice and provider checks, add payment capture, links, reminders and customer invoice PDFs. Follow with batch draft invoicing.
4. Add PAT tester CSV import and rigging inspection fields. Build customer delivery routing and driver handover photos on the existing fulfilment fields. Enable ERPNext 2FA before live customer data.

### Phase 3 — compliance depth and scale

1. After validating the Irish profile, integrate outbound Peppol delivery and inbound supplier invoices. Confirm access-point onboarding and the current Revenue timetable when planning that release. Extend validation to mixed-rate invoices and credit notes.
2. Add scanned job-to-job transfers, hours-based maintenance and workshop spare-part consumption.
3. Extend the mobile warehouse workflow with a PWA and optional offline queue. Add multi-currency price lists and calendar feeds as needed.
4. Build LED wall and processor kits if the house stocks them.

The companion matrix retains smaller improvements outside this sequence. The study puts the public sub-hire marketplace, smart lockers, telematics, rent-to-buy and Mailchimp out of scope.

## Implementation notes for ERPNext and Frappe

- New customer pages stay in `www/` with the same permission rules as `online_quote.py`. Guest browse can be public; writes stay authenticated or tokenised.
- Payments: ERPNext Payment Request and Payment Entry. Provider webhooks update `Rental Deposit Hold`. No PAN, no automatic capture without a sandbox record.
- E-invoicing: extend `invoice_exchange.py` and `invoice_validator.py`. Keep validation local. Delivery stays a separate Access Point step, logged on `Invoice Delivery Update`.
- Warehouse: reuse `commit_scan_batch` and `dispatch.validate_movement`. New modes (global check-in, case scan, job-to-job) must remain atomic and retry-safe.
- Maintenance: extend `Rental Unit` inspection types; Print Format for the PAT pack; Data Import or a small CSV parser for PATGuard/Seaward.
- Accounting exports: Sage 50 and AccountsIQ are review-only downloads alongside QuickBooks, Xero and Exact. Validate company mappings and the destination import before using the files.
- Catalogue: extend the existing `catalog_products*.py` modules with verified MPNs and genuine manufacturer photos.

## Relationship to existing docs

- [rentman-parity-todo.md](./rentman-parity-todo.md) remains the 259-row Rentman map.
- [rental-software-feature-roadmap.md](./rental-software-feature-roadmap.md) is an older mixed-branch benchmark; some rows still cite the abandoned Go app.
- [safety-todo.md](./safety-todo.md) is the operational gate.
- This file and its companion matrix track competitor gaps for the ERPNext app on `main`.
