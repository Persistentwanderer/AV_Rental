# 05 — Quoting, invoicing and financials

Financial functions cover project profitability, quotations, contracts, invoices and supplier purchase orders. The central Financial menu contains Invoices, To be invoiced and Purchase orders.

[Back to package overview](../README.md)

## Contents

1. Projects — Financial
2. Quotations and contracts — Project quotations
3. Quotations and contracts — Quotation preview
4. Quotations and contracts — Quotation editor
5. Invoices — Invoices list
6. Invoices — Invoice editor
7. Invoices — Invoice preview
8. To be invoiced
9. Purchase orders
10. Financial configuration — Factor groups
11. Financial configuration — Discount groups
12. Financial configuration — Invoice moments
13. Financial configuration — Payment terms and methods
14. Financial configuration — VAT and ledgers

## 1. Projects — Financial

### Project financial indicators

The Financial tab displays indicators for the amount invoiced, profit margins based on estimated, planned and actual costs, and the total discount.

**Reference:** RM-114 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoiced percentage and amount
- Profit on estimated costs
- Profit on planned costs
- Profit on actual costs
- Discount amount
- Discount percentage

### Project profit and loss breakdown

The Financial overview breaks the project down by category and provides a total row.

**Reference:** RM-115 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Category
- Estimated costs
- Planned costs
- Actual costs
- Revenue
- Discount
- Profit
- Total

**Configuration and dependencies:**

- Categories: Rental, Sale, Crew, Transport, Services, Additional costs and Insurance.
- Rental, Sale, Crew, Transport, Services and Additional costs were shown as expandable rows.
- The Crew category is retained here only as a financial cost category.

### Project pricing adjustments

Below the financial overview, the project shows its discount, totals before and after VAT, and VAT scheme. The total excluding VAT can be locked or unlocked.

**Reference:** RM-116 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Discount %
- Total excl. VAT (lock/unlock)
- VAT scheme
- Total incl. VAT

**Actions:** **Lock total**, **Unlock total**

### Project invoice summary

The Financial tab lists the project's invoices with their dates, amounts and status.

**Reference:** RM-117 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoice number
- Invoice date
- Due date
- Price excl. VAT
- Outstanding amount
- Status

**Actions:** **Add invoice**

### Project financial conditions

The Financial tab's conditions section stores additional conditions, the refundable deposit and the invoice moment.

**Reference:** RM-118 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Additional conditions (rich text)
- Refundable deposit (€)
- Invoice moment

**Actions:** **Apply template**

**Configuration and dependencies:**

- An observed invoice moment was 100% up front.

## 2. Quotations and contracts — Project quotations

### Quotations

Quotations are created from the project's Financial tab. The quotations table lists each quotation and its version, status and customer activity.

**Reference:** RM-119 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Number/Version
- Status (e.g. Unpublished)
- Views
- Due date
- Price
- Change-request counter

**Actions:** **Add quotation**, **Edit**, **View**, **Download**, **Duplicate**, **Delete**

**Configuration and dependencies:**

- Edit, View, Download, Duplicate and Delete are in the quotation row menu.
- Documents use Document templates and Letterhead.

### Contracts

The project's Financial tab has a Contracts section alongside Quotations.

**Reference:** RM-120 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Contracts

**Configuration and dependencies:**

- Contracts can be generated from projects.

### Online quotes

The Online quote panel in the quotation preview publishes a shareable link. Clients can request changes and sign digitally.

**Reference:** RM-121 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Shareable link
- Status
- View count
- Change-request counter

**Actions:** **Publish**

**Configuration and dependencies:**

- Online quote configuration includes default introduction text, a background image, an optional password and terms and conditions.

### Digital signing

Digital signing allows customers to sign documents digitally, including online quotes.

**Reference:** RM-122 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Allow digital signing
- Allow comment when signing
- Allow signing expired documents
- Signing-page logo

### Branded financial documents

Document templates and Letterhead control the branding and layout of customer documents.

**Reference:** RM-123 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Document templates
- Letterhead

**Actions:** **Select template**, **Select letterhead**

**Configuration and dependencies:**

- See 09-statistics-integrations-and-configuration.md.

### Online quote configuration

Online quotes have configurable presentation and access settings.

**Reference:** RM-124 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Default introduction text with variables
- Background image
- Optional password on quote page
- Terms-and-conditions toggle
- Terms-and-conditions link

## 3. Quotations and contracts — Quotation preview

### Quotation preview

The quotation preview shows the generated document together with its history and related information.

**Reference:** RM-125 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Document history
- Project information
- Client information
- Internal notes

**Actions:** **Regenerate**, **Edit**, **Duplicate**, **Email**, **Download**, **Close**

### Quotation layout

The preview's Layout panel selects the template and letterhead used for the quotation.

**Reference:** RM-126 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Template
- Letterhead

## 4. Quotations and contracts — Quotation editor

### Quotation editor

The quotation editor defines the recipient, numbering, dates and subprojects covered by a quotation.

**Reference:** RM-127 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Client
- Contact person
- Number series
- Number
- Date
- Due date
- Subproject selection
- Subproject total

**Actions:** **Close**, **View**, **Generate**, **Generate with document settings**

**Configuration and dependencies:**

- A warning is shown if the due date is after the project start.

### Quotation document text

The quotation's document text is edited in a rich-text editor.

**Reference:** RM-128 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Rich-text document text
- Variables

**Actions:** **Fill in with AI**, **Add variable**, **Apply template**

## 5. Invoices — Invoices list

### Invoice list

The central Invoices list supports searching, filtering and selecting multiple invoices. Selecting invoices displays a bulk action bar.

**Reference:** RM-129 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Number
- Account manager
- Client
- Payment date
- Notes
- Price excl. VAT
- Date filter
- Tags
- Filters

**Actions:** **Add invoice**, **Search**, **Views**, **View**

### Invoice payment actions

Invoices support payment reminders and payment editing.

**Reference:** RM-130 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Payment reminder**, **Edit payments**

### Invoice record actions

The invoice selection menu provides editing, navigation and document actions.

**Reference:** RM-131 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Edit (Alt + E)**, **Open project**, **Create credit note**, **Duplicate (Alt + D)**, **Add tags**, **Download PDF files**, **Delete**

### Accounting and e-invoice exports

Invoices can be exported for accounting software and electronic invoicing. The menu also provides column export, re-export and an option to exclude invoices from accounting export.

**Reference:** RM-132 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Export for accounting software and e-invoices**, **Export columns**, **Re-export to accounting software**, **Do not export to accounting software**

**Configuration and dependencies:**

- Native accounting integrations include QuickBooks, Xero and Exact Online.

## 6. Invoices — Invoice editor

### Invoice client details

The invoice editor shows the client contact, address and contact person.

**Reference:** RM-133 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Contact
- Address
- Contact person

**Actions:** **Make default**

### Invoice header details

The Details panel contains numbering, dates, payment terms and customer references.

**Reference:** RM-134 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Number series
- Number
- Date
- Due date
- Payment term
- Purchase order reference
- Buyer reference

**Configuration and dependencies:**

- Number series and Payment terms are configurable.
- The inspected invoice used the Default number series and a 14-day payment term.

### Invoice moments and subprojects

For the linked project, the editor allows selection of the invoice moments and subprojects to invoice.

**Reference:** RM-135 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoice moments
- Selected subprojects
- Total

**Configuration and dependencies:**

- An observed invoice moment was 100% before first project day.

### Partial invoices

Partial invoices can be created by percentage or by a fixed amount.

**Reference:** RM-136 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Percentage of partial invoice
- Invoice amount

### Extra invoice lines

Additional invoice lines can be added, including lines with negative amounts.

**Reference:** RM-137 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoice lines

**Actions:** **Add extra invoice lines**

**Configuration and dependencies:**

- Extra equipment added in the warehouse is automatically synchronised to the invoice.

### Deduct previous invoices

Invoices to subtract deducts earlier invoices, such as deposits, from the current invoice.

**Reference:** RM-138 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoices to subtract

### Invoice VAT breakdown

The invoice shows a VAT breakdown for each applicable rate.

**Reference:** RM-139 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- VAT per rate

**Configuration and dependencies:**

- VAT depends on VAT schemes and VAT classes.

### Templated invoice text

Invoice text can use templates containing variables.

**Reference:** RM-140 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Templated text
- Variables

**Configuration and dependencies:**

- Related configuration: Document templates.

### Invoice ledger mapping

Ledger codes are configured on equipment items rather than directly on the invoice.

**Reference:** RM-141 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Credit ledger
- Debit ledger

**Configuration and dependencies:**

- Set on the equipment item's Data tab.

### Invoice editor controls

The invoice editor provides controls to close, view or generate the invoice, plus an additional menu.

**Reference:** RM-142 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Close**, **View**, **Generate**

## 7. Invoices — Invoice preview

### Electronic invoice validation

Each invoice preview includes a live validation panel with expandable results for three electronic invoicing standards.

**Reference:** RM-143 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- UBL-2.3
- ZUGFeRD / Factur-X
- Peppol BIS 3.0

**Configuration and dependencies:**

- Contacts have a separate Electronic invoicing tab. Electronic invoicing is also a configuration area.

### Regenerate invoice document

The preview provides Generate. In one inspected invoice, the preview stated that there was no file for the item and offered to generate one.

**Reference:** RM-144 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Generate**

### Invoice details panel

The preview side panel displays invoice metadata.

**Reference:** RM-145 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Invoice status
- Invoice number
- Created by
- Created on
- Price incl. VAT

### Invoice payments and outstanding balance

The preview shows payments and the outstanding balance.

**Reference:** RM-146 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Payments
- Outstanding balance

**Actions:** **Edit payments**

### Approved platform status

The preview displays the invoice's sending status for the approved electronic invoicing platform.

**Reference:** RM-147 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Approved platform status

### Linked project and client

The preview links to the associated project and client.

**Reference:** RM-148 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Project name
- Project number
- Project status
- Client

**Actions:** **View project**

## 8. To be invoiced

### Pending invoice queue

To be invoiced lists due invoice moments for projects and subprojects.

**Reference:** RM-149 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Project
- Subproject
- Due invoice moment

**Actions:** **Create invoice**

**Configuration and dependencies:**

- Depends on configured Invoice moments.

## 9. Purchase orders

### Supplier purchase orders

Purchase orders tracks orders placed with suppliers and compares their costs.

**Reference:** RM-150 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Supplier
- Owner
- Order date
- Delivery date
- Status
- Costs comparison
- Approved costs
- Linked costs

**Configuration and dependencies:**

- Projects also have a Purchase orders tab.
- Subrentals can be linked using Add to purchase order.

## 10. Financial configuration — Factor groups

### Multi-day rental factors

Factor groups define pricing curves for multi-day rentals by mapping rental duration in days to a multiplier of the daily price. The configuration includes a live preview tool with sample equipment.

**Reference:** RM-151 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Factor groups
- Rental duration (days)
- Multiplier of daily price
- Live preview with sample equipment

**Configuration and dependencies:**

- A factor group is assigned on each equipment item's Data tab.

### Default day-multiplier curve

The Default factor group maps rental duration to the following multipliers.

**Reference:** RM-152 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- 1 day(s): 1
- 2 day(s): 1.5
- 3 day(s): 2
- 4 day(s): 2.4
- 5 day(s): 2.8
- 6 day(s): 3
- 7–13 day(s): Increases by approximately 0.2–0.4 per day; individual values not recorded
- 14 day(s): 5.8
- 15–21 day(s): 6
- 22–28 day(s): 7
- 29–35 day(s): 8
- 36–10,000 day(s): 10

## 11. Financial configuration — Discount groups

### Discount groups

Discount groups are named groups, such as Rental and Sales, linked to equipment and customers.

**Reference:** RM-153 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Rental
- Sales
- Linked equipment
- Linked customers

**Configuration and dependencies:**

- Assigned on the equipment item's Data tab and linked to customers. Projects also have a project discount percentage.

## 12. Financial configuration — Invoice moments

### Invoice moment configuration

Invoice moments control when projects appear in To be invoiced. Each defines the percentage invoiced before and after the event.

**Reference:** RM-154 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- 100% up front (Invoice before event starts): 100% before / 0% afterwards
- 50/50 (50/50): 50% before / 50% afterwards
- Invoice afterwards (Fulfill within %s days): 0% before / 100% afterwards
- After agreement: 0% before / 0% afterwards

**Configuration and dependencies:**

- For 100% up front, the full amount is invoiced before the first day.
- Selected in the invoice editor and on the project's Financial tab.
- Due moments appear in To be invoiced.

## 13. Financial configuration — Payment terms and methods

### Payment terms

Payment terms are configurable and selectable on invoices.

**Reference:** RM-155 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Payment terms
- 14 days (observed example)

### Payment methods

Payment methods are configurable.

**Reference:** RM-156 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Payment methods

### Additional conditions

Additional conditions are available in the financial configuration. On a project, additional conditions are entered as rich text, and a template can be applied.

**Reference:** RM-157 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Additional conditions

**Actions:** **Apply template**

## 14. Financial configuration — VAT and ledgers

### VAT schemes

VAT schemes are configurable.

**Reference:** RM-158 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- VAT schemes

### VAT classes

VAT classes are configurable and assigned to equipment items.

**Reference:** RM-159 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- VAT classes

**Configuration and dependencies:**

- Invoices display a breakdown per VAT rate.

### Ledgers

Ledgers define accounting codes. Equipment items have separate credit and debit ledgers.

**Reference:** RM-160 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Ledgers
- Credit ledger
- Debit ledger

### Financial number series

Number series are configurable and can be selected in the invoice editor.

**Reference:** RM-161 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Fields, columns or values:**

- Number series

## Default factor group

| Rental duration (days) | Multiplier of daily price |
|---| ---| 
| 1 | 1 |
| 2 | 1.5 |
| 3 | 2 |
| 4 | 2.4 |
| 5 | 2.8 |
| 6 | 3 |
| 7–13 | Increases by approximately 0.2–0.4 per day; individual values not recorded |
| 14 | 5.8 |
| 15–21 | 6 |
| 22–28 | 7 |
| 29–35 | 8 |
| 36–10,000 | 10 |

## Invoice moments

| Name | Description | Before | Afterwards |
|---| ---| ---| ---| 
| 100% up front | Invoice before event starts | 100% | 0% |
| 50/50 | 50/50 | 50% | 50% |
| Invoice afterwards | Fulfill within %s days | 0% | 100% |
| After agreement | — | 0% | 0% |

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Review the project's financial overview, including estimated, planned and actual costs, discounts, insurance and the refundable deposit.
2. Create a quotation with Add quotation and use online quotes and digital signing for customer approval.
3. Manage contracts from the same Financial tab.
4. Create an invoice from the project or from a due entry in To be invoiced.
5. Select invoice moments and subprojects, set a partial percentage or amount if needed, add extra lines, and subtract earlier invoices.
6. Generate the invoice, review electronic invoice validation, and record payments with Edit payments.
7. Send payment reminders or create credit notes as needed, and export invoices to accounting software.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Contacts | Provide client billing details, payment settings and electronic invoicing details. |
| Equipment Data | Provides prices, factor groups, discount groups, VAT classes and ledger codes. |
| Number series | Controls invoice numbering. |
| Invoice moments | Controls when project amounts become due for invoicing. |
| Payment terms | Provides the payment term selected on an invoice. |
| Warehouse | Adds extra warehouse items to the invoice automatically. |
| Subrentals | Contributes subrental costs to project margins and can link to purchase orders. |

## Details not recorded

- The exact file formats offered by Export columns and the accounting export were not recorded.
- The individual Default factor-group multipliers for days 7 to 13 were not recorded; they increase by approximately 0.2–0.4 per day, reaching 5.8 on day 14.
- The field-level editors for contracts and purchase orders were not recorded.
