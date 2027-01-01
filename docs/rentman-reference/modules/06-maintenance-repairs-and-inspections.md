# 06 — Maintenance, repairs and inspections

The Maintenance menu contains Repairs, Inspections, Equipment to inspect, Lost equipment and Inventory counts. Maintenance information also appears on individual equipment records.

[Back to package overview](../README.md)

## Contents

1. Maintenance — Repairs
2. Maintenance — Periodic inspections
3. Maintenance — Inspections
4. Maintenance — Equipment to inspect
5. Maintenance — Lost equipment
6. Maintenance — Inventory counts
7. Maintenance — Maintenance reporting

## 1. Maintenance — Repairs

### Repair tracking

Repairs tracks damaged equipment and the repair workflow. Repairs are recorded per serial number.

**Reference:** RM-162 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Serial number
- Repair

**Configuration and dependencies:**

- Each equipment item has a Repairs tab.
- Warehouse tracking log includes repair history.

### Report damaged equipment

Damaged equipment can be flagged, including directly from the mobile app during check-in.

**Reference:** RM-163 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Flag damaged equipment**, **Mark all as defective**

### Usability during repair

A repair has a flag indicating whether the equipment remains usable during the repair.

**Reference:** RM-164 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Usable during repair

**Configuration and dependencies:**

- Equipment out for repair is one of the recorded reasons for a rental shortage.

### Customer billing for damage

The rental house can choose whether to bill damage to the customer.

**Reference:** RM-165 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Bill damage to customer

### Repair documents

Documents can be created for repairs.

**Reference:** RM-166 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Create document**

## 2. Maintenance — Periodic inspections

### Periodic inspection configuration

Periodic inspections are available in Equipment Scheduling Pro. Each equipment item has a Periodic inspections tab. Examples were a rigging inspection every 6 months and yearly cleaning.

**Reference:** RM-167 · **Plan:** Equipment Scheduling Pro · **Verified live:** yes

**Fields, columns or values:**

- Active
- Name
- Period
- Frequency
- Description

## 3. Maintenance — Inspections

### Inspection log

Inspections records completed or registered equipment inspections.

**Reference:** RM-168 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Inspections

## 4. Maintenance — Equipment to inspect

### Inspection queue and bulk inspection

Equipment to inspect lists equipment awaiting inspection. Multiple selected serial numbers can be inspected together.

**Reference:** RM-169 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Serial numbers

**Actions:** **Select serial numbers**, **Bulk inspect selected serial numbers**

## 5. Maintenance — Lost equipment

### Lost equipment tracking

Lost equipment tracks missing items and links them to the relevant equipment and project.

**Reference:** RM-170 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Equipment item
- Project

**Actions:** **Mark as found**, **Open item**, **Open project**, **Mark all as lost**

**Configuration and dependencies:**

- The warehouse booking column menu can mark all equipment as lost.
- Project document templates include a lost-equipment template.

## 6. Maintenance — Inventory counts

### Stocktaking

Inventory counts supports stocktaking per location.

**Reference:** RM-171 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Stock location

**Actions:** **Count inventory**

**Configuration and dependencies:**

- Count inventory is available from the equipment list's additional actions menu.
- Each equipment item has an Inventory counts tab.

## 7. Maintenance — Maintenance reporting

### Repair history report

Statistics includes a Repair history report under Rental equipment.

**Reference:** RM-172 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Repair history

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Flag damaged equipment, for example from the mobile app during a warehouse return.
2. Track the repair against the serial number and indicate whether the item is usable during repair.
3. Decide whether to bill the damage to the customer, and create repair documents if needed.
4. Use periodic inspections to identify equipment requiring inspection, then bulk-inspect selected serial numbers from Equipment to inspect.
5. Track missing items in Lost equipment and mark them as found when recovered.
6. Perform inventory counts for each stock location.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Serial numbers | Identify the individual units used for repairs and inspections. |
| Warehouse | Provides the check-in point at which damage can be reported. |
| Rental shortages | Identifies shortages caused by equipment being out for repair. |
| Stock locations | Define the locations for inventory counts. |

## Details not recorded

- The complete set of repair statuses and repair fields was not recorded.
- The inventory count procedure, including how discrepancies are applied, was not recorded.
- The licensing tier for each maintenance feature was not recorded.
- The fields recorded for an individual completed inspection were not recorded.
