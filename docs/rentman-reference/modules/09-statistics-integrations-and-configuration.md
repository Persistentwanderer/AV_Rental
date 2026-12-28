# 09 — Statistics, integrations and configuration

This section covers reporting, external integrations and the workspace settings that control rental operations.

[Back to package overview](../README.md)

## Contents

1. Statistics — Statistics list
2. Statistics — Report types
3. Statistics — Revenue rental equipment
4. Integrations — Accounting
5. Integrations — API and automation
6. Integrations — Customer-facing tools
7. Integrations — AI and Rentman Labs
8. Configuration — Documents and communication
9. Configuration — Company and workspace
10. Configuration — Operational settings
11. Configuration — Data administration

## 1. Statistics — Statistics list

### Saved statistics

The Statistics list groups saved reports by type and supports search, tags, filters and saved views.

**Reference:** RM-214 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Name
- Type
- First and last name (Created by)
- Description

**Actions:** **Add statistic**, **Search**, **Tags**, **Filters**, **Views**

### Custom report builder

Add statistic opens the custom report builder.

**Reference:** RM-215 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Add statistic**

## 2. Statistics — Report types

### Projects per account manager

Reports on projects grouped by account manager, including generated revenue and the difference between planning and execution costs.

**Reference:** RM-216 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Generated revenue per account manager
- Planning versus execution cost variance

### Projects per project type

Reports on projects grouped by project type.

**Reference:** RM-217 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Generated revenue
- To be expected revenue

### Rental equipment reports

Reports on rental equipment cover revenue, planned equipment and repairs.

**Reference:** RM-218 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Repair history
- Revenue rental equipment
- Planned rental equipment

### Sales equipment reports

Reports on sales equipment include sales revenue.

**Reference:** RM-219 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Revenue sales equipment

### Subrental reports

Reports on subrentals grouped by supplier.

**Reference:** RM-220 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Subhire per supplier
- Subrental per supplier

## 3. Statistics — Revenue rental equipment

### Revenue rental equipment report

Revenue rental equipment is a saved report of type Rental equipment, with Data, List and Chart tabs.

**Reference:** RM-221 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Data
- List
- Chart

### Revenue rental equipment — List

The List view is grouped by default equipment group and shows subtotals and grand totals.

**Reference:** RM-222 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Default equipment group
- Subtotals
- Grand totals

### Revenue rental equipment — Chart

The Chart view has a chart type picker, such as a bar chart, and two selectable data series.

**Reference:** RM-223 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Chart type (e.g. bar chart)
- First series (e.g. Revenue)
- Second series (e.g. Subrental costs)

**Actions:** **Choose chart type**, **Download**

### Revenue rental equipment — Filters

Filters are composed from an item type and a filter condition.

**Reference:** RM-224 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Item type
- Filter
- Example: Equipment: Is rental
- Example: Equipment: In stock

### Revenue rental equipment — Columns

The List view provides the following columns.

**Reference:** RM-225 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Equipment
- Equipment group
- Revenue
- Costs of repair
- Subrental costs
- Average daily rental price
- Average discount
- Usage %
- Percentage unusable
- Planned time
- Subrental duration
- Duration of repair

### Revenue rental equipment — Data

Data is one of the three tabs of the Revenue rental equipment report.

**Reference:** RM-226 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Data

### Revenue rental equipment — Date range

The report has a date range picker with presets and a calendar.

**Reference:** RM-227 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Start/end
- Today
- Past
- Next
- Calendar

### Revenue rental equipment — Export

Export all is enabled when rows are selected. A column-set picker is also available. The exact list of export file formats was not opened.

**Reference:** RM-228 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Column-set picker

**Actions:** **Export all**

## 4. Integrations — Accounting

### QuickBooks

Rentman has a native integration with QuickBooks.

**Reference:** RM-229 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Configuration and dependencies:**

- Invoices can be exported, re-exported or excluded from accounting export.

### Xero

Rentman has a native integration with Xero.

**Reference:** RM-230 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Configuration and dependencies:**

- Invoices can be exported, re-exported or excluded from accounting export.

### Exact Online

Rentman has a native integration with Exact Online.

**Reference:** RM-231 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Configuration and dependencies:**

- Invoices can be exported, re-exported or excluded from accounting export.

## 5. Integrations — API and automation

### Scoped REST API tokens

The API configuration supports scoped REST API tokens.

**Reference:** RM-232 · **Plan:** Not specified · **Verified live:** yes

### Legacy API token

A legacy full-access token is available for Zapier or MCP.

**Reference:** RM-233 · **Plan:** Not specified · **Verified live:** yes

### Webhooks

Webhooks are available in the integration configuration.

**Reference:** RM-234 · **Plan:** Not specified · **Verified live:** yes

### Zapier

Rentman integrates with Zapier for automation.

**Reference:** RM-235 · **Plan:** Not specified · **Verified live:** yes

### Developer information

The configuration includes a developer information panel.

**Reference:** RM-236 · **Plan:** Not specified · **Verified live:** yes

## 6. Integrations — Customer-facing tools

### Webshop plugin

The Webshop plugin provides an embeddable customer rental shop.

**Reference:** RM-237 · **Plan:** Not specified · **Verified live:** yes

**Configuration and dependencies:**

- Each equipment item has a Webshop tab.

### Customer rental requests

Rental requests receives incoming rental requests from customers.

**Reference:** RM-238 · **Plan:** Not specified · **Verified live:** yes

**Configuration and dependencies:**

- Requests are listed under Projects > Rental requests.

### Online quotes and digital signing

Customers can receive online quotes and sign digitally.

**Reference:** RM-239 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Default introduction text with variables
- Background image
- Optional password on quote page
- Terms-and-conditions toggle
- Terms-and-conditions link
- Allow digital signing
- Allow comment when signing
- Allow signing expired documents
- Signing-page logo

### Webshop product settings

Each equipment item controls its own webshop visibility, featured status, descriptions and search-engine metadata.

**Reference:** RM-240 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- In webshop
- Featured product
- SEO title
- SEO keyword
- SEO description
- Short description
- Long description

## 7. Integrations — AI and Rentman Labs

### AI features

The workspace has a toggle for AI features.

**Reference:** RM-241 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Enable or disable AI features**

**Configuration and dependencies:**

- Equipment Data includes Fill in with AI for dimensions, weight, volume and power.

### Rentman Labs — Smart imports

Rentman Labs contains experimental features, currently including beta Smart imports.

**Reference:** RM-242 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Smart imports (beta)

## 8. Configuration — Documents and communication

### Document templates

Document templates define branded documents. The configuration includes a template library and settings for country, language and hidden templates.

**Reference:** RM-243 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Template library
- Country
- Language
- Hidden flags

**Configuration and dependencies:**

- Projects generate quotes, contracts, packing slips, call sheets and invoices.

### Document template types and counts

The workspace contained 23 document templates across 11 types. Project documents include a lost-equipment template. The crew schedule template is listed only to keep the inventory count complete.

**Reference:** RM-244 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Quotation: 4
- Contract: 5
- Invoice: 2
- Packing slip: 1
- Call sheet: 2
- Project document: 4
- Equipment slip: 1
- Combination slip: 1
- Crew schedule: 1
- Inspection report: 1
- Purchase order: 1

### Letterhead

Letterhead configuration controls document branding.

**Reference:** RM-245 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Letterhead

### Email templates

Email templates can be configured.

**Reference:** RM-246 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Email templates

## 9. Configuration — Company and workspace

### Company details

Company details stores the organisation's information and workspace presentation settings.

**Reference:** RM-247 · **Plan:** Platform (Organize) · **Verified live:** yes

**Fields, columns or values:**

- VAT
- Contacts
- Login image
- Release channel

### Time and location

Time and location is a workspace configuration area.

**Reference:** RM-248 · **Plan:** Not specified · **Verified live:** yes

### Important days

The workspace configuration includes Important days.

**Reference:** RM-249 · **Plan:** Not specified · **Verified live:** yes

### Display settings

Display settings customise how the workspace is displayed.

**Reference:** RM-250 · **Plan:** Not specified · **Verified live:** yes

### Keyboard shortcuts

The workspace configuration includes keyboard shortcuts. Observed invoice shortcuts include Alt + E for Edit and Alt + D for Duplicate.

**Reference:** RM-251 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Shortcuts
- Alt + E — Edit invoice
- Alt + D — Duplicate invoice or equipment
- Alt + R — Change equipment folder
- Alt + G — Add equipment group
- Alt + T — Add temporary equipment
- Alt + O — Add comment line
- Alt + V — Paste project equipment

### Extra input fields

Extra input fields add custom information to records.

**Reference:** RM-252 · **Plan:** Not specified · **Verified live:** yes

### Implementation Guide

The Implementation Guide provides an onboarding checklist.

**Reference:** RM-253 · **Plan:** Not specified · **Verified live:** yes

## 10. Configuration — Operational settings

### Warehouse and task settings

Warehouse statuses and task statuses are configurable.

**Reference:** RM-254 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Warehouse statuses: Confirmed, Prepped, On location, Returned
- Task statuses

**Configuration and dependencies:**

- Only the Prepped warehouse status can be reordered; Confirmed, On location and Returned are locked.

### Financial settings

Financial configuration includes the settings used by quotations, invoices and accounting.

**Reference:** RM-255 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Factor groups
- Discount groups
- VAT schemes
- VAT classes
- Ledgers
- Invoice moments
- Payment terms
- Payment methods
- Additional conditions
- Electronic invoicing

### Number series

Number series are configurable. Invoices allow selection of a number series.

**Reference:** RM-256 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Number series
- Default series

## 11. Configuration — Data administration

### History logs

History logs are available as an add-on and appear as tabs on projects, equipment, contacts and staff records.

**Reference:** RM-257 · **Plan:** History Logs add-on · **Verified live:** yes

### Backups

The workspace configuration includes Backups.

**Reference:** RM-258 · **Plan:** Not specified · **Verified live:** yes

### Empty database

Empty database is a workspace reset option. It was observed as a setting and is not required for normal operation.

**Reference:** RM-259 · **Plan:** Not specified · **Verified live:** yes

**Actions:** **Empty database**

## Document templates by type

| Type | Count |
|---| ---| 
| Quotation | 4 |
| Contract | 5 |
| Invoice | 2 |
| Packing slip | 1 |
| Call sheet | 2 |
| Project document | 4 |
| Equipment slip | 1 |
| Combination slip | 1 |
| Crew schedule | 1 |
| Inspection report | 1 |
| Purchase order | 1 |
| Total | 23 |

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Configure company details, time and location, users, roles and teams.
2. Configure numbering, financial settings, document templates and warehouse statuses.
3. Connect accounting integrations, the webshop, or API and automation tools as required.
4. Use saved statistics or Add statistic to analyse projects, equipment and subrentals.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| User roles | Govern access to the workspace. |
| Document templates and Letterhead | Affect documents generated from projects and financial records. |
| Financial configuration | Affects equipment pricing, project financials and invoices. |
| Accounting integrations | Receive exported invoice data. |

## Details not recorded

- The exact Statistics export file formats were not recorded.
- Webhook event types, API scopes, backup formats and backup retention were not recorded.
