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
| **4. Deposits & Credit** | Automated credit limit enforcement & Stripe/pre-auth card holds | Booqable, Point of Rental | **Planned** | Integrate with ERPNext `Customer.credit_limits` + payment gateway |
| **5. QC & Chain of Custody** | Handoff sign-off name & timestamp on `Gear List` | Cheqroom, Current RMS | **Implemented (Core)** | `handoff_signed_by`, `handoff_signed_at`, `record_handoff_signoff` |
| **5. QC & Chain of Custody** | Structured per-item-type pre-dispatch / return QC checklists & photo evidence attachments | Cheqroom, Point of Rental | **Planned** | Reusable checklist templates per `Gear Item Type` |
| **5. QC & Chain of Custody** | Drawn e-signature pad (canvas) + PDF dispatch/return note | Rentman, Booqable | **Planned** | Requires customer/driver tablet UI & PDF print format |
| **6. Multi-Warehouse & Logistics** | Inter-branch stock transfer balancing & regional fleet pools | Flex, Point of Rental | **Planned** | Build on ERPNext `Stock Entry` (`Material Transfer`) |
| **6. Multi-Warehouse & Logistics** | Truck pack optimization, 3D load diagrams & transport routing | Rentman, Locasyst | **Planned** | Out of initial dry-hire scope |
| **7. Crew & Production** | Crew scheduling, certifications, call sheets, day rates & travel sheets | Rentman, Current RMS | **Planned** | Can extend ERPNext `Employee` / `Project` if scope expands |
| **7. Crew & Production** | Late-return & overdue automatic email/SMS alerts | Booqable, Current RMS | **Planned** | Daily scheduler job + Frappe `Notification` |
| **8. Client Portal & API** | Client self-service quote approval, COI upload & online checkout | Booqable, Current RMS, Cheqroom | **Planned** | Public-facing Frappe Portal with strict tenant/customer isolation |
| **8. Client Portal & API** | Sub-hire RFQ emails & partner availability sharing | Rentman, Flex | **Planned** | Build on `Sub Hire Order` + ERPNext `Request for Quotation` |
| **8. Client Portal & API** | RFID bulk-scan gate integration | Point of Rental, Flex | **Planned** | Hardware-dependent; complements existing Code128/QR engine |

## Recommended Next Implementation Order

1. **Automated Overdue & COI Expiry Notifications** (daily Frappe scheduler + email digests).
2. **Per-Item-Type QC Checklists & Photo Evidence** on checkout/check-in (e.g., lens glass check, battery cycle count, drone prop check).
3. **Customer Credit Limit Gate** hooking into ERPNext's native `Customer.credit_limits` inside `compliance.assess_project_compliance`.
4. **Printable PDF Dispatch / Return Notes & ATA Carnet Print Format** (Frappe Jinja Print Formats).
5. **Multi-Branch Warehouse Availability Matrix** for cross-depot balancing.
