# Rentman rental house feature specification

## Executive overview

This package documents Rentman's capabilities for an equipment rental house: project planning, inventory, warehouse operations, shortages and subrentals, quoting and invoicing, maintenance, contacts, transport, internal administration, reporting and integrations.

It contains **259 feature entries** across **nine module specifications**, with a CSV feature matrix and a structured JSON inventory. Prepared on 27 December 2026 in British English.

**Scope:** rental house operations, including internal staff, user roles, teams and permissions. Freelance crew management is excluded. Where a project tab or financial category belongs to a wider rental workflow, it is mentioned only as needed to describe that structure.

## Live trial reference

| Item | Value |
|---|---|
| Workspace | Northwind AV Demo |
| URL | https://northwindavdemo.rentmanapp.com |
| Trial end | 25 January 2027 |
| Trial access | All Pro modules and add-ons enabled |

The specification is based on the recorded inspections of this trial, screenshots and a page snapshot saved during those inspections, and official Rentman product information gathered for the initial overview. No login credentials or personal contact details are included.

## Modular licensing

Rentman is sold as a base platform, core products and optional add-ons.

| Component | Type | Coverage recorded |
|---|---|---|
| Platform (Organize) | Base platform | Base platform of the modular Rentman subscription. |
| Equipment Scheduling Standard | Core product | Standard tier of Equipment Scheduling. |
| Equipment Scheduling Pro | Core product | Pro tier of Equipment Scheduling. Includes the project Subrent tab and periodic inspections. The trial had all Pro modules enabled. |
| Equipment Tracking | Add-on | Warehouse check-in, check-out and equipment tracking. |
| Quoting & Invoicing | Add-on | Quotations, invoicing and related financial functions. |
| History Logs | Add-on | History logs on records. |
| Additional Warehouse | Add-on | Additional warehouses. |

Rentman also offers Crew Scheduling in Essential, Standard and Pro tiers; that product is outside the main scope of this package. Prices were not recorded.

The plan assigned to each feature indicates its broad product area. The inspection did not establish a complete licence matrix. The project Subrent tab and periodic inspections require Equipment Scheduling Pro, and the project Services tab is Pro tier. Features whose licence could not be determined are marked **Not specified**.

## Package files

| File | Contents |
|---|---|
| [README.md](README.md) | Overview, trial reference, licensing and reading guide |
| [modules/01-projects-and-planning.md](modules/01-projects-and-planning.md) | Projects and planning (36 features) |
| [modules/02-inventory-and-equipment.md](modules/02-inventory-and-equipment.md) | Inventory and equipment (36 features) |
| [modules/03-warehouse-and-tracking.md](modules/03-warehouse-and-tracking.md) | Warehouse and tracking (30 features) |
| [modules/04-shortages-and-subrentals.md](modules/04-shortages-and-subrentals.md) | Shortages and subrentals (11 features) |
| [modules/05-quoting-invoicing-and-financials.md](modules/05-quoting-invoicing-and-financials.md) | Quoting, invoicing and financials (48 features) |
| [modules/06-maintenance-repairs-and-inspections.md](modules/06-maintenance-repairs-and-inspections.md) | Maintenance, repairs and inspections (11 features) |
| [modules/07-contacts-crm-and-communication.md](modules/07-contacts-crm-and-communication.md) | Contacts, CRM and communication (19 features) |
| [modules/08-vehicles-tasks-and-internal-staff.md](modules/08-vehicles-tasks-and-internal-staff.md) | Vehicles, tasks and internal staff (22 features) |
| [modules/09-statistics-integrations-and-configuration.md](modules/09-statistics-integrations-and-configuration.md) | Statistics, integrations and configuration (46 features) |
| [feature-matrix.csv](feature-matrix.csv) | One row per feature: domain, module, sub_view, feature, details_fields_and_actions, plan_or_addon, verified_live |
| [features.json](features.json) | Structured domains, modules, tabs, fields, actions, configuration rules, workflows, dependencies and documentation gaps |

## Verification conventions

| verified_live value | Meaning | Entries |
|---|---|---:|
| yes | Verified in the live workspace. | 255 |
| partial | Partly verified live; includes information from official Rentman product descriptions. | 2 |
| no | Official Rentman product information; not verified live. | 2 |

This package incorporates both final deep-dive inspections. Any remaining details that were not opened or recorded are listed at the end of each module.

The Rentman interface sometimes uses American spelling, for example the product name **Organize** and the column label **Color**. Official product names are retained; descriptive text uses British English.

## Rental workflow across modules

1. **Set up master data:** create contacts, stock locations and equipment, including serial numbers, combinations and pricing defaults.
2. **Plan the job:** create a project, set its client, venue and schedule, and add equipment, services and additional costs.
3. **Resolve availability:** review shortages and use alternatives, internal transfers or external subrentals.
4. **Quote and confirm:** generate quotations and contracts, using online quotes and digital signing where appropriate.
5. **Prepare and dispatch:** use the warehouse packing list, booking and scanning functions.
6. **Return and maintain:** scan returns, report repairs, carry out inspections and track lost equipment.
7. **Invoice and account:** create invoices from invoice moments, validate electronic invoices, record payments and export to accounting software.
8. **Monitor:** use dashboards, statistics and communication logs to follow operations.
