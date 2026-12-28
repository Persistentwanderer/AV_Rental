# 03 — Warehouse and tracking

The Warehouse module supports preparation, dispatch and return of equipment. Its navigation contains Warehouse, Combinations, Cross-docking overview and Warehouse tracking log.

[Back to package overview](../README.md)

## Contents

1. Warehouse — Day board
2. Warehouse — Book and Packing list
3. Warehouse — Combinations
4. Warehouse — Cross-docking overview
5. Warehouse — Warehouse tracking log
6. Warehouse — Scanning and mobile app

## 1. Warehouse — Day board

### Warehouse day board

The day board presents warehouse activity for Today or Tomorrow.

**Reference:** RM-073 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Today
- Tomorrow

**Actions:** **Switch between Today and Tomorrow**

### Warehouse status columns

Projects on the day board are arranged in status columns.

**Reference:** RM-074 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Confirmed
- Prepped
- On location
- Expected back
- Delayed

### Warehouse status configuration

Warehouse statuses are customisable. The configured statuses are Confirmed, Prepped, On location and Returned. The day board also displayed Expected back and Delayed columns.

**Reference:** RM-075 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Confirmed
- Prepped
- On location
- Returned

**Configuration and dependencies:**

- Configured through Warehouse statuses.

### Locked and reorderable warehouse statuses

Only Prepped can be reordered in the warehouse status configuration. Confirmed, On location and Returned are locked.

**Reference:** RM-076 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Confirmed — locked
- Prepped — reorderable
- On location — locked
- Returned — locked

### Transports timeline

The day board includes a Transports timeline showing transport activity.

**Reference:** RM-077 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Transports

**Configuration and dependencies:**

- Related to project Transport planning and Vehicles.

### Scheduled crew timeline

The day board includes a Scheduled crew timeline, giving warehouse staff visibility of the people scheduled for the day.

**Reference:** RM-078 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Scheduled crew

### Project warehouse actions

Each project on the day board provides access to its packing list, notes and booking.

**Reference:** RM-079 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Packing list**, **Notes**, **Book**

### Scan return

Scan return is available on the warehouse day board for processing returned equipment.

**Reference:** RM-080 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Scan return**

## 2. Warehouse — Book and Packing list

### Digital packing lists

Digital packing lists guide warehouse preparation. Projects can generate packing slips as documents.

**Reference:** RM-081 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Packing list
- Notes

**Actions:** **Packing list**, **Book**

### Scan code input and sound toggle

The booking toolbar has a Scan code field with a scan icon and a sound toggle, alongside a search field.

**Reference:** RM-082 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Scan code
- Search

**Actions:** **Scan**, **Toggle scan sound**, **Search**

### Subrent filter

The booking toolbar filters equipment by ownership.

**Reference:** RM-083 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- All equipment
- Only own equipment

**Actions:** **Filter by subrent**

### Bulk booking

Warehouse booking supports booking items in bulk.

**Reference:** RM-084 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Bulk booking**

### Book everything

The booking screen displays two status columns, for example Confirmed and Prepped. Each column has Book everything and an arrow to move equipment.

**Reference:** RM-085 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Status column

**Actions:** **Book everything**, **Move arrow**

### Packing list column menu

Each booking column has a more menu with display actions and bulk operations.

**Reference:** RM-086 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Expand virtual combinations**, **Collapse all groups**, **Mark as delayed**, **Enter additional equipment**, **Mark all as defective**, **Mark all as lost**, **Empty all combinations**, **Ignore all in packing list status**, **Create slips for serialized physical combinations**, **Go to warehouse tracking log**

### Packing list item menu

Each item has a more menu for notes, changes and navigation.

**Reference:** RM-087 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Edit note**, **Show image**, **Remove from project**, **Ignore in packing list status**, **Split**, **Plan alternative**, **Open equipment**

### Combination and case packing

Items are grouped with booked/planned counters and have scan and QR buttons. Equipment not yet assigned to a combination appears in a separate section with a QR-code picker.

**Reference:** RM-088 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Booked/planned counters
- Equipment not yet assigned to combination

**Actions:** **Scan**, **QR**, **QR-code picker**

**Configuration and dependencies:**

- Default contents are defined on the equipment item.

### Adjust packing list view

Adjust view controls grouping, sorting and display on the booking screen.

**Reference:** RM-089 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Group by: subproject, equipment group, warehouse location, folder structure, none
- Sort by: name, project order, code, location, folder structure
- Display: virtual combination content only
- Display: combine equipment

**Actions:** **Adjust view**

### Substitute alternative equipment

Warehouse staff can swap in alternative equipment during packing.

**Reference:** RM-090 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Swap alternative equipment**, **Plan alternative**

**Configuration and dependencies:**

- Alternative items are configured on the equipment record.

### Add extra equipment in the warehouse

Extra items can be added in the warehouse and are automatically synchronised to the invoice.

**Reference:** RM-091 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Add extra items**, **Enter additional equipment**

**Configuration and dependencies:**

- Connects warehouse operations to invoicing.

### Return to another warehouse

Returning equipment to a different warehouse automatically updates its stock.

**Reference:** RM-092 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Configuration and dependencies:**

- Stock is maintained per stock location.

### Report damage during check-in

Damaged equipment can be flagged directly from the mobile app during check-in.

**Reference:** RM-093 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Flag damaged equipment**

**Configuration and dependencies:**

- Damage is followed up in Repairs.

### Booking screen header

The booking screen header provides access to the project and to project documents.

**Reference:** RM-094 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Launch project**, **Close**, **Create project document**, **Generate packing slip**

**Configuration and dependencies:**

- Create project document and Generate packing slip are in the header's more menu.

## 3. Warehouse — Combinations

### Combinations overview

The Combinations view shows whether cases are complete and provides transport measurements.

**Reference:** RM-095 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Case completeness
- Seal
- Transport weight
- Transport volume

**Configuration and dependencies:**

- Serial numbers also support seals. Equipment Data stores weight and volume.

## 4. Warehouse — Cross-docking overview

### Cross-docking windows

The Cross-docking overview identifies overlaps between returning equipment and outbound requirements over selectable time windows.

**Reference:** RM-096 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- 12 hours
- 24 hours
- 48 hours
- Return-to-outbound overlaps

## 5. Warehouse — Warehouse tracking log

### Warehouse tracking history

The Warehouse tracking log is a filterable history of warehouse bookings and repairs.

**Reference:** RM-097 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Bookings
- Repairs

**Actions:** **Filter tracking history**

## 6. Warehouse — Scanning and mobile app

### Barcode and QR scanning

Rentman supports barcodes and built-in QR code generation and printing.

**Reference:** RM-098 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Barcodes
- QR codes

**Actions:** **Generate QR codes**, **Print QR codes**, **Scan**

### Mobile scanning

The Rentman mobile app for iOS and Android supports scanning.

**Reference:** RM-099 · **Plan:** Equipment Tracking add-on · **Verified live:** partial

**Fields, columns or values:**

- iOS
- Android

### Simultaneous scanning

The warehouse supports simultaneous scanning of equipment.

**Reference:** RM-100 · **Plan:** Equipment Tracking add-on · **Verified live:** partial

### Zebra scanner support

Rentman supports Zebra scanners.

**Reference:** RM-101 · **Plan:** Equipment Tracking add-on · **Verified live:** no

### RFID scanning

Bulk RFID scanning can read equipment in bulk, including through closed flight cases.

**Reference:** RM-102 · **Plan:** Equipment Tracking add-on · **Verified live:** no

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Open the warehouse day board for Today or Tomorrow and review the status columns and timelines.
2. Open a project's Packing list or Notes, then use Book to prepare the equipment.
3. Scan equipment or use bulk booking, checking combination contents and substituting alternatives where necessary.
4. Track projects through Confirmed, Prepped, On location, Expected back and Delayed.
5. Use Scan return when equipment comes back, flagging damaged items for repair.
6. Review movements and repairs in the Warehouse tracking log.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Projects | Provide the equipment, dates and stock location for each job. |
| Equipment Default content | Defines the expected contents of combinations. |
| Equipment Alternatives | Defines permitted substitute items. |
| Warehouse statuses | Defines the customisable warehouse workflow. |
| Invoicing | Receives extra items added in the warehouse. |
| Repairs | Receives damaged equipment and contributes entries to the tracking log. |

## Details not recorded

- Zebra and RFID scanning are documented from official product information; they were not tested in the live workspace.
