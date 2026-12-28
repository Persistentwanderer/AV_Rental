# 01 — Projects and planning

Projects are the central records for a rental job. A project connects the client, venue, stock location, schedule, equipment, services, costs, financial documents and warehouse activity. The detailed project inspection used project #80, Live performance band Soultrain, a confirmed project supplied from Eastern Warehouse.

[Back to package overview](../README.md)

## Contents

1. Projects — Projects list and timeline
2. Projects — Project record
3. Projects — General
4. Projects — Time schedule
5. Projects — Equipment
6. Projects — Tasks
7. Projects — Services
8. Projects — Additional costs
9. Projects — Financial
10. Projects — Subrent
11. Projects — Purchase orders
12. Projects — Transport planning
13. Projects — History log
14. Projects — Project documents
15. Rental requests
16. Project configuration — Project templates and types

## 1. Projects — Projects list and timeline

### Project list and timeline views

Projects can be viewed as a list or on a timeline. The list supports row selection, including selecting all rows from the column header.

**Reference:** RM-001 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Colour
- Number
- Name
- Project status
- Project progress
- Client
- Location
- Start planning period (Date)
- End of planning period (Date)
- Project type

**Actions:** **Add project**, **Edit**, **Create project document**, **Open timeline**, **Overview: List**

**Configuration and dependencies:**

- E
- q
- u
- i
- p
- m
- e
- n
- t
-  
- S
- c
- h
- e
- d
- u
- l
- i
- n
- g

### Project filtering and saved views

The project list can be narrowed by date range, warehouse, status and tags. The captured list used the Next week date filter and the Eastern Warehouse filter.

**Reference:** RM-002 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Date range
- Warehouse
- Project status
- Tags
- Filters

**Actions:** **Search**, **Views**, **Filter by warehouse**

### Project statuses

Projects display a status in both the list and the project record. The Confirmed status description stated that the client had signed and that equipment is automatically reserved.

**Reference:** RM-003 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Inquiry
- Pending
- Confirmed
- Cancelled

**Actions:** **Change status**

**Configuration and dependencies:**

- The confirmed status description reads: The client has signed. Equipment is automatically reserved.
- A warning banner appears when booked equipment does not match the project status: This project contains booked equipment, which does not fit the current status of the project.

### Project progress indicators

Each project has progress indicators for equipment, crew and transport, quotation, warehouse, invoices and tasks. The indicators provide explanatory status messages.

**Reference:** RM-004 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Equipment: all rental equipment reserved; no rental equipment reserved; invalid reservations
- Crew and transport: all functions fully planned; no crew planned; not all functions planned; no functions present
- Quotation: project confirmed; no quotations; project cancelled
- Warehouse: no tracked equipment in the project yet
- Invoices: unpaid invoices; expired unpaid invoice; no invoices or scheduled invoices
- Tasks: all tasks completed; deadline expired; no tasks

## 2. Projects — Project record

### Project header and subprojects

The project header shows the project name, status and a subprojects control. The inspected project had no subprojects. Projects open in application tabs, and the record has Close and Save controls.

**Reference:** RM-005 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Project name
- Status
- Subprojects

**Actions:** **Close**, **Save**

### Project tab structure

A project record contains 13 tabs, listed here in their observed order.

**Reference:** RM-006 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- General
- Time schedule
- Tasks
- Equipment
- Crew and transport
- Services
- Additional costs
- Financial
- Subrent
- Purchase orders
- Crew scheduling
- Transport planning
- History log

**Configuration and dependencies:**

- Crew and transport and Crew scheduling are listed only to preserve the observed tab structure; freelance crew management is outside the scope of this package.

## 3. Projects — General

### General project data

The Project panel stores the main identifying and organisational information for the job.

**Reference:** RM-007 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Name
- Project type
- Status
- Number (optional)
- Account manager
- Colour (hex value)
- External reference
- Stock location

**Actions:** **Apply project template**, **Create project document**, **Edit project type**

**Configuration and dependencies:**

- Project numbering relates to the configurable Number series.
- Stock location selects from the configured stock locations.

### Client and location

The General tab records the client and the location, each with its own contact person. It shows the distance and travel time to the location, with an Apply button. In project #80, the distance was 75 km.

**Reference:** RM-008 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Client contact
- Client contact person
- Location contact
- Location contact person
- Distance
- Travel time

**Actions:** **Take over from client**, **Apply**

**Configuration and dependencies:**

- Clients, contact persons and venues come from Contacts.

### Project period

The Project period panel displays a calendar and the calculated planning period. In the inspected project, the calculated planning period ran from 26/12/2026 00:00 to 30/12/2026 23:00.

**Reference:** RM-009 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Month and year
- Week numbers
- Calculated planning period

**Actions:** **Edit project period**, **Navigate calendar**

### Project progress panel

The General tab contains a progress panel with six indicators: equipment, crew, quotations, warehouse, invoices and tasks.

**Reference:** RM-010 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Equipment
- Crew
- Quotations
- Warehouse
- Invoices
- Tasks

**Actions:** **Open the area associated with a progress entry**

### Project notes, files and tags

The General tab also stores project notes, files and tags.

**Reference:** RM-011 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Notes
- Files
- Tags

## 4. Projects — Time schedule

### Linked time schedules

The Time schedule tab lists the project's time entries in a table, with a timeline underneath. Production schedules link equipment and crew assignments to these times, and changing the times automatically updates the linked assignments.

**Reference:** RM-012 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Name
- From (date/time)
- Until (date/time)
- Used as default
- Linked to
- Display on internal documents
- Display on external documents
- Drag handle

**Actions:** **Sort by start time**, **Close/Open timeline**, **Add a time**, **Views**, **Set as default time**, **Shift**, **Copy to crew and transport**, **Drag to reorder**

**Configuration and dependencies:**

- The toolbar also has a more menu.
- The project list can be sorted by the start and end of the planning period.

### Planning periods and usage periods

The planning period is an entry in the time schedule. The usage period is calculated automatically. Each planned equipment row lets the user select its planning period and usage period from dropdowns.

**Reference:** RM-013 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Planning period
- Usage period

**Configuration and dependencies:**

- In project #80, Planning period was linked to 25 equipment items.
- Soundcheck was linked to 25 equipment items and 1 function, and was hidden on external documents.
- The same schedule contained Performance 1–5.

## 5. Projects — Equipment

### Project equipment planning

The Equipment tab has a catalogue panel on the left, the planned-equipment grid on the right and an availability timeline at the bottom. Availability is checked in real time, with automatic warnings for double bookings and shortages.

**Reference:** RM-014 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Name
- Quantity (total in combination)
- Planning period
- Usage period
- Code
- Unit price
- Factor
- Type
- Discount
- Total price

**Actions:** **Book equipment (dropdown with Ready to pack prompt)**, **+ Equipment group**, **Import**, **Export carnet list of goods**, **Paste (Alt+V)**, **Edit (when rows are selected)**, **Timeline**, **Views**

**Configuration and dependencies:**

- Equipment is drawn from the equipment database and the project's stock location.
- Each row has dropdowns for its planning period and usage period.
- Import, Export carnet list of goods and Paste are in the More menu.
- Shortages appear in the Shortages module.

### Equipment catalogue

The catalogue panel on the left of the Equipment tab is used to find and add equipment. It includes a Transport cases folder containing flight cases with quantities.

**Reference:** RM-015 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Search
- Label filter
- Transport cases folder
- Quantities

**Actions:** **Search**, **Filter by label**, **Scan**, **Add**, **Smart suggestions**

### Smart suggestions

Smart suggestions is available in the catalogue panel of the project Equipment tab.

**Reference:** RM-016 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Smart suggestions**

### Equipment groups

The + Equipment group dropdown adds an equipment group to the planned equipment.

**Reference:** RM-017 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Equipment group (Alt+G)**

### Temporary equipment

Temporary equipment can be added from the + Equipment group dropdown.

**Reference:** RM-018 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Temporary equipment (Alt+T)**

### Comment lines

Comment lines can be added to the planned equipment from the + Equipment group dropdown.

**Reference:** RM-019 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Comment line (Alt+O)**

### Carnet export

The Equipment tab's More menu includes Export carnet list of goods. The exported file format was not recorded.

**Reference:** RM-020 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Export carnet list of goods**

### Six-hour availability timeline

The timeline at the bottom of the Equipment tab shows availability per day and in six-hour blocks for the project's warehouse, which was Eastern Warehouse in the inspected project.

**Reference:** RM-021 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Day
- Six-hour block
- Warehouse

**Actions:** **Map**, **Fullscreen**

### Ready to pack

The Equipment tab has a Ready to pack toggle; the inspected project showed 60 items. The Book equipment dropdown also presents a Ready to pack prompt.

**Reference:** RM-022 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Ready to pack**, **Book equipment**

### Planned equipment item types

The planned-equipment grid distinguishes physical items, physical combinations and virtual combinations, as well as bulk and serialised tracking.

**Reference:** RM-023 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Physical item – Bulk
- Physical combination – Bulk
- Physical combination – Serialized (interface label)
- Virtual combination – Rental

## 6. Projects — Tasks

### Project tasks

Tasks can be managed within a project, and each project can have its own task board.

**Reference:** RM-024 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Deadline
- Assignee
- Priority flag
- Status

**Configuration and dependencies:**

- Task progress is reflected in the project progress indicators. See 08-vehicles-tasks-and-internal-staff.md.

## 7. Projects — Services

### Project services

Services is a Pro-tier project tab with a service catalogue on the left, for example Production design. Service charges and costs are reported as their own category in the project's financial overview.

**Reference:** RM-025 · **Plan:** Pro tier · **Verified live:** yes

**Fields, columns or values:**

- Name
- Budgeted time
- Price
- Cost per hour
- Discount
- Details
- Total sale price

**Actions:** **Add service (dropdown)**, **Edit**, **Add to purchase order**

**Configuration and dependencies:**

- Services appear in the Financial tab's profit and loss breakdown.

## 8. Projects — Additional costs

### Project additional costs

Additional costs has a catalogue of costs, such as Parking fee, Hotel and Meal, and is a separate category in the project's financial overview.

**Reference:** RM-026 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Name
- Quantity
- Purchase price
- Sale price
- Discount
- Details
- Total purchase price
- Total sale price

**Actions:** **Add costs**, **Edit**, **Add to purchase order**

**Configuration and dependencies:**

- Additional costs are included alongside rental, sale, crew, transport, services and insurance in the financial overview.

## 9. Projects — Financial

### Project financial tab

The Financial tab holds quotations, contracts and invoices, together with financial indicators and a profit and loss breakdown.

**Reference:** RM-027 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoiced percentage
- Estimated costs
- Planned costs
- Actual costs
- Profit
- Discount

**Actions:** **Add quotation**, **Add invoice**

**Configuration and dependencies:**

- Fully documented in 05-quoting-invoicing-and-financials.md.

## 10. Projects — Subrent

### Project subrentals

The Subrent tab is populated when shortages are resolved with subrented items from the Equipment tab. Subrented items are tracked separately from owned stock, and subrental costs are included in project margins.

**Reference:** RM-028 · **Plan:** Equipment Scheduling Pro · **Verified live:** yes

**Fields, columns or values:**

- Name
- Status
- Purchase order (costs on purchase order)
- Use from
- Use until
- Projects
- Supplier
- Total

**Actions:** **Edit**, **Add to purchase order**, **Views**

**Configuration and dependencies:**

- See 04-shortages-and-subrentals.md.

## 11. Projects — Purchase orders

### Project purchase orders

The Purchase orders tab keeps supplier purchase orders within the project.

**Reference:** RM-029 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Supplier
- Owner
- Order date
- Delivery date
- Status
- Costs

**Configuration and dependencies:**

- See 05-quoting-invoicing-and-financials.md for the central Purchase orders list.

## 12. Projects — Transport planning

### Project transport planning

Transport planning is a dedicated project tab. Vehicles can be scheduled alongside projects, and the warehouse day board shows a Transports timeline.

**Reference:** RM-030 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Vehicles
- Transports

**Configuration and dependencies:**

- See 08-vehicles-tasks-and-internal-staff.md.

## 13. Projects — History log

### Project history log

The History log tab records the history of the project.

**Reference:** RM-031 · **Plan:** History Logs add-on · **Verified live:** yes

## 14. Projects — Project documents

### Generate project documents

Documents are generated directly from a project. The General tab provides Create project document with an additional dropdown control.

**Reference:** RM-032 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Quotes
- Contracts
- Packing slips
- Call sheets
- Invoices

**Actions:** **Create project document**

**Configuration and dependencies:**

- Document appearance and content depend on Document templates and Letterhead.

## 15. Rental requests

### Incoming rental requests

Rental requests, located under Projects in the main navigation, provide an intake workflow for incoming customer rental requests.

**Reference:** RM-033 · **Plan:** Not specified · **Verified live:** yes

## 16. Project configuration — Project templates and types

### Project templates

Projects support project templates. An existing project can apply a template from its General tab.

**Reference:** RM-034 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Apply project template**

### Project types

Projects are classified by project type. The project type is shown as a list column and is used for project statistics.

**Reference:** RM-035 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Band
- Sale
- Dryhire
- Production
- Internal rental project

**Actions:** **Edit project type**

### Important days

The workspace configuration includes Important days.

**Reference:** RM-036 · **Plan:** Not specified · **Verified live:** yes

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Create a project with Add project, or receive a customer request through Rental requests.
2. Set the project type, account manager, stock location, client and venue on the General tab, or apply a project template.
3. Define the project period and linked time schedule, then plan equipment, services and additional costs.
4. Review shortages and resolve them with alternatives, transfers or subrentals.
5. Generate quotations and contracts; a confirmed project automatically reserves its equipment.
6. Prepare, dispatch and return equipment through the Warehouse, then invoice the project.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Contacts | Supply the client, contact person, venue and automatic project notes. |
| Stock locations | Provide the stock location selected on the project. |
| Equipment database | Provides the items planned on the Equipment tab. |
| Time schedule | Changes to linked times update equipment assignments. |
| Document templates and Letterhead | Determine the documents generated from the project. |
| Factor groups, Discount groups and VAT settings | Determine project pricing and tax; see the financial specification. |

## Details not recorded

- The field-level contents of Rental requests and the project template editor were not recorded.
- The file format of Export carnet list of goods was not recorded.
- The full differences between Equipment Scheduling Standard and Pro were not recorded; the Pro-only features identified are the project Subrent tab and periodic inspections. The project Services tab was also identified as Pro tier.
