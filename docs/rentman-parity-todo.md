# Rentman Rental-House Feature Parity TODO (259 Features)

> Generated from the unpacked specification in [docs/rentman-reference/](rentman-reference/README.md) (`rental-house-package.zip`, 259 features across 9 modules) mapped against the **`erpnext`** branch (`apps/av_rental` + ERPNext v16 Core).

## Executive Summary

| Status | Count | % |
| --- | ---: | ---: |
| Implemented in `apps/av_rental` | 92 | 35.5% |
| Implemented natively by ERPNext v16 / Frappe Core | 96 | 37.1% |
| Partial (engine/DocType exists, needs Desk wiring) | 15 | 5.8% |
| TODO — **P0** (Core rental operations) | 0 | 0.0% |
| TODO — **P1** (Fleet, maintenance, shortages & vehicles) | 28 | 10.8% |
| TODO — **P2** (Analytics, e-invoicing, hardware & AI) | 28 | 10.8% |
| **Total Covered Today (`av_rental` + Core)** | **188** | **72.6%** |
| **Grand Total** | **259** | **100.0%** |

## Breakdown by Domain

| Domain | `av_rental` | ERPNext Core | Partial | P0 | P1 | P2 | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Projects and planning | 21 | 4 | 4 | 0 | 7 | 0 | 36 |
| Inventory and equipment | 18 | 12 | 3 | 0 | 2 | 1 | 36 |
| Warehouse and tracking | 17 | 0 | 6 | 0 | 5 | 2 | 30 |
| Shortages and subrentals | 5 | 2 | 0 | 0 | 3 | 1 | 11 |
| Quoting, invoicing and financials | 15 | 29 | 1 | 0 | 0 | 3 | 48 |
| Maintenance, repairs and inspections | 5 | 1 | 0 | 0 | 5 | 0 | 11 |
| Contacts, CRM and communication | 3 | 13 | 0 | 0 | 0 | 3 | 19 |
| Vehicles, tasks and internal staff | 3 | 15 | 1 | 0 | 2 | 1 | 22 |
| Statistics, integrations and configuration | 5 | 20 | 0 | 0 | 4 | 17 | 46 |

## Prioritized Actionable TODO Backlog

### P0 — Core Rental Operations (Completed — 32 / 32)

- [x] **#005 Project header and subprojects** *(Projects and planning → Project record)* — Add parent/child subproject links on `Rental Project`
- [x] **#012 Linked time schedules** *(Projects and planning → Time schedule)* — Add named linked time-schedule rows on `Rental Project`
- [x] **#013 Planning periods and usage periods** *(Projects and planning → Time schedule)* — Separate prep/load-in/usage/return-prep windows per line & schedule
- [x] **#016 Smart suggestions** *(Projects and planning → Equipment)* — Auto-suggest companion items from `Gear Product Companion` in picker
- [x] **#018 Temporary equipment** *(Projects and planning → Equipment)* — Allow ad-hoc uncatalogued line items on `Rental Line`
- [x] **#019 Comment lines** *(Projects and planning → Equipment)* — Add section/comment row type on `Rental Line` / pull sheets
- [x] **#021 Six-hour availability timeline** *(Projects and planning → Equipment)* — Sub-day (6h) granularity availability strip inside project editor
- [x] **#055 Serial number seals and tracking** *(Inventory and equipment → Serial numbers)* — Tamper-evident seal number field & check on dispatch/return
- [x] **#073 Warehouse day board** *(Warehouse and tracking → Day board)* — Build daily warehouse operations board (Pack / Staged / Out / Returning)
- [x] **#074 Warehouse status columns** *(Warehouse and tracking → Day board)* — Kanban status columns on Warehouse Day Board
- [x] **#075 Warehouse status configuration** *(Warehouse and tracking → Day board)* — Configurable warehouse prep status options & transitions
- [x] **#076 Locked and reorderable warehouse statuses** *(Warehouse and tracking → Day board)* — Locked system statuses + drag-order custom statuses
- [x] **#077 Transports timeline** *(Warehouse and tracking → Day board)* — Daily van dispatch & sub-rental pickup timeline on Day Board
- [x] **#080 Scan return** *(Warehouse and tracking → Day board)* — Instant barcode scan-to-return flow with drop-off triage on Day Board
- [x] **#083 Subrent filter** *(Warehouse and tracking → Book and Packing list)* — Filter packing list by owned vs sub-rented partner items
- [x] **#091 Add extra equipment in the warehouse** *(Warehouse and tracking → Book and Packing list)* — Allow warehouse tech to add unscheduled extra gear during packing
- [x] **#092 Return to another warehouse** *(Warehouse and tracking → Book and Packing list)* — Route returned gear to alternate `Warehouse` via auto `Stock Entry`
- [x] **#096 Cross-docking windows** *(Warehouse and tracking → Cross-docking overview)* — Highlight direct incoming-to-outgoing turnaround windows on Day Board
- [x] **#120 Contracts** *(Quoting, invoicing and financials → Project quotations)* — Contract Print Format & signed status tracking on `Rental Project`
- [x] **#121 Online quotes** *(Quoting, invoicing and financials → Project quotations)* — Customer-facing online quote review page
- [x] **#122 Digital signing** *(Quoting, invoicing and financials → Project quotations)* — Canvas e-signature capture + SHA-256 timestamped acceptance
- [x] **#124 Online quote configuration** *(Quoting, invoicing and financials → Project quotations)* — Configurable quote expiry, deposit prompt & terms toggles
- [x] **#135 Invoice moments and subprojects** *(Quoting, invoicing and financials → Invoice editor)* — Milestone/percentage invoice moments tied to project/subprojects
- [x] **#136 Partial invoices** *(Quoting, invoicing and financials → Invoice editor)* — Split deposit / progress / final invoicing from one `Rental Project`
- [x] **#138 Deduct previous invoices** *(Quoting, invoicing and financials → Invoice editor)* — Auto-deduct prior milestone/deposit invoices on final bill
- [x] **#149 Pending invoice queue** *(Quoting, invoicing and financials → To be invoiced)* — `To Be Invoiced` queue listing billable completed projects/events
- [x] **#151 Multi-day rental factors** *(Quoting, invoicing and financials → Factor groups)* — Configurable `Rental Factor Group` DocType (beyond 3-day week)
- [x] **#152 Default day-multiplier curve** *(Quoting, invoicing and financials → Factor groups)* — Editable day-by-day pricing multiplier table (1d..30d)
- [x] **#153 Discount groups** *(Quoting, invoicing and financials → Discount groups)* — Customer/category `Rental Discount Group` rules
- [x] **#154 Invoice moment configuration** *(Quoting, invoicing and financials → Invoice moments)* — Reusable milestone presets (e.g. 50% booking / 50% return)
- [x] **#180 Customer discount groups** *(Contacts, CRM and communication → Data)* — Link `Rental Discount Group` onto `Customer`
- [x] **#239 Online quotes and digital signing** *(Statistics, integrations and configuration → Customer-facing tools)* — Client portal quote approval + canvas e-signature

### P1 — Fleet, Maintenance, Shortages & Vehicles (28)

- [ ] **#169 Inspection queue and bulk inspection** *(Maintenance, repairs and inspections → Equipment to inspect)* — Due-soon Inspection Queue + bulk pass/fail action
- [ ] **#010 Project progress panel** *(Projects and planning → General)* — Add summary status sidebar card on `Rental Project`
- [ ] **#025 Project services** *(Projects and planning → Services)* — Dedicated services/crew-cost line section on `Rental Project`
- [ ] **#026 Project additional costs** *(Projects and planning → Additional costs)* — Dedicated misc/travel/parking additional costs child table
- [ ] **#033 Incoming rental requests** *(Projects and planning → Rental requests)* — Add public/portal RFQ intake Queue DocType creating 2nd Holds
- [ ] **#034 Project templates** *(Projects and planning → Project templates and types)* — Reusable `Rental Project Template` cloning gear lists & schedules
- [ ] **#035 Project types** *(Projects and planning → Project templates and types)* — Configurable `Rental Project Type` with default pricing/buffers
- [ ] **#036 Important days** *(Projects and planning → Project templates and types)* — Holiday/blackout calendar excluding non-working days from turnaround & billing
- [ ] **#044 Selected equipment toolbar** *(Inventory and equipment → Equipment list)* — Add batch bulk-action toolbar for selected items
- [ ] **#065 Item webshop settings** *(Inventory and equipment → Webshop)* — Add publish/featured/online-rate flags for customer webshop intake
- [ ] **#078 Scheduled crew timeline** *(Warehouse and tracking → Day board)* — Show `Rental Crew Assignment` shift strip on Day Board
- [ ] **#086 Packing list column menu** *(Warehouse and tracking → Book and Packing list)* — Toggleable columns on digital packing list
- [ ] **#087 Packing list item menu** *(Warehouse and tracking → Book and Packing list)* — Per-row quick menu (substitute, damage, serial, note)
- [ ] **#089 Adjust packing list view** *(Warehouse and tracking → Book and Packing list)* — Saved grouping/view preferences on packing list
- [ ] **#094 Booking screen header** *(Warehouse and tracking → Book and Packing list)* — Sticky progress & truck payload header on booking screen
- [ ] **#104 Rental shortage reasons** *(Shortages and subrentals → Rental shortages)* — Explicit reason tags (booked, turnaround buffer, quarantined, hold)
- [ ] **#105 Rental shortage actions** *(Shortages and subrentals → Rental shortages)* — Action buttons directly on shortage rows (sub-hire, transfer, swap)
- [ ] **#106 Rental shortage resolution methods** *(Shortages and subrentals → Rental shortages)* — Unified resolution modal: sub-rent vs transfer vs substitute
- [ ] **#164 Usability during repair** *(Maintenance, repairs and inspections → Repairs)* — Add `usable_during_repair` toggle (rentable vs quarantined)
- [ ] **#166 Repair documents** *(Maintenance, repairs and inspections → Repairs)* — Printable Repair Report / Supplier RMA PDF format
- [ ] **#170 Lost equipment tracking** *(Maintenance, repairs and inspections → Lost equipment)* — Dedicated Lost Gear recovery/write-off workflow (Missing → Found/Billed)
- [ ] **#172 Repair history report** *(Maintenance, repairs and inspections → Maintenance reporting)* — Dedicated Repair History & Cost-by-SKU Script Report
- [ ] **#192 Fleet records** *(Vehicles, tasks and internal staff → Vehicle records)* — Add `Rental Vehicle` DocType (payload kg, plate, MOT/service due)
- [ ] **#193 Vehicle timeline** *(Vehicles, tasks and internal staff → Vehicle records)* — Vehicle allocation Gantt strip linked to `Gear List` & sub-hire runs
- [ ] **#237 Webshop plugin** *(Statistics, integrations and configuration → Customer-facing tools)* — Embeddable wish-list / RFQ intake widget
- [ ] **#238 Customer rental requests** *(Statistics, integrations and configuration → Customer-facing tools)* — Portal RFQ intake creating `2nd Hold`
- [ ] **#240 Webshop product settings** *(Statistics, integrations and configuration → Customer-facing tools)* — Publish/online-rate toggles on `Gear Product Reference`
- [ ] **#249 Important days** *(Statistics, integrations and configuration → Company and workspace)* — Holiday/blackout calendar excluding non-working days from turnaround & billing

### P2 — Analytics, E-Invoicing, Hardware & AI (28)

- [ ] **#050 Fill in with AI** *(Inventory and equipment → Data)* — Optional AI spec/description enrichment helper
- [ ] **#100 Simultaneous scanning** *(Warehouse and tracking → Scanning and mobile app)* — Multi-operator concurrent scan session conflict handling
- [ ] **#101 Zebra scanner support** *(Warehouse and tracking → Scanning and mobile app)* — DataWedge / HID wedge profile & Zebra printer ZPL export
- [ ] **#113 Subrental reporting** *(Shortages and subrentals → Subrentals)* — Dedicated Subrental Cost & Partner Reliability Script Report
- [ ] **#132 Accounting and e-invoice exports** *(Quoting, invoicing and financials → Invoices list)* — Country e-invoice exports (Factur-X / Peppol / UBL)
- [ ] **#143 Electronic invoice validation** *(Quoting, invoicing and financials → Invoice preview)* — Pre-send EN 16931 / Factur-X / Peppol schema validator
- [ ] **#147 Approved platform status** *(Quoting, invoicing and financials → Invoice preview)* — E-invoicing clearing platform delivery status tracker
- [ ] **#177 Contact travel information** *(Contacts, CRM and communication → Data)* — Optional travel/access notes on `Contact`
- [ ] **#179 Automatic project notes** *(Contacts, CRM and communication → Data)* — Customer-level notes auto-copied onto new `Rental Project`
- [ ] **#183 Contact electronic invoicing settings** *(Contacts, CRM and communication → Electronic invoicing)* — Peppol/e-invoice endpoint ID on `Customer`
- [ ] **#211 Revenue chart widget** *(Vehicles, tasks and internal staff → Dashboards and widgets)* — Add Revenue Dashboard Chart to `AV Rental` workspace
- [ ] **#217 Projects per project type** *(Statistics, integrations and configuration → Report types)* — Add once `Rental Project Type` (P1) lands
- [ ] **#220 Subrental reports** *(Statistics, integrations and configuration → Report types)* — Dedicated Subrental Analytics Script Report
- [ ] **#221 Revenue rental equipment report** *(Statistics, integrations and configuration → Revenue rental equipment)* — Dedicated Revenue by Rental Equipment Script Report
- [ ] **#222 Revenue rental equipment — List** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#223 Revenue rental equipment — Chart** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#224 Revenue rental equipment — Filters** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#225 Revenue rental equipment — Columns** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#226 Revenue rental equipment — Data** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#227 Revenue rental equipment — Date range** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#228 Revenue rental equipment — Export** *(Statistics, integrations and configuration → Revenue rental equipment)* — Part of Revenue by Rental Equipment report suite
- [ ] **#229 QuickBooks** *(Statistics, integrations and configuration → Accounting)* — Optional external export/connector (not needed when ERPNext is ledger)
- [ ] **#230 Xero** *(Statistics, integrations and configuration → Accounting)* — Optional external export/connector (not needed when ERPNext is ledger)
- [ ] **#231 Exact Online** *(Statistics, integrations and configuration → Accounting)* — Optional external export/connector (not needed when ERPNext is ledger)
- [ ] **#235 Zapier** *(Statistics, integrations and configuration → API and automation)* — Expose documented REST webhook recipes for Zapier/n8n
- [ ] **#241 AI features** *(Statistics, integrations and configuration → AI and Rentman Labs)* — Optional AI description/spec helper
- [ ] **#242 Rentman Labs — Smart imports** *(Statistics, integrations and configuration → AI and Rentman Labs)* — Guided PDF/spreadsheet gear-list importer
- [ ] **#259 Empty database** *(Statistics, integrations and configuration → Data administration)* — Optional CLI reset/seed helper for demo tenants

### Partial Items Needing Desk UI / Wiring (15)

- [~] **#001 Project list and timeline views** *(Projects and planning → Projects list and timeline)* — List view via `Rental Project`; Gantt/timeline view needs Desk Page wiring
- [~] **#004 Project progress indicators** *(Projects and planning → Projects list and timeline)* — Line rollups exist; add visual progress bar indicator on header
- [~] **#006 Project tab structure** *(Projects and planning → Project record)* — ERPNext form tabs exist; align tabs to Equipment/Subrent/Financial/Transport
- [~] **#032 Generate project documents** *(Projects and planning → Project documents)* — Print Formats exist; add unified Pull Sheet / Quote / Contract / Carnet picker
- [~] **#040 Equipment additional actions menu** *(Inventory and equipment → Equipment list)* — Add bulk actions menu in `Gear Product Reference` / `Item` list
- [~] **#042 QR labels** *(Inventory and equipment → Equipment list)* — Code128 SVG barcodes live; add optional QR label format
- [~] **#052 Internal and external remarks** *(Inventory and equipment → Data)* — Add separate internal-only vs quote-visible remarks fields
- [~] **#079 Project warehouse actions** *(Warehouse and tracking → Day board)* — Bulk issue/return exists; wire into Day Board quick-action menu
- [~] **#082 Scan code input and sound toggle** *(Warehouse and tracking → Book and Packing list)* — Scanner logic exists (`barcodes.py`); add Desk sound-feedback toggle
- [~] **#085 Book everything** *(Warehouse and tracking → Book and Packing list)* — Add one-click `Book Everything` button on Desk packing list
- [~] **#090 Substitute alternative equipment** *(Warehouse and tracking → Book and Packing list)* — Substitute API exists; wire swap action into packing list row
- [~] **#099 Mobile scanning** *(Warehouse and tracking → Scanning and mobile app)* — Built in `standalone-go-pwa`; embed Preact Scanner as Frappe Desk Page
- [~] **#102 RFID scanning** *(Warehouse and tracking → Scanning and mobile app)* — `rfid_tag` + `rfid_gate_scan` API live; connect physical UHF reader middleware
- [~] **#115 Project profit and loss breakdown** *(Quoting, invoicing and financials → Financial)* — Add sub-hire + crew + repair margin P&L breakdown card
- [~] **#202 Internal staff personal schedule** *(Vehicles, tasks and internal staff → Internal staff records)* — `Rental Crew Assignment` exists; add personal calendar view

## Complete 259-Feature Reference Checklist (All 9 Modules)

### 1. Projects and planning (36 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 001 | [~] `PART` | Projects list and timeline | Project list and timeline views | Not specified | List view via `Rental Project`; Gantt/timeline view needs Desk Page wiring |
| 002 | [x] `CORE` | Projects list and timeline | Project filtering and saved views | Not specified | Native Frappe List filters & Saved Filters |
| 003 | [x] `AV` | Projects list and timeline | Project statuses | Not specified | `Rental Project` status workflow + hold/dispatch statuses |
| 004 | [~] `PART` | Projects list and timeline | Project progress indicators | Not specified | Line rollups exist; add visual progress bar indicator on header |
| 005 | [x] `AV` | Project record | Project header and subprojects | Not specified | Add parent/child subproject links on `Rental Project` |
| 006 | [~] `PART` | Project record | Project tab structure | Not specified | ERPNext form tabs exist; align tabs to Equipment/Subrent/Financial/Transport |
| 007 | [x] `AV` | General | General project data | Not specified | `Rental Project` core metadata & ownership fields |
| 008 | [x] `AV` | General | Client and location | Not specified | ERPNext `Customer` + venue/contact links on `Rental Project` |
| 009 | [x] `AV` | General | Project period | Not specified | `planned_start` / `planned_end` on `Rental Project` |
| 010 | [ ] `P1` | General | Project progress panel | Not specified | Add summary status sidebar card on `Rental Project` |
| 011 | [x] `CORE` | General | Project notes, files and tags | Not specified | Native Frappe Notes, Private Attachments & Tags |
| 012 | [x] `AV` | Time schedule | Linked time schedules | Equipment Scheduling | Add named linked time-schedule rows on `Rental Project` |
| 013 | [x] `AV` | Time schedule | Planning periods and usage periods | Equipment Scheduling | Separate prep/load-in/usage/return-prep windows per line & schedule |
| 014 | [x] `AV` | Equipment | Project equipment planning | Equipment Scheduling | `Gear List` tree + `Rental Line` nested planner |
| 015 | [x] `AV` | Equipment | Equipment catalogue | Equipment Scheduling | `Gear Product Reference` (459 SKUs, 126 brands, 10 departments) |
| 016 | [x] `AV` | Equipment | Smart suggestions | Equipment Scheduling | Auto-suggest companion items from `Gear Product Companion` in picker |
| 017 | [x] `AV` | Equipment | Equipment groups | Equipment Scheduling | Nested `Gear List` tree (Show → Truck → Zone → Case) |
| 018 | [x] `AV` | Equipment | Temporary equipment | Equipment Scheduling | Allow ad-hoc uncatalogued line items on `Rental Line` |
| 019 | [x] `AV` | Equipment | Comment lines | Equipment Scheduling | Add section/comment row type on `Rental Line` / pull sheets |
| 020 | [x] `AV` | Equipment | Carnet export | Equipment Scheduling | `compliance.build_carnet_manifest` + ATA Carnet manifest |
| 021 | [x] `AV` | Equipment | Six-hour availability timeline | Equipment Scheduling | Sub-day (6h) granularity availability strip inside project editor |
| 022 | [x] `AV` | Equipment | Ready to pack | Equipment Scheduling | `Gear List.prep_status` + `Bench QC Record` pre-dispatch check |
| 023 | [x] `AV` | Equipment | Planned equipment item types | Equipment Scheduling | Reusable, consumable, kit, and sub-component flags on `Item` / `Rental Line` |
| 024 | [x] `CORE` | Tasks | Project tasks | Not specified | Native ERPNext `Task` linked to Project |
| 025 | [ ] `P1` | Services | Project services | Pro tier | Dedicated services/crew-cost line section on `Rental Project` |
| 026 | [ ] `P1` | Additional costs | Project additional costs | Not specified | Dedicated misc/travel/parking additional costs child table |
| 027 | [x] `AV` | Financial | Project financial tab | Quoting & Invoicing add-on | `pricing.project_financials` + `Project Cashflow` report |
| 028 | [x] `AV` | Subrent | Project subrentals | Equipment Scheduling Pro | `Sub Hire Order` + `Partner Rental House` + route planning |
| 029 | [x] `AV` | Purchase orders | Project purchase orders | Quoting & Invoicing add-on | `create_purchase_order_from_sub_hire` links `Purchase Order` |
| 030 | [x] `AV` | Transport planning | Project transport planning | Not specified | `routing.py` + `plan_sub_hire_route` (Google Maps 2-opt); extend to client deliveries |
| 031 | [x] `CORE` | History log | Project history log | History Logs add-on | Native Frappe `Version` & `Activity Log` + immutable `Rental Event` |
| 032 | [~] `PART` | Project documents | Generate project documents | Not specified | Print Formats exist; add unified Pull Sheet / Quote / Contract / Carnet picker |
| 033 | [ ] `P1` | Rental requests | Incoming rental requests | Not specified | Add public/portal RFQ intake Queue DocType creating 2nd Holds |
| 034 | [ ] `P1` | Project templates and types | Project templates | Not specified | Reusable `Rental Project Template` cloning gear lists & schedules |
| 035 | [ ] `P1` | Project templates and types | Project types | Not specified | Configurable `Rental Project Type` with default pricing/buffers |
| 036 | [ ] `P1` | Project templates and types | Important days | Not specified | Holiday/blackout calendar excluding non-working days from turnaround & billing |

### 2. Inventory and equipment (36 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 037 | [x] `AV` | Equipment list | Equipment catalogue | Equipment Scheduling | `Gear Product Reference` (459 SKUs, 126 brands, 10 departments) |
| 038 | [x] `AV` | Equipment list | Equipment types | Equipment Scheduling | 168 `Gear Item Type` definitions across 20 categories |
| 039 | [x] `CORE` | Equipment list | Equipment import | Equipment Scheduling | Native Frappe Data Import Tool (`allow_import: 1`) |
| 040 | [~] `PART` | Equipment list | Equipment additional actions menu | Equipment Scheduling | Add bulk actions menu in `Gear Product Reference` / `Item` list |
| 041 | [x] `AV` | Equipment list | Generate equipment slip | Equipment Scheduling | Equipment/barcode label slips via `barcodes.py` |
| 042 | [~] `PART` | Equipment list | QR labels | Equipment Tracking add-on | Code128 SVG barcodes live; add optional QR label format |
| 043 | [x] `AV` | Equipment list | Equipment availability | Equipment Scheduling | `equipment_availability` sweep-line + turnaround + `Unavailable` redaction |
| 044 | [ ] `P1` | Equipment list | Selected equipment toolbar | Equipment Scheduling | Add batch bulk-action toolbar for selected items |
| 045 | [x] `CORE` | Item record | Equipment item tab structure | Equipment Scheduling | Native ERPNext `Item` form + AV custom fields section |
| 046 | [x] `AV` | Data | Item classification and pricing | Equipment Scheduling | `Gear Product Reference` + `Item` rate/valuation/specs |
| 047 | [x] `CORE` | Data | Item financial settings | Quoting & Invoicing add-on | Native ERPNext `Item` income/expense accounts & tax templates |
| 048 | [x] `CORE` | Data | Stock per location | Equipment Scheduling | Native ERPNext `Bin` / `Warehouse` stock balance |
| 049 | [x] `AV` | Data | Photos and handling instructions | Equipment Scheduling | 132 auto-cropped studio photos + `key_specs` / notes |
| 050 | [ ] `P2` | Data | Fill in with AI | Not specified | Optional AI spec/description enrichment helper |
| 051 | [x] `AV` | Data | Physical properties | Equipment Scheduling | Weight (kg), dimensions, power (W), mount, payload fields |
| 052 | [~] `PART` | Data | Internal and external remarks | Equipment Scheduling | Add separate internal-only vs quote-visible remarks fields |
| 053 | [x] `AV` | Data | Equipment structure | Equipment Scheduling | Atomic vs Composite (`Gear Product Assembly`) + `Gear Kit` |
| 054 | [x] `AV` | Serial numbers | Serialised units | Equipment Scheduling | `Rental Unit` + ERPNext `Serial No` barcode hooks |
| 055 | [x] `AV` | Serial numbers | Serial number seals and tracking | Equipment Tracking add-on | Tamper-evident seal number field & check on dispatch/return |
| 056 | [x] `AV` | Insights | Equipment insights | Equipment Scheduling | `Fleet Utilization and ROI` Script Report |
| 057 | [x] `AV` | Default content | Default combination contents | Equipment Scheduling | `Gear Product Assembly` (320 composites) & `Gear Kit` |
| 058 | [x] `AV` | Default content | Default content flags | Equipment Scheduling | `is_critical`, `is_serialized`, `is_optional` flags |
| 059 | [x] `CORE` | Stock | Item stock | Equipment Scheduling | Native ERPNext Stock Ledger / `Bin` |
| 060 | [x] `CORE` | Stock | Stock log | Equipment Scheduling | Native ERPNext `Stock Ledger Entry` |
| 061 | [x] `AV` | Accessories | Equipment accessories | Equipment Scheduling | `Gear Product Companion` table |
| 062 | [x] `AV` | Alternatives | Alternative equipment | Equipment Scheduling | Substitute candidate finder in `api.py` |
| 063 | [x] `AV` | Suppliers | Equipment suppliers | Equipment Scheduling | ERPNext `Supplier` + `Partner Rental House` |
| 064 | [x] `AV` | Periodic inspections | Item inspection schedules | Equipment Scheduling Pro | `Rental Unit` inspection interval + `Bench QC Template` |
| 065 | [ ] `P1` | Webshop | Item webshop settings | Not specified | Add publish/featured/online-rate flags for customer webshop intake |
| 066 | [x] `AV` | Repairs | Item repairs | Not specified | `Gear Maintenance Ticket` linked to `Item` / `Rental Unit` |
| 067 | [x] `CORE` | Inventory counts | Item inventory counts | Not specified | Native ERPNext `Stock Reconciliation` |
| 068 | [x] `CORE` | History log | Item history log | History Logs add-on | Native Frappe `Version` & `Activity Log` |
| 069 | [x] `CORE` | Stock locations | Multiple stock locations | Equipment Scheduling | Native ERPNext multi-`Warehouse` + geo fields |
| 070 | [x] `CORE` | Stock locations | Additional warehouses | Additional Warehouse add-on | Unlimited `Warehouse` records with `av_address`/`av_latitude`/`av_longitude` |
| 071 | [x] `CORE` | Archives | Archived equipment | Equipment Scheduling | Native ERPNext `Item.disabled` flag |
| 072 | [x] `CORE` | Archives | Archived stock locations | Equipment Scheduling | Native ERPNext `Warehouse.disabled` flag |

### 3. Warehouse and tracking (30 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 073 | [x] `AV` | Day board | Warehouse day board | Equipment Tracking add-on | Build daily warehouse operations board (Pack / Staged / Out / Returning) |
| 074 | [x] `AV` | Day board | Warehouse status columns | Equipment Tracking add-on | Kanban status columns on Warehouse Day Board |
| 075 | [x] `AV` | Day board | Warehouse status configuration | Equipment Tracking add-on | Configurable warehouse prep status options & transitions |
| 076 | [x] `AV` | Day board | Locked and reorderable warehouse statuses | Equipment Tracking add-on | Locked system statuses + drag-order custom statuses |
| 077 | [x] `AV` | Day board | Transports timeline | Equipment Tracking add-on | Daily van dispatch & sub-rental pickup timeline on Day Board |
| 078 | [ ] `P1` | Day board | Scheduled crew timeline | Equipment Tracking add-on | Show `Rental Crew Assignment` shift strip on Day Board |
| 079 | [~] `PART` | Day board | Project warehouse actions | Equipment Tracking add-on | Bulk issue/return exists; wire into Day Board quick-action menu |
| 080 | [x] `AV` | Day board | Scan return | Equipment Tracking add-on | Instant barcode scan-to-return flow with drop-off triage on Day Board |
| 081 | [x] `AV` | Book and Packing list | Digital packing lists | Equipment Tracking add-on | `Warehouse Pull Sheet` Script Report + `Gear List` |
| 082 | [~] `PART` | Book and Packing list | Scan code input and sound toggle | Equipment Tracking add-on | Scanner logic exists (`barcodes.py`); add Desk sound-feedback toggle |
| 083 | [x] `AV` | Book and Packing list | Subrent filter | Equipment Tracking add-on | Filter packing list by owned vs sub-rented partner items |
| 084 | [x] `AV` | Book and Packing list | Bulk booking | Equipment Tracking add-on | Subtree bulk Issue / Return endpoints in `api.py` |
| 085 | [~] `PART` | Book and Packing list | Book everything | Equipment Tracking add-on | Add one-click `Book Everything` button on Desk packing list |
| 086 | [ ] `P1` | Book and Packing list | Packing list column menu | Equipment Tracking add-on | Toggleable columns on digital packing list |
| 087 | [ ] `P1` | Book and Packing list | Packing list item menu | Equipment Tracking add-on | Per-row quick menu (substitute, damage, serial, note) |
| 088 | [x] `AV` | Book and Packing list | Combination and case packing | Equipment Tracking add-on | `Gear Kit` / `Gear Product Assembly` nested case packing |
| 089 | [ ] `P1` | Book and Packing list | Adjust packing list view | Equipment Tracking add-on | Saved grouping/view preferences on packing list |
| 090 | [~] `PART` | Book and Packing list | Substitute alternative equipment | Equipment Tracking add-on | Substitute API exists; wire swap action into packing list row |
| 091 | [x] `AV` | Book and Packing list | Add extra equipment in the warehouse | Equipment Tracking add-on | Allow warehouse tech to add unscheduled extra gear during packing |
| 092 | [x] `AV` | Book and Packing list | Return to another warehouse | Equipment Tracking add-on | Route returned gear to alternate `Warehouse` via auto `Stock Entry` |
| 093 | [x] `AV` | Book and Packing list | Report damage during check-in | Equipment Tracking add-on | `Damage` event + `Gear Maintenance Ticket` + `Bench QC Record` |
| 094 | [ ] `P1` | Book and Packing list | Booking screen header | Equipment Tracking add-on | Sticky progress & truck payload header on booking screen |
| 095 | [x] `AV` | Combinations | Combinations overview | Equipment Tracking add-on | `Gear Kit` & composite assembly views |
| 096 | [x] `AV` | Cross-docking overview | Cross-docking windows | Equipment Tracking add-on | Highlight direct incoming-to-outgoing turnaround windows on Day Board |
| 097 | [x] `AV` | Warehouse tracking log | Warehouse tracking history | Equipment Tracking add-on | Immutable `Rental Event` + `Rental Shipment Event` |
| 098 | [x] `AV` | Scanning and mobile app | Barcode and QR scanning | Equipment Tracking add-on | `barcodes.py` + `barcode_hooks.py` (add QR render option) |
| 099 | [~] `PART` | Scanning and mobile app | Mobile scanning | Equipment Tracking add-on | Built in `standalone-go-pwa`; embed Preact Scanner as Frappe Desk Page |
| 100 | [ ] `P2` | Scanning and mobile app | Simultaneous scanning | Equipment Tracking add-on | Multi-operator concurrent scan session conflict handling |
| 101 | [ ] `P2` | Scanning and mobile app | Zebra scanner support | Equipment Tracking add-on | DataWedge / HID wedge profile & Zebra printer ZPL export |
| 102 | [~] `PART` | Scanning and mobile app | RFID scanning | Equipment Tracking add-on | `rfid_tag` + `rfid_gate_scan` API live; connect physical UHF reader middleware |

### 4. Shortages and subrentals (11 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 103 | [x] `AV` | Rental shortages | Rental shortage detection | Equipment Scheduling | Sweep-line `availability.py` shortage detection |
| 104 | [ ] `P1` | Rental shortages | Rental shortage reasons | Equipment Scheduling | Explicit reason tags (booked, turnaround buffer, quarantined, hold) |
| 105 | [ ] `P1` | Rental shortages | Rental shortage actions | Equipment Scheduling | Action buttons directly on shortage rows (sub-hire, transfer, swap) |
| 106 | [ ] `P1` | Rental shortages | Rental shortage resolution methods | Equipment Scheduling | Unified resolution modal: sub-rent vs transfer vs substitute |
| 107 | [x] `CORE` | Sales shortages | Critical stock alerts | Equipment Scheduling | Native ERPNext Item Reorder Level & low-stock alerts |
| 108 | [x] `AV` | Subrentals | External subrentals | Equipment Scheduling | `Sub Hire Order` + `Partner Rental House` + Google Maps routing |
| 109 | [x] `CORE` | Subrentals | Internal inter-warehouse transfers | Equipment Scheduling | Native ERPNext `Stock Entry (Material Transfer)` |
| 110 | [x] `AV` | Subrentals | Subrental status and documents | Equipment Scheduling | `Sub Hire Order` lifecycle + PO conversion + route print |
| 111 | [x] `AV` | Subrentals | Link subrentals to purchase orders | Quoting & Invoicing add-on | `create_purchase_order_from_sub_hire` |
| 112 | [x] `AV` | Subrentals | Subrentals within projects | Equipment Scheduling Pro | `rental_project` link on `Sub Hire Order` |
| 113 | [ ] `P2` | Subrentals | Subrental reporting | Not specified | Dedicated Subrental Cost & Partner Reliability Script Report |

### 5. Quoting, invoicing and financials (48 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 114 | [x] `AV` | Financial | Project financial indicators | Quoting & Invoicing add-on | `pricing.project_financials` + `Project Cashflow` |
| 115 | [~] `PART` | Financial | Project profit and loss breakdown | Quoting & Invoicing add-on | Add sub-hire + crew + repair margin P&L breakdown card |
| 116 | [x] `AV` | Financial | Project pricing adjustments | Quoting & Invoicing add-on | Profile + discount clamping in `pricing.py` |
| 117 | [x] `CORE` | Financial | Project invoice summary | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` connections dashboard |
| 118 | [x] `AV` | Financial | Project financial conditions | Quoting & Invoicing add-on | Deposit, credit limit (`permlevel: 1`), COI/waiver fields |
| 119 | [x] `CORE` | Project quotations | Quotations | Quoting & Invoicing add-on | Native ERPNext `Quotation` |
| 120 | [x] `AV` | Project quotations | Contracts | Quoting & Invoicing add-on | Contract Print Format & signed status tracking on `Rental Project` |
| 121 | [x] `AV` | Project quotations | Online quotes | Quoting & Invoicing add-on | Customer-facing online quote review page |
| 122 | [x] `AV` | Project quotations | Digital signing | Quoting & Invoicing add-on | Canvas e-signature capture + SHA-256 timestamped acceptance |
| 123 | [x] `CORE` | Project quotations | Branded financial documents | Not specified | Native ERPNext `Letter Head` & `Print Format` |
| 124 | [x] `AV` | Project quotations | Online quote configuration | Quoting & Invoicing add-on | Configurable quote expiry, deposit prompt & terms toggles |
| 125 | [x] `CORE` | Quotation preview | Quotation preview | Quoting & Invoicing add-on | Native ERPNext Print Preview |
| 126 | [x] `CORE` | Quotation preview | Quotation layout | Quoting & Invoicing add-on | Native ERPNext Print Format Builder |
| 127 | [x] `CORE` | Quotation editor | Quotation editor | Quoting & Invoicing add-on | Native ERPNext `Quotation` form |
| 128 | [x] `CORE` | Quotation editor | Quotation document text | Quoting & Invoicing add-on | Native ERPNext `Terms and Conditions` |
| 129 | [x] `CORE` | Invoices list | Invoice list | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` list |
| 130 | [x] `CORE` | Invoices list | Invoice payment actions | Quoting & Invoicing add-on | Native ERPNext `Payment Entry` & reminders |
| 131 | [x] `CORE` | Invoices list | Invoice record actions | Quoting & Invoicing add-on | Native ERPNext Cancel / Amend / Credit Note |
| 132 | [ ] `P2` | Invoices list | Accounting and e-invoice exports | Quoting & Invoicing add-on | Country e-invoice exports (Factur-X / Peppol / UBL) |
| 133 | [x] `CORE` | Invoice editor | Invoice client details | Quoting & Invoicing add-on | Native ERPNext `Customer` address & tax IDs |
| 134 | [x] `CORE` | Invoice editor | Invoice header details | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` header |
| 135 | [x] `AV` | Invoice editor | Invoice moments and subprojects | Quoting & Invoicing add-on | Milestone/percentage invoice moments tied to project/subprojects |
| 136 | [x] `AV` | Invoice editor | Partial invoices | Quoting & Invoicing add-on | Split deposit / progress / final invoicing from one `Rental Project` |
| 137 | [x] `CORE` | Invoice editor | Extra invoice lines | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice Item` rows |
| 138 | [x] `AV` | Invoice editor | Deduct previous invoices | Quoting & Invoicing add-on | Auto-deduct prior milestone/deposit invoices on final bill |
| 139 | [x] `CORE` | Invoice editor | Invoice VAT breakdown | Quoting & Invoicing add-on | Native ERPNext `Sales Taxes and Charges` |
| 140 | [x] `CORE` | Invoice editor | Templated invoice text | Quoting & Invoicing add-on | Native ERPNext `Terms and Conditions` |
| 141 | [x] `CORE` | Invoice editor | Invoice ledger mapping | Quoting & Invoicing add-on | Native ERPNext Chart of Accounts & `Account` mapping |
| 142 | [x] `CORE` | Invoice editor | Invoice editor controls | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` form |
| 143 | [ ] `P2` | Invoice preview | Electronic invoice validation | Quoting & Invoicing add-on | Pre-send EN 16931 / Factur-X / Peppol schema validator |
| 144 | [x] `CORE` | Invoice preview | Regenerate invoice document | Quoting & Invoicing add-on | Native ERPNext PDF re-render |
| 145 | [x] `CORE` | Invoice preview | Invoice details panel | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` sidebar |
| 146 | [x] `CORE` | Invoice preview | Invoice payments and outstanding balance | Quoting & Invoicing add-on | Native ERPNext `outstanding_amount` & Payment Ledger |
| 147 | [ ] `P2` | Invoice preview | Approved platform status | Quoting & Invoicing add-on | E-invoicing clearing platform delivery status tracker |
| 148 | [x] `CORE` | Invoice preview | Linked project and client | Quoting & Invoicing add-on | Native ERPNext Connections / Links |
| 149 | [x] `AV` | To be invoiced | Pending invoice queue | Quoting & Invoicing add-on | `To Be Invoiced` queue listing billable completed projects/events |
| 150 | [x] `CORE` | Purchase orders | Supplier purchase orders | Quoting & Invoicing add-on | Native ERPNext `Purchase Order` |
| 151 | [x] `AV` | Factor groups | Multi-day rental factors | Quoting & Invoicing add-on | Configurable `Rental Factor Group` DocType (beyond 3-day week) |
| 152 | [x] `AV` | Factor groups | Default day-multiplier curve | Quoting & Invoicing add-on | Editable day-by-day pricing multiplier table (1d..30d) |
| 153 | [x] `AV` | Discount groups | Discount groups | Quoting & Invoicing add-on | Customer/category `Rental Discount Group` rules |
| 154 | [x] `AV` | Invoice moments | Invoice moment configuration | Quoting & Invoicing add-on | Reusable milestone presets (e.g. 50% booking / 50% return) |
| 155 | [x] `CORE` | Payment terms and methods | Payment terms | Quoting & Invoicing add-on | Native ERPNext `Payment Terms Template` |
| 156 | [x] `CORE` | Payment terms and methods | Payment methods | Quoting & Invoicing add-on | Native ERPNext `Mode of Payment` |
| 157 | [x] `CORE` | Payment terms and methods | Additional conditions | Quoting & Invoicing add-on | Native ERPNext `Terms and Conditions` |
| 158 | [x] `CORE` | VAT and ledgers | VAT schemes | Quoting & Invoicing add-on | Native ERPNext `Tax Rule` & `Tax Category` |
| 159 | [x] `CORE` | VAT and ledgers | VAT classes | Quoting & Invoicing add-on | Native ERPNext `Item Tax Template` |
| 160 | [x] `CORE` | VAT and ledgers | Ledgers | Quoting & Invoicing add-on | Native ERPNext `Chart of Accounts` |
| 161 | [x] `CORE` | VAT and ledgers | Financial number series | Quoting & Invoicing add-on | Native ERPNext `Naming Series` |

### 6. Maintenance, repairs and inspections (11 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 162 | [x] `AV` | Repairs | Repair tracking | Not specified | `Gear Maintenance Ticket` lifecycle |
| 163 | [x] `AV` | Repairs | Report damaged equipment | Not specified | `Damage` event auto-creates maintenance ticket |
| 164 | [ ] `P1` | Repairs | Usability during repair | Not specified | Add `usable_during_repair` toggle (rentable vs quarantined) |
| 165 | [x] `AV` | Repairs | Customer billing for damage | Not specified | `billable_to_customer` + `repair_cost` flow to invoice |
| 166 | [ ] `P1` | Repairs | Repair documents | Not specified | Printable Repair Report / Supplier RMA PDF format |
| 167 | [x] `AV` | Periodic inspections | Periodic inspection configuration | Equipment Scheduling Pro | `Bench QC Template` + `inspection_interval_days` |
| 168 | [x] `AV` | Inspections | Inspection log | Not specified | `Bench QC Record` audit trail |
| 169 | [ ] `P1` | Equipment to inspect | Inspection queue and bulk inspection | Not specified | Due-soon Inspection Queue + bulk pass/fail action |
| 170 | [ ] `P1` | Lost equipment | Lost equipment tracking | Not specified | Dedicated Lost Gear recovery/write-off workflow (Missing → Found/Billed) |
| 171 | [x] `CORE` | Inventory counts | Stocktaking | Not specified | Native ERPNext `Stock Reconciliation` |
| 172 | [ ] `P1` | Maintenance reporting | Repair history report | Not specified | Dedicated Repair History & Cost-by-SKU Script Report |

### 7. Contacts, CRM and communication (19 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 173 | [x] `CORE` | Contacts list | Contact directory | Not specified | Native ERPNext `Customer`, `Supplier`, `Contact` |
| 174 | [x] `CORE` | Contacts list | Contact record tabs | Not specified | Native ERPNext `Contact` / `Customer` tabs |
| 175 | [x] `CORE` | Data | Contact addresses | Not specified | Native ERPNext `Address` |
| 176 | [x] `CORE` | Data | Contact financial identifiers | Not specified | Native ERPNext VAT/Tax ID/SIRET fields |
| 177 | [ ] `P2` | Data | Contact travel information | Not specified | Optional travel/access notes on `Contact` |
| 178 | [x] `CORE` | Data | Linked contact records | Not specified | Native ERPNext Dynamic Links |
| 179 | [ ] `P2` | Data | Automatic project notes | Not specified | Customer-level notes auto-copied onto new `Rental Project` |
| 180 | [x] `AV` | Data | Customer discount groups | Quoting & Invoicing add-on | Link `Rental Discount Group` onto `Customer` |
| 181 | [x] `AV` | Contact persons | Contact persons | Not specified | `Project Client Contact` child table |
| 182 | [x] `CORE` | Payment | Contact payment settings | Quoting & Invoicing add-on | Native ERPNext `Customer.payment_terms` |
| 183 | [ ] `P2` | Electronic invoicing | Contact electronic invoicing settings | Quoting & Invoicing add-on | Peppol/e-invoice endpoint ID on `Customer` |
| 184 | [x] `CORE` | History log | Contact history | History Logs add-on | Native Frappe `Version` & `Communication` |
| 185 | [x] `CORE` | Salutations and extra fields | Custom salutations | Not specified | Native Frappe `Salutation` DocType |
| 186 | [x] `CORE` | Salutations and extra fields | Extra input fields | Not specified | Native Frappe `Customize Form` / `Custom Field` |
| 187 | [x] `CORE` | Communication log | Communication log | Not specified | Native Frappe `Communication` timeline |
| 188 | [x] `CORE` | Emails sent | Sent email log | Not specified | Native Frappe `Email Queue` |
| 189 | [x] `CORE` | Notes received | Received notes | Not specified | Native Frappe `Comment` / `Communication` |
| 190 | [x] `AV` | Notes received | Email notes integration | Not specified | `rmamail.py` + `integrations/gmail-addon/` |
| 191 | [x] `CORE` | Email templates | Configurable email templates | Not specified | Native Frappe `Email Template` |

### 8. Vehicles, tasks and internal staff (22 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 192 | [ ] `P1` | Vehicle records | Fleet records | Not specified | Add `Rental Vehicle` DocType (payload kg, plate, MOT/service due) |
| 193 | [ ] `P1` | Vehicle records | Vehicle timeline | Not specified | Vehicle allocation Gantt strip linked to `Gear List` & sub-hire runs |
| 194 | [x] `AV` | Transport planning | Project and warehouse transport | Not specified | `routing.py` + `plan_sub_hire_route` (extend to client delivery runs) |
| 195 | [x] `CORE` | Kanban board | Task Kanban board | Not specified | Native Frappe Kanban View on `Task` |
| 196 | [x] `CORE` | Kanban board | Department and project boards | Not specified | Native Frappe filtered Kanban boards |
| 197 | [x] `CORE` | Kanban board | Task details | Not specified | Native ERPNext `Task` fields & comments |
| 198 | [x] `CORE` | Kanban board | Custom task statuses | Not specified | Native Frappe Workflow / Status options |
| 199 | [x] `CORE` | Internal staff records | Internal staff directory | Not specified | Native Frappe `User` / ERPNext `Employee` |
| 200 | [x] `CORE` | Internal staff records | Internal staff profile | Not specified | Native Frappe `User` / `Employee` profile |
| 201 | [x] `CORE` | Internal staff records | Internal staff profile tabs | Not specified | Native ERPNext `Employee` tabs |
| 202 | [~] `PART` | Internal staff records | Internal staff personal schedule | Not specified | `Rental Crew Assignment` exists; add personal calendar view |
| 203 | [x] `CORE` | Internal time registration | Time registration | Not specified | Native ERPNext `Timesheet` |
| 204 | [x] `AV` | Internal time registration | Planned activities | Not specified | `Rental Crew Assignment` + `Rental Call Sheet` |
| 205 | [x] `CORE` | Internal time registration | Internal leave requests | Not specified | Native Frappe HR / `Leave Application` (optional HRMS) |
| 206 | [x] `CORE` | User roles | User roles and permissions | Not specified | Native Frappe Role & DocType Permissions + `install.py` |
| 207 | [x] `AV` | User roles | Default, Office and Poweruser permission matrix | Not specified | `ROLE_MATRIX` + `Availability Viewer` + `permlevel: 1` |
| 208 | [x] `CORE` | User roles | Granular module permissions | Not specified | Native Frappe Module Profile & `permission_query_conditions` |
| 209 | [x] `CORE` | Teams | Teams | Not specified | Native Frappe `User Group` |
| 210 | [x] `CORE` | Dashboards and widgets | Multiple custom dashboards | Not specified | Native Frappe `Dashboard` & `Workspace` |
| 211 | [ ] `P2` | Dashboards and widgets | Revenue chart widget | Not specified | Add Revenue Dashboard Chart to `AV Rental` workspace |
| 212 | [x] `CORE` | Dashboards and widgets | Open quotations widget | Quoting & Invoicing add-on | Native ERPNext `Quotation` Number Card |
| 213 | [x] `CORE` | Dashboards and widgets | Invoice status widget | Quoting & Invoicing add-on | Native ERPNext `Sales Invoice` Number Card |

### 9. Statistics, integrations and configuration (46 features)

| # | Status | Sub-View | Feature | Plan / Add-On | Mapping / Notes |
| ---: | --- | --- | --- | --- | --- |
| 214 | [x] `CORE` | Statistics list | Saved statistics | Not specified | Native Frappe Saved Reports |
| 215 | [x] `CORE` | Statistics list | Custom report builder | Not specified | Native Frappe Report Builder |
| 216 | [x] `AV` | Report types | Projects per account manager | Not specified | `Project Management by Person` Script Report |
| 217 | [ ] `P2` | Report types | Projects per project type | Not specified | Add once `Rental Project Type` (P1) lands |
| 218 | [x] `AV` | Report types | Rental equipment reports | Not specified | `Fleet Utilization and ROI` + `Effective On Hire` |
| 219 | [x] `CORE` | Report types | Sales equipment reports | Not specified | Native ERPNext `Sales Analytics` |
| 220 | [ ] `P2` | Report types | Subrental reports | Not specified | Dedicated Subrental Analytics Script Report |
| 221 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment report | Not specified | Dedicated Revenue by Rental Equipment Script Report |
| 222 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — List | Not specified | Part of Revenue by Rental Equipment report suite |
| 223 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Chart | Not specified | Part of Revenue by Rental Equipment report suite |
| 224 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Filters | Not specified | Part of Revenue by Rental Equipment report suite |
| 225 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Columns | Not specified | Part of Revenue by Rental Equipment report suite |
| 226 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Data | Not specified | Part of Revenue by Rental Equipment report suite |
| 227 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Date range | Not specified | Part of Revenue by Rental Equipment report suite |
| 228 | [ ] `P2` | Revenue rental equipment | Revenue rental equipment — Export | Not specified | Part of Revenue by Rental Equipment report suite |
| 229 | [ ] `P2` | Accounting | QuickBooks | Quoting & Invoicing add-on | Optional external export/connector (not needed when ERPNext is ledger) |
| 230 | [ ] `P2` | Accounting | Xero | Quoting & Invoicing add-on | Optional external export/connector (not needed when ERPNext is ledger) |
| 231 | [ ] `P2` | Accounting | Exact Online | Quoting & Invoicing add-on | Optional external export/connector (not needed when ERPNext is ledger) |
| 232 | [x] `CORE` | API and automation | Scoped REST API tokens | Not specified | Native Frappe API Key / API Secret per User |
| 233 | [x] `CORE` | API and automation | Legacy API token | Not specified | Native Frappe Token Auth |
| 234 | [x] `CORE` | API and automation | Webhooks | Not specified | Native Frappe `Webhook` DocType |
| 235 | [ ] `P2` | API and automation | Zapier | Not specified | Expose documented REST webhook recipes for Zapier/n8n |
| 236 | [x] `CORE` | API and automation | Developer information | Not specified | Native Frappe REST API docs |
| 237 | [ ] `P1` | Customer-facing tools | Webshop plugin | Not specified | Embeddable wish-list / RFQ intake widget |
| 238 | [ ] `P1` | Customer-facing tools | Customer rental requests | Not specified | Portal RFQ intake creating `2nd Hold` |
| 239 | [x] `AV` | Customer-facing tools | Online quotes and digital signing | Quoting & Invoicing add-on | Client portal quote approval + canvas e-signature |
| 240 | [ ] `P1` | Customer-facing tools | Webshop product settings | Not specified | Publish/online-rate toggles on `Gear Product Reference` |
| 241 | [ ] `P2` | AI and Rentman Labs | AI features | Not specified | Optional AI description/spec helper |
| 242 | [ ] `P2` | AI and Rentman Labs | Rentman Labs — Smart imports | Not specified | Guided PDF/spreadsheet gear-list importer |
| 243 | [x] `CORE` | Documents and communication | Document templates | Not specified | Native Frappe `Print Format` |
| 244 | [x] `CORE` | Documents and communication | Document template types and counts | Not specified | Native Frappe `Print Format` library |
| 245 | [x] `CORE` | Documents and communication | Letterhead | Not specified | Native ERPNext `Letter Head` |
| 246 | [x] `CORE` | Documents and communication | Email templates | Not specified | Native Frappe `Email Template` |
| 247 | [x] `CORE` | Company and workspace | Company details | Platform (Organize) | Native ERPNext `Company` |
| 248 | [x] `CORE` | Company and workspace | Time and location | Not specified | Native Frappe `System Settings` |
| 249 | [ ] `P1` | Company and workspace | Important days | Not specified | Holiday/blackout calendar excluding non-working days from turnaround & billing |
| 250 | [x] `CORE` | Company and workspace | Display settings | Not specified | Native Frappe `System Settings` & User defaults |
| 251 | [x] `CORE` | Company and workspace | Keyboard shortcuts | Not specified | Native Frappe Desk shortcuts |
| 252 | [x] `CORE` | Company and workspace | Extra input fields | Not specified | Native Frappe `Customize Form` / `Custom Field` |
| 253 | [x] `AV` | Company and workspace | Implementation Guide | Not specified | `AV Rental Settings` onboarding preset + `docs/` |
| 254 | [x] `AV` | Operational settings | Warehouse and task settings | Not specified | `AV Rental Settings` turnaround rules + ERPNext `Stock Settings` |
| 255 | [x] `CORE` | Operational settings | Financial settings | Quoting & Invoicing add-on | Native ERPNext `Accounts Settings` |
| 256 | [x] `CORE` | Operational settings | Number series | Not specified | Native Frappe `Document Naming Settings` |
| 257 | [x] `CORE` | Data administration | History logs | History Logs add-on | Native Frappe `Version` & `Activity Log` |
| 258 | [x] `CORE` | Data administration | Backups | Not specified | Native Frappe `bench backup` & Scheduled Backups |
| 259 | [ ] `P2` | Data administration | Empty database | Not specified | Optional CLI reset/seed helper for demo tenants |
