# P1 workflows and verification

The [feature checklist](rentman-parity-todo.md) tracks feature scope. The [safety checks](safety-todo.md) still apply. Use the existing migration procedure in the [README](../README.md) to install new DocTypes, list actions, reports and Desk scripts.

## Projects and fleet

- **#010, #025, #026** — Project progress follows issue, return and missing events. Services and additional costs each take a quantity, internal unit cost and optional customer rate. A positive customer rate requires an Item. Internal costs reduce projected margin. Only customer charges appear on quotes and invoices.
- **#034, #035** — A project type supplies pricing and buffer defaults on selection. A manager can save a reusable snapshot from Planning. Apply it to an empty draft. Lists, line hierarchies and schedules move relative to the draft start. The destination supplies warehouse and customer. Templates exclude contacts, incidents, assigned units, vehicles, discounts and invoices. Check the draft end and rates before confirming.
- **#078, #192, #193** — Fleet Vehicle links on lists and sub-hire runs feed the Day Board alongside crew shifts. Overlaps are warnings. Pickup windows take precedence over the full rental window. Existing free-text vehicle references remain usable. A linked vehicle supplies the truck capacity, checked again at dispatch under the project gate. MOT and service dates are planning records.

## Availability

- **#104** — Shortage reasons show competing bookings, non-working turnaround, holds and quarantine at the worst point in the requested interval. Restricted users see aggregate quantities.

- **#036, #249** — Select an ERPNext Holiday List on the project. Non-working dates pause turnaround and exclude elapsed closed time before rounding rental days and applying the pricing profile. Stock remains reserved through closure. Consumables stay flat rate. Editing a linked calendar recalculates affected line estimates. A project-type change that changes the profile recalculates rental days. Check manual day overrides on affected lines. Signed snapshots and ERPNext invoices stay unchanged.

## Warehouse and workshop

- **#044** — Select up to 100 Gear Product References with linked Items and add them to a Gear List in one action.
- **#086, #087, #089, #094** — Open Warehouse → Packing List on a saved Gear List. The header shows fulfilment and capacity. Columns and grouping persist per user in the current browser. Row actions use existing record permissions. Notes go to the internal Rental Line timeline. Issued gear cannot be swapped.
- **#164** — A manager can clear one registered, ready unit for a documented minor cosmetic repair in progress or awaiting parts. Clearance only releases that ticket. Legacy open tickets without recorded clearance block use even if the old quarantine box was unchecked. Changes to the issue, unit, severity, quantity, warehouse or status revoke it. Independent safety gates remain in force.
- **#169** — Rental Unit list actions filter inspection due dates and apply a Bench QC template to up to 50 distinct units. Each checklist requires its own observations. Failures use the normal quarantine path. Use Record Safety Inspection separately to record explicit outcomes and evidence for due units. The server checks each scheduled type and uses the existing interval. Passing a dated inspection cannot clear failed Bench QC.
- **#166, #172** — Print a Rental Repair Report from a ticket for supplier returns. Repair History lists visible tickets or groups repair cost by Item in the site's ticket currency.

- **#105, #106** — On Equipment Availability use Resolve under Shortage incl. Holds. Available actions depend on permissions. Sub-hire and material transfer open unsaved drafts. Substitution changes the selected unissued line after checking its current SKU. Confirm the affected project and review rates before ordering.

## Customer requests

- **#065, #240** — Use Webshop Settings on Item or edit the linked Gear Product Reference. Only explicitly published active stock products with positive online daily rates appear. Use one catalogue currency, the site default. Multiple references for one Item are managed in the filtered reference list.
- Guest browsing is off by default. After checking which daily rates are suitable for public display, a System Manager can enable **Show published products and daily rates to guests** in AV Rental Settings. Visitors to `/rental_request` can search by name and see featured labels and rates. They must sign in to choose quantities and dates. Unpublished, disabled, non-stock and unpriced products stay hidden. Disabling the setting restores the login redirect.
- **#033, #237, #238** — Signed-in customers use `/rental_request` or the same-origin widget below. Quantities, dates in site time and optional notes produce an immutable Rental Request. Rates and product links come from the server. Review the requester, match a Customer and choose Company and Warehouse before clicking Create 2nd Hold. Repeating the action returns the original non-blocking hold. This does not confirm availability or create an invoice.
- Choose **Collection** or **Delivery** on the form. Delivery requires a plain text address of up to 500 characters. The request keeps the original instructions. Review them on the 2nd Hold before conversion. The project keeps the delivery address separate from the venue. Older integrations can omit both fields, leaving the choice undecided. The choice does not book transport or add a fee.
- New companies use `/customer_intake`. Staff approve a Customer Intake before a Customer is created. Dated rental or crew briefs use `/job_enquiry` and then continue on the rental request or quote path. See [customer intake](customer-intake.md).

```html
<iframe title="Rental request" src="/rental_request?embed=1" width="100%" height="720"></iframe>
```

## Lost Gear

- **#170** — Filter Lost Gear by project. Record Found reconciles missing quantities and serials. Check recovered equipment back in separately. Draft Project Invoice uses full project billing and links each replacement line to its latest loss or recovery event. Only submitted, linked positive charges for the current missing quantity show Billed. Recovery after billing flags the invoice for review. Cancelled invoices are excluded. Invoice details require invoice read access.
- Billing a loss keeps missing stock unavailable. Finance and inventory staff handle credit notes, historical or partial invoice reconciliation and any physical stock write-off separately in ERPNext. The report never posts a stock adjustment.

## Verification

Run `./scripts/verify-security.sh` locally. On a disposable `safety.localhost` with demo records, run `bench --site safety.localhost execute av_rental.p1_checks.run` before the concurrent and browser suites. The P1 suite rolls back each case. The [CI workflow](../.github/workflows/domain-tests.yml) shows the order and browser fixture setup.

## Compare suppliers and receive sub-hired equipment

1. In **Equipment Availability**, select **Resolve → Compare suppliers**. The new Sub Hire RFQ starts with the report's item, shortage quantity and date range. Check the actual hire dates and choose the project and gear list. Rental Managers, Stock Users and System Managers can save comparisons.
2. Enter each supplier once. Leave quantities at zero while waiting for a response. Record offers manually, with a quote reference and daily rate in company currency. Save to compare offer and allocated costs using the same three-day week as Sub Hire Order. The app sends no requests to suppliers.
3. Allocate the required quantity across one or more offers and save. Recheck availability before choosing **Create requested orders**. This locks the comparison and links each selected row to one Requested Sub Hire Order. The action creates no purchase orders or confirmed supply. Use **Orders** to check dates, logistics, prices and supplier confirmation separately.
4. **Warehouse Day Board** shows confirmed arrivals by courier ETA or pickup start, falling back to the hire start. Returns use the hire end. Today's board includes overdue movements. The warehouse filter uses the linked gear list.
5. Use **Receive full order** only after checking the entire delivery. This records the receipt time on the rental order. Partial or disputed deliveries need staff review. Open the order to record **Returned to Supplier** after handback. These actions do not post ERPNext stock or purchasing documents.
