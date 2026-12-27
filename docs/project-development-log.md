# Project Development Log — Verbatim User Requests & Justifications

This document records the chronological sequence of **verbatim user requests** made while building `AV_Rental`.

> **Editorial policy:** No reasons or justifications are fabricated or inferred here. When the user explicitly stated a reason in their request, it is quoted directly. When no reason was stated, a `TODO — Justification needed` prompt is left for the user to fill in.

---

## 1. Public free-trial deployment preparation (`2026-12-26T00:18:42Z`)

**Verbatim Request:**
> "Work on this repository and prepare it for a public "free trial" deployment with a hosting provider probably OVH"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Why did you want a public "free trial" deployment, and why OVH specifically? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added OVH MKS / Terraform / Kubernetes trial deployment manifests and scripts on the `signals` branch (`64cf82e`).

---

## 2. Website / distribution page copy & code improvements (`2026-12-26T00:43:25Z`)

**Verbatim Request:**
> "Create some template copy for a website / distribution page for this project, and improve upon the code itself to make it more useful."

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Who is the distribution page aimed at, and what made code improvements necessary at this stage? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added standalone `website/` distribution page and supporting manifests on the `signals` branch (`64cf82e`).

---

## 3. Push website & set domain (`2026-12-26T01:56:32Z`)

**Verbatim Request:**
> "Push the website, and we're running the website on the rental-erp.zalfie.com domain name for the time being"

**Reason / Justification Given by User:**
- Stated domain context: *"for the time being"* on `rental-erp.zalfie.com`.
> **TODO — Justification needed:** Any additional context on why this domain was chosen for now? (Optional — please fill in if relevant.)

**What Was Built (Factual Summary):**
- Configured `rental-erp.zalfie.com` and pushed `signals` branch (`64cf82e`).

---

## 4. Hostinger VPS vs OVH comparison (`2026-12-26T02:07:33Z`)

**Verbatim Request:**
> "Study whether it would be better to use the Hostinger VPS service vs the OVH one"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** What criteria mattered most to you when comparing Hostinger VPS vs OVH (e.g. cost, region, ops effort, scaling)? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Delivered comparison study directly in conversation (no repository changes).

---

## 5. Rework ERPNext integration for gear rental houses (`2026-12-27T08:32:23Z`)

**Verbatim Request:**
> "Please rework the ERPNEXT integration so that it is better suited to gear rental houses"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Which gaps in the initial ERPNext integration made it unsuitable for gear rental houses? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Reworked `apps/av_rental` on branch `erpnext` (`fa380c6`): `pricing.py`, `availability.py`, `Gear Kit`, `Sub Hire Order`, `Gear Maintenance Ticket`, `Equipment Availability` and `Warehouse Pull Sheet` reports, ERPNext bridges (`Quotation`, `Sales Invoice`, `Purchase Order`, `Stock Entry`), and gear-house roles (`Rental Manager`, `Warehouse Technician`, `Service Technician`).

---

## 6. Push ERPNext rework (`2026-12-27T08:39:21Z`)

**Verbatim Request:**
> "Push these to the repo"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** (No explicit reason stated — standard save/publish request.)

**What Was Built (Factual Summary):**
- Committed and pushed `fa380c6` to `origin/erpnext`.

---

## 7. Item Type reference & Brand Templates (`2026-12-27T09:16:22Z`)

**Verbatim Request:**
> "If possible, I'd like to create a reference for Item type - IE Light( Small COB, Medium COB, Large COB, Flex Panel 30x30 Flex Panel 30x60, LED tube short led tube long, etc, grip items like lightweight light stand, steel light stand, crank wind-up, long-john, Autopole etc etc. ) as well as a template for the brand to whom these references belong ie manfrotto for light stands, Arri for lights, Aputure etc etc."

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Why did you want standardised Item Types separated from Brand Templates (e.g. substitute matching, faster onboarding, reporting)? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added `av_rental/catalog.py`, `Gear Item Type`, `Gear Brand Template`, `Gear Brand Supported Type`, `Item` custom fields, and `seed_reference_catalog` / `create_item_from_brand_template` / `find_substitutes_for_line`.

---

## 8. Expand catalogue, add camera gear, product codes, links & specs (`2026-12-27T10:11:59Z`)

**Verbatim Request:**
> "We should add more options, and be more thorough about the catalogue based on existing gear catalogues from other rental houses.
> You sholud also start setting up a camera gear section also and really start working on the product codes, item links and specs"

**Reason / Justification Given by User:**
- Stated directly: *"based on existing gear catalogues from other rental houses"*.
> **TODO — Justification needed:** Are there specific rental-house catalogues or workflows you are modeling this after? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added `av_rental/catalog_products.py`, `Gear Product Reference`, `Gear Product Companion`, initial camera/lens/support/FIZ/filtration/media departments, MPNs, `https://` spec URLs, specs, and `docs/gear-catalog-reference.md`.

---

## 9. Resume work (`2026-12-27T17:06:42Z`)

**Verbatim Request:**
> "Resume work here"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** (Session continuation prompt — no additional reason stated.)

---

## 10. More references, camera categories, product photos & temporary holds (`2026-12-27T17:11:37Z`)

**Verbatim Request:**
> "Populate with more references and camera categories - each individual reference should also have a product photo, and erpnext should be set up for a rental house to setup a rental booking system with temporary holds"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Why did you specifically need temporary holds (pencils) and product photos on every reference right now? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Expanded `catalog.py` to 17 departments (adding `Camera Rigging & Cages`, `Viewfinders & Eyepieces`, `DIT, Timecode & Comms`) and `catalog_products.py` to 130 SKUs.
- Built `av_rental/holds.py`, `Rental Hold`, `Rental Hold Item`, hourly `expire_stale_holds` scheduler, `Active Rental Holds` report, `rental_hold.js`, and sweep-line hold integration in `availability.py`.

---

## 11. Manufacturer photos only — no AI-generated photos (`2026-12-27T17:15:19Z`)

**Verbatim Request:**
> "Do not generate product photos - they should be manufacturer photos. Any photos that do not exist should be added to a todo rather than AI generated"

**Reason / Justification Given by User:**
- Stated directly: *"they should be manufacturer photos. Any photos that do not exist should be added to a todo rather than AI generated"*.
> **TODO — Justification needed:** Why are authentic manufacturer photos required over generated illustrations (e.g. visual accuracy, trust, licensing, avoiding misleading crew)? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Built `scripts/sync-manufacturer-photos.py` (`--audit` / `--fetch`), `product_photos_manifest.json`, `photo_status` & `photo_source_url` fields on `Gear Product Reference`, and `docs/missing-product-photos-todo.md`. Zero `.svg` placeholder photos created.

---

## 12. Add drones, catering & location booking references (`2026-12-27T17:23:47Z`)

**Verbatim Request:**
> "Try and get more references for booking, including drones and other catering products"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Why include drones and catering/craft services in the same ERPNext rental catalogue? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added `Drones & Aerial Systems`, `Catering & Craft Services`, and `Location & Production Support` (20 departments, 154 item types, 97 brands, 164 SKUs), fetched genuine manufacturer photos (`50/164` verified, `114` TODO), and added **Place Temporary Hold** direct booking button on `Gear Product Reference`.

---

## 13. Status check on dashboards, cashflows, missing gear & scanning (`2026-12-27T17:30:53Z`)

**Verbatim Request:**
> "Does this have proper dashboards to view gear availability per category / default filters and views, cashflows per project, items still missing, and QR/ Barcode scanning capabilites for workers to checkout"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** (Information check — please note which of these four capabilities is highest priority for your operation.)

**What Was Built (Factual Summary):**
- Reported exact current gaps honestly before implementing them in Requests 14 and 15.

---

## 14. Composite kits, Frankenstein kit strategy, better views & auto-barcodes (`2026-12-27T17:36:31Z`)

**Verbatim Request:**
> "Some items are made of kits of items (ie. driver, dimmer, LED panel) - you should create the ability to do this and start working on the items that should be kits of items (not visible in the gear list / planning view unless a driver is broken in one and an LED light is broken in the other in which case you can create a frankenstein kit.) You should create a strategy for how to address these situations.
>
> Work on implementing better views, barcode scanning and automatic barcode creation based on Serial number or some other function defined on creation."

**Reason / Justification Given by User:**
- Stated directly:
  - *"Some items are made of kits of items (ie. driver, dimmer, LED panel)"*
  - *"not visible in the gear list / planning view unless a driver is broken in one and an LED light is broken in the other in which case you can create a frankenstein kit."*
  - *"automatic barcode creation based on Serial number or some other function defined on creation."*
> **TODO — Justification needed:** Why did you want sub-components hidden during normal planning and a specific strategy doc for Frankenstein kits? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added `assemblies.py`, `Gear Product Assembly`, `Rental Unit`, `Rental Unit Component`, `rental_unit.js`, `docs/composite-items-and-frankenstein-strategy.md`, `barcodes.py`, `barcode_hooks.py`, `Item`/`Serial No`/`Gear List` auto-barcode hooks, Code 128B SVG printable labels, **Scan Checkout / Check-In** modal in `gear_list.js`, `Equipment Availability` category/default filters + chart, `Project Cashflow` report, and `Missing and Overdue Gear` report.

---

## 15. Atomize remaining kits, process log, better views, missing/overdue & per-person/client refs (`2026-12-27T17:47:01Z`)

**Verbatim Request:**
> "Work on atomizing the kits for the lights and other references.
>
> I also want to create a reference for the process of making this project so gather all of my requests with the reasons i gave for wanting things // don't make up reasons, ask for justification in the md file rather than generating stuff.
>
> Also work on the better views, missing and overdue gear, project management per person assigned (sales people / worshop people  -and client references for each project since these change from project to project."

**Reason / Justification Given by User:**
- Stated directly:
  - For this log: *"to create a reference for the process of making this project"* and *"don't make up reasons, ask for justification in the md file rather than generating stuff."*
  - For client references: *"since these change from project to project."*
> **TODO — Justification needed:**
> - Why atomize individual kit components into internal non-sales ERPNext `Item`s beyond the initial 25 composite SKUs? (Please fill in your own reasoning here.)
> - How do your sales, warehouse, and workshop teams split responsibilities per project in practice? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Expanded `COMPOSITE_ASSEMBLIES` across multi-part lights, cameras, lens sets, movement/support, FIZ, filters, power kits, monitors/wireless, DIT/comms, drones, audio, grip kits, catering, and location kits, plus atomic internal component `Item` generation (`CMP-<SKU>-<ROLE>`).
- Created this verbatim log (`docs/project-development-log.md`).
- Added `Project Client Contact` child table, per-project client references (`client_po_number`, `production_reference`, `primary_client_contact`, `primary_client_email`, `primary_client_phone`), per-person ownership (`account_manager`, `warehouse_lead`, `workshop_technician`, `Gear Maintenance Ticket.assigned_technician`), `Project Management by Person` report, upgraded `Missing and Overdue Gear` report (with Quick Mark Found & client contact info), department preset buttons on `Equipment Availability`, and `account_manager` filter on `Project Cashflow`.

---

## 16. Atomize remaining kits & work down pending TODOs (`2026-12-27T17:53:05Z`)

**Verbatim Request:**
> "Work on more atomised kits if there are any still left to do, and also work on the other pending todos"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Which pending TODOs matter most to tackle next for your rental workflow (e.g., remaining manufacturer photos, or other areas)? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Added 37 genuinely multi-part SKUs to `COMPOSITE_ASSEMBLIES` (bringing total from `104` to `141` atomized composite SKUs; leaving 23 single-piece atomic items un-atomized).
- Upgraded `scripts/sync-manufacturer-photos.py` with per-host throttling, single HTTP 429 `Retry-After` retry, URL percent-encoding, direct raster image handling, 5 KB–10 MB size bounds, `og-image` logo filtering, and product hero `<img>` fallback extraction (zero generated/SVG photos, zero CAPTCHA/bot-gate bypassing).
- Updated 6 Manfrotto product URLs in `catalog_products.py`; recovered 20 genuine manufacturer photos (`50/164` → `70/164` verified; `94` remaining honestly tracked in `docs/missing-product-photos-todo.md`). Rejected and removed a generic ROBE `og-image` logo returned by `robe.cz`.
- Regenerated `docs/gear-catalog-reference.md` and `docs/missing-product-photos-todo.md` and expanded `tests/test_assemblies.py`.
- Left all existing `TODO — Justification needed` prompts in this file untouched for you to fill in.

---

## 17. Benchmark rental software features, implement compliance/ROI & build security testing protocol (`2026-12-27T17:58:35Z`)

**Verbatim Request:**
> "Suggest other feature lists from other gear rental software and start to implement them, create a thorough testing protocol to see the safety and security of this project"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Which of the benchmarked features (COI/waivers, ATA Carnet, PAT safety inspections, payload limits, fleet ROI, QC checklists, crew scheduling, client portal) are highest priority for your business? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Created [rental-software-feature-roadmap.md](./rental-software-feature-roadmap.md) benchmarking Rentman, Current RMS, Flex Rental Solutions, Locasyst, Booqable, Point of Rental, and Cheqroom.
- Added pure-Python `compliance.py` (COI, Loss & Damage Waiver, security deposit gating, vehicle payload limits, PAT/safety inspection checks, ATA Carnet manifest) and `utilization.py` (fleet utilization %, prorated revenue, ROI %, payback months, buy-vs-sub-hire recommendations).
- Extended `Rental Project`, `Gear List`, and `Rental Unit` DocTypes + Desk UI buttons; added `Fleet Utilization and ROI` Script Report and Workspace shortcut.
- Hardened every `@frappe.whitelist()` endpoint in `api.py` with centralized RBAC guards (`_require_perm`, `_require_roles`, `_require_finance_read`), removed `ignore_permissions=True` from `record_damage` ticket creation, added SSRF validation to `scripts/sync-manufacturer-photos.py`, and enforced `block_dispatch_on_compliance_fail` on `EVENT_ISSUE`.
- Created [security-and-safety-testing-protocol.md](./security-and-safety-testing-protocol.md), `tests/test_compliance.py`, `tests/test_utilization.py`, `tests/test_security.py`, and `scripts/verify-security.sh`.
- Left all existing `TODO — Justification needed` prompts in this file untouched for you to fill in.

---

## 18. Interface localization (EN / FR / ES / DE) (`2026-12-27T18:09:57Z`)

**Verbatim Request:**
> "Start working on localisation of the interfaces also"

**Reason / Justification Given by User:**
> **TODO — Justification needed:** Which target languages/regions do your rental house staff and clients operate in first? (Please fill in your own reasoning here.)

**What Was Built (Factual Summary):**
- Wrapped all remaining hardcoded English UI strings (table headers, print popups, compliance summaries, scanner reason default, report columns/KPIs/charts) with `__(...)` / `frappe._(...)` across Client Scripts, `api.py`, and all 8 Script Reports.
- Created `scripts/sync-translations.py` (`--list`, `--audit`, `--template <lang>`) and generated complete 100%-coverage Frappe CSV catalogs for French (`fr.csv`), Spanish (`es.csv`), and German (`de.csv`) — 660 UI strings each, 0 missing, 0 empty, 0 duplicate, 0 placeholder mismatches.
- Added `apps/av_rental/tests/test_i18n.py`, wired `sync-translations.py --audit` into `scripts/verify-security.sh`, wrote [localization-guide.md](./localization-guide.md), and left all existing `TODO — Justification needed` prompts untouched.
