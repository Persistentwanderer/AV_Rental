# 08 — Vehicles, tasks and internal staff

This section covers the rental house's transport fleet, internal task management, internal staff access and dashboards. Freelance crew management is excluded.

[Back to package overview](../README.md)

## Contents

1. Vehicles — Vehicle records
2. Vehicles — Transport planning
3. Tasks — Kanban board
4. Internal staff — Internal staff records
5. Internal staff — Internal time registration
6. Administration — User roles
7. Administration — Teams
8. Dashboard — Dashboards and widgets

## 1. Vehicles — Vehicle records

### Fleet records

Vehicles is a dedicated module with single-page fleet records.

**Reference:** RM-192 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Registration number
- Inspection date
- Cost per km
- Fixed rate
- Seats
- Load capacity
- Dimensions
- Availability

### Vehicle timeline

Vehicle records include a timeline, and vehicles can be scheduled alongside projects.

**Reference:** RM-193 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Timeline
- Availability

## 2. Vehicles — Transport planning

### Project and warehouse transport

Projects have a Transport planning tab. The warehouse day board displays a Transports timeline.

**Reference:** RM-194 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Transports

**Configuration and dependencies:**

- Transport is a separate category in the project financial overview.

## 3. Tasks — Kanban board

### Task Kanban board

Tasks are displayed on a Kanban board.

**Reference:** RM-195 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- To do
- In progress
- Completed

### Department and project boards

Tasks can be organised into department boards and per-project boards.

**Reference:** RM-196 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Design
- Technical
- Post-production
- Per-project boards

### Task details

Tasks record deadlines, assignees and priority flags, and include built-in timers.

**Reference:** RM-197 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Deadline
- Assignee
- Priority flag
- Timer

**Configuration and dependencies:**

- Project progress indicators show completed tasks and tasks whose deadline has expired.

### Custom task statuses

Task statuses are configurable.

**Reference:** RM-198 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Task statuses

## 4. Internal staff — Internal staff records

### Internal staff directory

The Own Crew folder contains the rental house's internal staff. Staff profiles can store documents.

**Reference:** RM-199 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Own Crew
- Documents

**Actions:** **Upload documents**, **Create personal crew schedule**

### Internal staff profile

An internal staff profile includes access and organisational settings.

**Reference:** RM-200 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Monthly availability calendar
- Login access
- Default warehouse
- Teams

### Internal staff profile tabs

Staff records are divided into the following tabs.

**Reference:** RM-201 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Data
- Administrative
- Rates
- Documents
- History log

### Internal staff personal schedule

My schedule provides a month calendar of the user's schedule, appointments and projects.

**Reference:** RM-202 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Schedule
- Appointments
- Projects

## 5. Internal staff — Internal time registration

### Time registration

Time registration records working time and travel, with approvals.

**Reference:** RM-203 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Hours
- Breaks
- Travel time
- Travel distance
- Approvals

### Planned activities

Planned activities compares planned and actual time and costs.

**Reference:** RM-204 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Aligned
- Exceeds planning
- No registration
- Invoice reference

**Actions:** **Export**

### Internal leave requests

Leave requests supports approval or rejection and tracks leave balances.

**Reference:** RM-205 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Leave balance
- Hour types

**Actions:** **Approve**, **Decline**

## 6. Administration — User roles

### User roles and permissions

User roles control access and permissions within the workspace. The built-in internal roles are Default, Office and Poweruser. Poweruser is marked with a star as a paid seat.

**Reference:** RM-206 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Default
- Office
- Poweruser (paid seat)

**Configuration and dependencies:**

- The freelancer role is excluded from this rental-house specification.

### Default, Office and Poweruser permission matrix

Poweruser has exclusive rights to several sensitive actions. Office is a non-power-user role with more limited access.

**Reference:** RM-207 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Poweruser only: write invoices and projects
- Poweruser only: access configuration
- Poweruser only: approve purchase orders
- Poweruser only: share task boards
- Poweruser only: add time budgets
- Office: view and edit Equipment
- Office: view Stock locations only
- Office: view own invoices only
- Office: see all Purchase orders

### Granular module permissions

Roles have granular permissions for each module.

**Reference:** RM-208 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Dashboard
- Warehouse: Which projects, packing without scanning, stock locations, damage/loss, repairs
- Warehouse tracking log
- Projects: Visible projects, change project, availability, edit booked equipment, delete, quotes/contracts/invoices
- Subrent
- Visibility finances: Visibility of financial information
- Invoices: Own invoices versus other users' invoices
- Purchase orders: Purchase order access
- Equipment
- Stock locations: Stock location access
- Contacts
- Vehicles: Vehicle access
- Tasks: Task access
- Maintenance
- Statistics
- Configuration
- Communication
- Rentman Labs

## 7. Administration — Teams

### Teams

Teams groups users within the workspace.

**Reference:** RM-209 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Teams

**Configuration and dependencies:**

- Staff profiles include a Teams setting.

## 8. Dashboard — Dashboards and widgets

### Multiple custom dashboards

The workspace supports multiple dashboards, such as Personal and Financial, with configurable layouts and widgets.

**Reference:** RM-210 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Dashboard layout
- Widgets

**Actions:** **Configure dashboard layout**

### Revenue chart widget

Dashboard revenue charts distinguish pending, confirmed and cancelled revenue.

**Reference:** RM-211 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Pending revenue
- Confirmed revenue
- Cancelled revenue

### Open quotations widget

Dashboards include a widget for open quotations.

**Reference:** RM-212 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Open quotations

### Invoice status widget

Dashboards show invoice status across several categories.

**Reference:** RM-213 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Outstanding
- Open
- Overdue
- To be invoiced

## Internal role permissions

| Role or permission | Details |
|---| ---| 
| Default | Built-in internal role; individual permission values were not recorded. |
| Office | Non-power-user role. Can view and edit Equipment, view Stock locations only, view own invoices only, and see all Purchase orders. |
| Poweruser | Paid seat. Only this role can write invoices and projects, access configuration, approve purchase orders, share task boards and add time budgets. |

## Granular permission areas

| Area | Controls |
|---| ---| 
| Dashboard | Dashboard access |
| Warehouse | Which projects, packing without scanning, stock locations, damage/loss, repairs |
| Warehouse tracking log | Warehouse tracking log access |
| Projects | Visible projects, change project, availability, edit booked equipment, delete, quotes/contracts/invoices |
| Subrent | Subrent access |
| Visibility finances | Visibility of financial information |
| Invoices | Own invoices versus other users' invoices |
| Purchase orders | Purchase order access |
| Equipment | Equipment access |
| Stock locations | Stock location access |
| Contacts | Contacts access |
| Vehicles | Vehicle access |
| Tasks | Task access |
| Maintenance | Maintenance access |
| Statistics | Statistics access |
| Configuration | Configuration access |
| Communication | Communication access |
| Rentman Labs | Rentman Labs access |

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Maintain vehicle records and use their availability and timelines when planning transport.
2. Assign internal tasks on department or project boards, set deadlines and priorities, and use timers while working.
3. Control internal access through user roles and organise staff into teams.
4. Monitor revenue, quotations and invoices through configured dashboards.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Projects | Contain Transport planning and Tasks tabs. |
| User roles | Control access to workspace functions. |
| Task statuses | Define the statuses available for tasks. |
| Financial data | Supplies dashboard revenue, quotation and invoice widgets. |

## Details not recorded

- The full list of available dashboard widgets was not recorded.
- The export format for Planned activities was not recorded.
- The complete set of permission values for every role and module was not recorded; only the Poweruser-only rights and the Office examples above were recorded.
