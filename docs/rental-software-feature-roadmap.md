# Gear Rental Software Feature Benchmark & Roadmap

Comparison of features across leading AV, cinema, lighting, and equipment rental platforms (**Rentman**, **Current RMS**, **Flex Rental Solutions**, **Locasyst**, **Booqable**, **Point of Rental**, **Cheqroom**) mapped to `AV_Rental`.

## Status Legend

- **Implemented** — Built in `apps/av_rental` with unit tests and Desk UI.
- **Implemented (Core)** — Pure engine + DocType/API/UI live now; deeper automation planned next.
- **Planned** — Recommended next-phase feature not yet implemented.

## Feature Benchmark Matrix

| Pillar | Industry Capability | Comparable Tools | AV_Rental Status | Implementation / Notes |
| --- | --- | --- | --- | --- |
| **Core Planning** | Nested gear lists (Show → Truck → Zone → Case) | Rentman, Flex, Locasyst | **Implemented** | `Gear List` tree + subtree-scoped actions |
| **Core Planning** | Temporary holds (1st / 2nd pencil, challenge window, auto-expiry) | Rentman, Current RMS | **Implemented** | `Rental Hold`, `holds.py`, hourly expiry scheduler |
| **Core Planning** | Append-only hire event log (Issue / Partial Return / Extend / Damage / Missing / Found) | Custom differentiator | **Implemented** | Immutable `Rental Event` |
| **Core Planning** | Composite kits with hidden sub-components & Frankenstein rescue | Flex, Rentman | **Implemented** | `assemblies.py`, `Rental Unit`, `141` atomized SKUs |
| **Core Planning** | Automatic Code128 barcodes & USB/camera scanning | Current RMS, Cheqroom, Booqable | **Implemented** | `barcodes.py`, `barcode_hooks.py`, `gear_list.js` |
| **1. Compliance & Insurance** | Certificate of Insurance (COI) policy, expiry & coverage-vs-replacement check | Current RMS, Point of Rental, Booqable | **Implemented (Core)** | `compliance.py` (`evaluate_coi`), `Rental Project` fields, dispatch gate |
| **1. Compliance & Insurance** | Loss & Damage Waiver (% of baseline hire) | Point of Rental, Booqable | **Implemented (Core)** | `damage_waiver_pct` auto-billed on draft `Sales Invoice` |
| **1. Compliance & Insurance** | ATA Carnet / Customs Manifest export (non-consumables, origin country, serials, declared value) | Flex, Rentman | **Implemented (Core)** | `compliance.py` (`build_carnet_manifest`), printable Desk view |
| **2. Safety & Maintenance** | PAT electrical testing, lens collimation, drone airworthiness & calibration schedules | Cheqroom, Rentman, Point of Rental | **Implemented (Core)** | `Rental Unit` inspection fields, `record_unit_inspection`, auto-quarantine on fail |
| **2. Safety & Maintenance** | Vehicle / Flightcase max payload (kg) overweight guard | Rentman, Locasyst | **Implemented (Core)** | `Gear List.max_payload_kg`, `evaluate_vehicle_payload`, dispatch warning/block |
| **2. Safety & Maintenance** | Repair & quarantine tickets linked to damage events | Rentman, Current RMS, Cheqroom | **Implemented** | `Gear Maintenance Ticket` |
| **3. Analytics & Fleet ROI** | Fleet utilization %, prorated revenue, ROI %, payback months & buy-vs-sub-hire signals | Current RMS, Point of Rental, Cheqroom | **Implemented (Core)** | `utilization.py`, `Fleet Utilization and ROI` Script Report |
| **3. Analytics & Fleet ROI** | Per-project cashflow, receivables, sub-hire & repair costs | Rentman, Current RMS | **Implemented** | `Project Cashflow` Script Report |
| **3. Analytics & Fleet ROI** | Cross-project missing & overdue tracker with client POs/contacts | Flex, Cheqroom | **Implemented** | `Missing and Overdue Gear` Script Report |
| **3. Analytics & Fleet ROI** | Per-person workload (Sales / Warehouse / Workshop) | Rentman, Current RMS | **Implemented** | `Project Management by Person` Script Report |
| **4. Deposits & Credit** | Security deposit / retainer tracking & dispatch block | Booqable, Point of Rental | **Implemented (Core)** | `security_deposit_required/received`, `deposit_status`, `evaluate_deposit` |
| **4. Deposits & Credit** | Customer credit limit enforcement & delegated pre-auth card holds | Booqable, Point of Rental | **Implemented (Core)** | `compliance.EvaluateCredit`, `credit_limit`/`open_receivables`, plus zero-PCI Stripe manual-capture `deposit_holds` (`option2-go`, migration `004`) |
| **5. QC & Chain of Custody** | Handoff sign-off name & timestamp on `Gear List` | Cheqroom, Current RMS | **Implemented (Core)** | `handoff_signed_by`, `handoff_signed_at`, `record_handoff_signoff` |
| **5. QC & Chain of Custody** | Structured per-item-type pre-dispatch / return QC checklists & photo evidence | Cheqroom, Point of Rental | **Implemented (Core)** | `qc_templates`, `qc_records`, auto-quarantine/ticket on fail, and magic-byte-verified external photo storage (`evidence_refs`, zero DB blobs) (`option2-go`) |
| **5. QC & Chain of Custody** | Drawn e-signature pad (canvas) + archival PDF dispatch/quote/carnet/call-sheet notes | Rentman, Booqable | **Implemented (Core)** | Touch `SignaturePad`, `printDocs.ts`, and pure-Go archival PDF 1.4 generator (`pdfdoc`, SHA-256 `X-Document-SHA256`) (`option2-go`) |
| **6. Multi-Warehouse & Logistics** | Inter-branch stock transfer balancing & regional fleet pools | Flex, Point of Rental | **Implemented (Core)** | `depots` & `stock_transfers` (`/api/v1/depots`, `/api/v1/transfers`), atomic depot stock movement on `Received` (`option2-go`) |
| **6. Multi-Warehouse & Logistics** | Truck pack optimization, 3D load diagrams & transport routing | Rentman, Locasyst | **Planned** | Out of initial dry-hire scope |
| **7. Crew & Production** | Zero-PII crew & driver scheduling, overlap conflicts, certifications & call sheets | Rentman, Current RMS | **Implemented (Core)** | `crew_assignments` (`certifications`) + `call_sheets` + Call Sheet PDF export (`option2-go`) |
| **7. Crew & Production** | Late-return, COI expiry, PAT due, expiring hold & pending QC alerts + outbound dispatch | Booqable, Current RMS | **Implemented (Core)** | Live `/api/v1/alerts`, `POST /api/v1/alerts/dispatch`, signed webhook `notify.Dispatcher` & `notifications_outbox` (`option2-go`) |
| **8. Client Portal & API** | Client self-service quote approval, COI document upload, RFQ Wish List & PA passes | Booqable, Current RMS, Cheqroom | **Implemented (Core)** | Phase 4 `/rfq` (forced `2nd Hold`), `/portal/{token}`, and direct COI PDF/image upload (`option2-go`) |
| **8. Client Portal & API** | Sub-hire lifecycle tracking, shortage-to-sub-hire & outbound RFQ dispatch | Rentman, Flex | **Implemented (Core)** | `/api/v1/projects/{id}/availability`, `PATCH /api/v1/sub-hires/{id}`, `POST /api/v1/sub-hires/{id}/rfq` (`option2-go`) |
| **8. Client Portal & API** | Reusable Gear Kits explosion & serialized unit creation/component toggle | Rentman, Flex, ERPNext | **Implemented (Core)** | `gear_kits` (`/api/v1/kits`), `add-kit`, `POST /api/v1/units`, `PATCH /api/v1/units/{id}/components`, batch `/api/v1/barcodes/labels` (`option2-go`) |
| **8. Client Portal & API** | RFID bulk-scan gate bridge | Point of Rental, Flex | **Implemented (Core)** | EPC `rfid_tag` fields on units/components + `POST /api/v1/scan/rfid-gate` burst deduplication, quarantine/Frankenstein flags & idempotent bulk events (`option2-go`) |

## Remaining Out-of-Scope / Future Work

1. **Full Rentman 259-Feature Parity Backlog** — unpacked from `rental-house-package.zip` into [docs/rentman-reference/](rentman-reference/README.md) and tracked 1-to-1 in **[docs/rentman-parity-todo.md](rentman-parity-todo.md)**:
   - **60** implemented in `apps/av_rental` + **96** native in **ERPNext v16 / Frappe Core** = **156 / 259 (60.2%) covered today**.
   - **15** partial (engine/DocType exists, needs Desk UI wiring).
   - **32 P0** (Warehouse Day Board, Subprojects, Planning vs Usage Periods, Factor/Discount Groups, Invoice Moments/Partial/Deduct Invoicing, Online Quotes & Digital Signing, Smart Suggestions, Temp Items, Comment Lines, Seals).
   - **28 P1** (Shortage Resolution Workbench, Inspection Queue & Bulk Inspection, Lost Equipment, Repair Documents, Usability During Repair, Fleet Vehicles & Timeline, Project Templates/Types/Important Days, Customer RFQ Webshop Intake).
   - **28 P2** (Revenue by Rental/Subrental/Project Type Reports, E-Invoicing Factur-X/Peppol, External Accounting Connectors, Zebra/RFID Hardware Bridge, AI Spec Fill-In).
2. **Physical RFID Reader Vendor Middleware** (connect hardware antenna reader HTTP webhooks to `av_rental.api.rfid_gate_scan`).
3. **Production Provider Credentials** (configure webhook URLs, Stripe pre-auth keys, and private file storage).
