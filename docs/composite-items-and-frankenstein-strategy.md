# Composite Items & "Frankenstein Kit" Strategy

Rental houses constantly manage two distinct kinds of kits:

| Concept | Example | Visible on Gear List & Quotation? |
| --- | --- | --- |
| **Customer-Facing `Gear Kit`** | *4-Way Moving Wash Flightcase* (`WASH-AURA ×4`, clamps, safety bonds) | **Yes** — expands into visible `Rental Line`s. |
| **Internal Composite Unit (`Rental Unit`)** | *ARRI SkyPanel S60-C* (`LED Panel Head` + `PSU / Ballast` + `Head Cable` + `Diffuser`) | **No (hidden by default)** — booked and billed as 1 single `LT-ARRI-S60C` line. |

## Why internal sub-components stay hidden during normal planning

When booking 10× SkyPanel S60-Cs, producers and rental desk staff do **not** want 40 noisy rows cluttering the `Gear List`, `Quotation`, or `Warehouse Pull Sheet`. Every healthy unit stays collapsed into one SKU line.

Behind the scenes, each physical unit is a `Rental Unit` carrying its internal `Rental Unit Component` rows (seeded automatically from `Gear Product Reference.assembly_components` / `COMPOSITE_ASSEMBLIES`), each with:
- `role_code` (`HEAD`, `PSU`, `DIM`, `CBL`, `BODY`, `EVF`, etc.)
- `component_serial_no` (e.g. `S60C-01-HEAD`, `S60C-01-PSU`)
- `component_barcode` (`AVR-CMP-<SERIAL>-<ROLE><IDX>-<CHK>`, auto-generated Code 128B)
- `home_unit` (original parent unit serial — **never overwritten** when swapped)
- `condition` (`Operational`, `Faulty`, `Missing`, `In Repair`)

## The Frankenstein Kit Rescue Workflow

Suppose two SkyPanel S60-C units come back damaged:
- **`S60C-01`**: `LED Panel Head` = Operational, `PSU / Ballast` = **Faulty**
- **`S60C-02`**: `LED Panel Head` = **Faulty**, `PSU / Ballast` = Operational

Without composite tracking, **2 units** are quarantined and unavailable.

With `av_rental/assemblies.py`:
1. **Detect:** Clicking **Find Frankenstein Candidates** on either unit (or calling `av_rental.api.frankenstein_candidates("LT-ARRI-S60C")`) scans all non-`Ready` units for that Item and confirms **1 complete working unit can be recovered**.
2. **Assemble:** Clicking **Assemble Frankenstein Unit** executes `assemble_frankenstein_unit(host="S60C-01", donors=["S60C-02"])`:
   - Working `PSU` (`S60C-02-PSU`) moves onto `S60C-01` while keeping `home_unit = "S60C-02"`.
   - Faulty `PSU` (`S60C-01-PSU`) parks onto donor carcass `S60C-02` alongside faulty `S60C-02-HEAD`.
   - `S60C-01` becomes **`Ready`**, **`is_frankenstein = 1`**, with provenance summary:
     `FRANKENSTEIN: LED Panel Head (S60C-01-HEAD) + Power Supply / Ballast (S60C-02-PSU from S60C-02) + Head-to-PSU Feeder Cable (S60C-01-CBL)`.
   - `S60C-02` becomes **`Donor / Quarantined`** holding the two faulty parts for repair.
   - Fleet outage drops from **2 units → 1 unit**.
3. **Selective Visibility on Checkout / Pull Sheet:**
   - Normal intact units keep `Rental Line.assigned_frankenstein_note` **blank and hidden**.
   - As soon as a worker scans or assigns `S60C-01` during checkout, the **Scanner Modal**, **`Rental Line`**, and **`Warehouse Pull Sheet`** display the exact mismatched serial provenance so the warehouse knows which borrowed driver/head belongs to which unit.
4. **Restore After Repair:**
   - Once `S60C-01`'s PSU returns from service, clicking **Restore to Home Units** (`restore_frankenstein_unit("S60C-01")`) automatically returns `S60C-02-PSU` back to `S60C-02`, clearing `is_frankenstein` and returning both units to clean baseline provenance.

## Automatic Barcode Strategy

Every item, serialized unit, sub-component, and gear list gets a deterministic Mod-36 checksum barcode automatically on save (`av_rental/barcodes.py` + `barcode_hooks.py`):

| Entity | Format | Example |
| --- | --- | --- |
| ERPNext `Item` | `AVR-ITM-<ITEM_CODE>-<CHK>` | `AVR-ITM-LT-ARRI-S60C-4` |
| `Serial No` / `Rental Unit` | `AVR-SER-<SERIAL>-<CHK>` | `AVR-SER-S60C-01-K` |
| Sub-Component (`PSU`, `HEAD`, `DIM`, `CBL`) | `AVR-CMP-<SERIAL>-<ROLE><IDX>-<CHK>` | `AVR-CMP-S60C-01-PSU1-7` |
| `Gear List` (Truck / Case / Pack) | `AVR-LST-<LIST_ID>-<CHK>` | `AVR-LST-GL-2026-00001-M` |

Standard manufacturer UPC/EAN/Code128 barcodes and raw serial numbers continue to scan directly without modification.
