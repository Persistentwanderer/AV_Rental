# 02 — Inventory and equipment

The equipment database holds rental items, sales items, bulk items, serialised items, kits and flight cases. Stock can be distributed across multiple stock locations.

[Back to package overview](../README.md)

## Contents

1. Equipment — Equipment list
2. Equipment — Item record
3. Equipment — Data
4. Equipment — Serial numbers
5. Equipment — Insights
6. Equipment — Default content
7. Equipment — Stock
8. Equipment — Accessories
9. Equipment — Alternatives
10. Equipment — Suppliers
11. Equipment — Periodic inspections
12. Equipment — Webshop
13. Equipment — Repairs
14. Equipment — Inventory counts
15. Equipment — History log
16. Stock locations
17. Equipment — Archives

## 1. Equipment — Equipment list

### Equipment catalogue

The Equipment menu contains Equipment, Serial numbers, Stock locations, Archived equipment and Archived stock locations. Equipment is organised into folders.

**Reference:** RM-037 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Code
- Item name
- Quantity column (header partly obscured in the saved screenshot)
- Rental/Sales price
- Subrent/purchase cost
- Type of equipment
- Description

**Actions:** **Add equipment**, **Search**, **All folders**, **Tags**, **Filters**, **Views**

### Equipment types

Items can be physical or virtual, and rental or sales items. Bulk items are distinguished from individually serialised items. Kits, bundles and flight cases are represented as combinations.

**Reference:** RM-038 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Physical
- Virtual
- Rental
- Sale
- Bulk
- Serialised
- Physical combination

### Equipment import

The equipment list has an Import button with a dropdown that includes Import default content for combinations.

**Reference:** RM-039 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Import**, **Import default content for combinations**

**Configuration and dependencies:**

- Rentman Labs includes beta Smart imports.

### Equipment additional actions menu

The equipment list's additional actions menu (⋮) provides duplication, organisation, export and archiving actions.

**Reference:** RM-040 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Duplicate (Alt+D)**, **Change folder (Alt+R)**, **Add tags**, **Export**, **Display projects**, **Count inventory**, **Edit main image properties**, **Go to warehouse tracking log**, **Archive**

### Generate equipment slip

Create document opens the Generate equipment slip dialogue, which is also the path for printing QR labels. The dialogue includes a geartracking.com banner.

**Reference:** RM-041 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Template picker (default: Étiquette équipement)
- Letterhead (Label)
- Checklist of serial numbers
- Rich-text editor
- Advanced options: filename
- Advanced options: show letterhead background
- Advanced options: subject

**Actions:** **Create document**, **Add variable**, **Apply template**

**Configuration and dependencies:**

- The inspected DJ Kit #488 dialogue listed serial numbers 001–004.
- Uses the Equipment slip document template.

### QR labels

Rentman has built-in QR code generation and printing for equipment. The Generate equipment slip dialogue provides the QR/label printing path.

**Reference:** RM-042 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Actions:** **Generate QR codes**, **Print QR codes**

**Configuration and dependencies:**

- See Generate equipment slip for the template, letterhead and serial-number selection.

### Equipment availability

Real-time equipment timelines and a quick availability lookup show whether equipment is available. Double bookings and shortages generate automatic warnings.

**Reference:** RM-043 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Availability timeline

### Selected equipment toolbar

Selecting equipment items provides a toolbar for working with the selected items.

**Reference:** RM-044 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Edit**, **Open timeline**, **Create document**, **Views**

## 2. Equipment — Item record

### Equipment item tab structure

An equipment item contains 13 tabs, in the following observed order.

**Reference:** RM-045 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Data
- Serial numbers
- Insights
- Default content
- Stock
- Accessories
- Alternatives
- Suppliers
- Periodic inspections
- Webshop
- Repairs
- Inventory counts
- History log

## 3. Equipment — Data

### Item classification and pricing

The Data tab defines whether an item is physical or virtual and whether it is for rental or sale, together with its pricing. Combinations can likewise be physical or virtual. The detailed item inspection used DJ Kit #488, a serialised physical combination.

**Reference:** RM-046 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Physical or virtual
- Physical combination or virtual combination
- Rental or sale
- Pricing
- Rental/Sales price
- Subrent/purchase cost
- Country of origin
- Content editable in project
- Restrict actual content

### Item financial settings

Financial defaults are configured on each equipment item.

**Reference:** RM-047 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Margin
- Factor group
- Discount group
- VAT class
- Credit ledger
- Debit ledger

**Configuration and dependencies:**

- Ledger codes are configured on equipment items rather than on the invoice itself.
- Factor groups define multi-day rental pricing; discount groups define discounts; VAT classes determine tax treatment.

### Stock per location

The Data tab records the item's stock at each location.

**Reference:** RM-048 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Stock per location

**Configuration and dependencies:**

- Locations are maintained under Stock locations.

### Photos and handling instructions

Equipment records support photos and handling instructions.

**Reference:** RM-049 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Photos
- Handling instructions

### Fill in with AI

Fill in with AI populates the physical specifications of an equipment item.

**Reference:** RM-050 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Dimensions
- Weight
- Volume
- Power

**Actions:** **Fill in with AI**

**Configuration and dependencies:**

- The workspace has an AI features toggle.

### Physical properties

The Data tab records the physical properties of an equipment item.

**Reference:** RM-051 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Length
- Height
- Width
- Empty weight
- Transport volume
- Packed per
- Power
- Unit

**Actions:** **Fill in with AI**

### Internal and external remarks

Equipment items store separate internal and external remarks.

**Reference:** RM-052 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Internal remarks
- External remarks

### Equipment structure

The Structure section shows what the item contains and which other items it is part of.

**Reference:** RM-053 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Contains
- Part of

## 4. Equipment — Serial numbers

### Serialised units

Serial numbers identifies individual units of serialised equipment. A separate Serial numbers view is also available in the Equipment menu.

**Reference:** RM-054 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Serial numbers
- Seal
- Tracking log

**Configuration and dependencies:**

- Repairs and inspections can be recorded against individual serial numbers.

### Serial number seals and tracking

Individual serial numbers support a Seal and have a tracking log.

**Reference:** RM-055 · **Plan:** Equipment Tracking add-on · **Verified live:** yes

**Fields, columns or values:**

- Seal
- Tracking log

**Configuration and dependencies:**

- The warehouse Combinations view also displays seals.

## 5. Equipment — Insights

### Equipment insights

Insights shows, for each warehouse, the available stock against total stock, with a breakdown by status. It also shows the current project, repairs and lost-equipment status.

**Reference:** RM-056 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Warehouse
- Available stock
- Total stock
- Delayed
- Booked
- Planned
- Reserved
- In repair
- Lost
- Current project
- Repairs
- Lost-equipment status

## 6. Equipment — Default content

### Default combination contents

Default content lists the standard contents of a combination, such as a kit or flight case. Each line has a quantity, and lines can be reordered by dragging.

**Reference:** RM-057 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Quantity per line

**Actions:** **Drag to reorder**, **Import default content for combinations**

**Configuration and dependencies:**

- Default content can be imported from the equipment list's Import dropdown.
- Warehouse packing guidance shows the exact contents of a case.

### Default content flags

Each default content line has flags controlling stock, packing and document visibility.

**Reference:** RM-058 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Reserved from stock
- Remove when emptying
- Show on packing slip
- Show on quotes, contracts and invoices
- Internal remark

**Configuration and dependencies:**

- Reserved from stock: permanently reduces stock.
- Remove when emptying: recorded description — item stays inside combination.
- Show on packing slip: controls display on the packing slip.
- Show on quotes, contracts and invoices: controls display on these commercial documents.
- Internal remark: shown in the warehouse and on packing slips.

## 7. Equipment — Stock

### Item stock

The Stock tab covers the stock of an individual equipment item. Serialised stock is managed on the Serial numbers tab.

**Reference:** RM-059 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Stock per location

**Configuration and dependencies:**

- Returning equipment to another warehouse automatically updates stock.

### Stock log

The Stock tab logs past and future stock changes.

**Reference:** RM-060 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Quantity
- Stock location
- Name
- Type
- Date
- Created by
- Description

**Configuration and dependencies:**

- Serialised stock is managed on the Serial numbers tab.

## 8. Equipment — Accessories

### Equipment accessories

Accessories defines related items and how they are added when the main item is used.

**Reference:** RM-061 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Accessory
- Quantity
- Automatic
- Skip if already present
- Add as new line
- Free

## 9. Equipment — Alternatives

### Alternative equipment

Alternatives defines other items that can replace an equipment item.

**Reference:** RM-062 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Alternative equipment
- Code

**Configuration and dependencies:**

- Preconfigured internal alternatives can be used to resolve rental shortages.
- Warehouse staff can swap in alternative equipment during warehouse operations.

## 10. Equipment — Suppliers

### Equipment suppliers

The Suppliers tab associates suppliers with an equipment item.

**Reference:** RM-063 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Contact
- Price
- Details

**Configuration and dependencies:**

- Suppliers are maintained as contacts. External subrentals source missing equipment from suppliers.

## 11. Equipment — Periodic inspections

### Item inspection schedules

Periodic inspections can be set up for an equipment item. Examples on DJ Kit #488 were a rigging inspection every 6 months and yearly cleaning.

**Reference:** RM-064 · **Plan:** Equipment Scheduling Pro · **Verified live:** yes

**Fields, columns or values:**

- Active
- Name
- Period
- Frequency
- Description

**Configuration and dependencies:**

- Related maintenance views: Inspections and Equipment to inspect.

## 12. Equipment — Webshop

### Item webshop settings

The Webshop tab controls whether an equipment item appears in the customer-facing webshop and stores its product and search-engine content.

**Reference:** RM-065 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- In webshop (yes/no)
- Featured product
- SEO title
- SEO keyword
- SEO description
- Short description
- Long description

**Configuration and dependencies:**

- Related integration: Webshop plugin, an embeddable customer rental shop.

## 13. Equipment — Repairs

### Item repairs

The Repairs tab shows repairs for the equipment item.

**Reference:** RM-066 · **Plan:** Not specified · **Verified live:** yes

**Configuration and dependencies:**

- See 06-maintenance-repairs-and-inspections.md.

## 14. Equipment — Inventory counts

### Item inventory counts

The Inventory counts tab relates the equipment item to stocktaking.

**Reference:** RM-067 · **Plan:** Not specified · **Verified live:** yes

**Configuration and dependencies:**

- Inventory counts are performed per location.

## 15. Equipment — History log

### Item history log

The History log tab records the history of the equipment item.

**Reference:** RM-068 · **Plan:** History Logs add-on · **Verified live:** yes

## 16. Stock locations

### Multiple stock locations

Stock locations lists warehouses and venues. Projects select a stock location, and equipment stock is held per location.

**Reference:** RM-069 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Warehouses
- Venues

**Configuration and dependencies:**

- Additional warehouses are available as an add-on.
- Internal transfers move equipment between warehouses through Subrentals.

### Additional warehouses

The Additional Warehouse add-on extends the workspace with further warehouses.

**Reference:** RM-070 · **Plan:** Additional Warehouse add-on · **Verified live:** yes

## 17. Equipment — Archives

### Archived equipment

Archived equipment is a separate view in the Equipment menu.

**Reference:** RM-071 · **Plan:** Equipment Scheduling · **Verified live:** yes

### Archived stock locations

Archived stock locations is a separate view in the Equipment menu.

**Reference:** RM-072 · **Plan:** Equipment Scheduling · **Verified live:** yes

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Create equipment with Add equipment or bring existing records in with Import.
2. Classify each item as physical or virtual and as rental or sale, and set its prices, financial defaults and stock per location.
3. Record serial numbers for serialised units, and define default contents for combinations.
4. Configure accessories, alternatives, suppliers and periodic inspections.
5. Generate and print QR codes for identifying equipment during warehouse operations.
6. Use Archived equipment and Archived stock locations to view archived records.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Factor groups and Discount groups | Assigned to equipment items on the Data tab. |
| VAT classes and Ledgers | Assigned to equipment items; equipment ledger codes supply the accounting codes used for invoicing. |
| Stock locations | Provide the locations used by equipment stock, projects and inventory counts. |
| Contacts | Provide suppliers. |
| AI features | Workspace toggle for AI functionality. |

## Details not recorded

- The columns of the serial-number tracking log were not recorded.
- The file formats supported by the equipment Export action were not recorded.
