# P2 workflows and verification

Follow the [migration steps](../README.md) to sync reports, fields, workspace and Desk actions. The [safety release checks](safety-todo.md) remain separate.

## Planning reports

- **#211, #221–228** — The AV Rental workspace links to Revenue by Rental Equipment and displays its report chart. Select one company and an inclusive date range. Use List for Item Group subtotals and a grand total, Data for the contributing records and the chart controls for a bar or line chart of the top 15 by revenue. Filter by SKU, gear type, group, brand and stock. Check rows and use Export Selected to choose CSV columns. Select only detail rows when summing an export.
- Rental revenue is the planned net equipment line amount prorated by elapsed usage time, excluding drafts, cancellations and consumables. Rental lines must use the company currency. This report does not recognise payments, tax, extension fees or services. Unit-days measure quantity times elapsed days. Price and discount averages are weighted by planned unit-days. Owned usage excludes sub-hired lines. Usage and repair percentages divide unit-days by current company stock times period days. Missing capacity yields blank ratios. Overlapping tickets can exceed 100%. Repair costs count in the period opened. Open repair time stops at the current time. Use site-currency tickets with the matching company currency.
- **#113, #220** — Subrental Analytics groups non-cancelled estimates by supplier, prorates overlapping cost and duration, and counts logistics blocks. On-time performance compares the first recorded Received timestamp to Needed From. Historical receipts without timestamps stay outside the denominator.
- **#217** — Projects by Type groups visible overlapping jobs by type and status, including untyped projects.

## Contact information

- **#177, #179, #183** — Contact holds optional travel and access instructions. Keep secrets out of notes. Customer stores the electronic endpoint scheme and identifier as text. New projects and customer changes copy internal planning instructions. Edits to the project copy stay local and outside the online quote.

## Warehouse and intake

- **#100** — Open Scan Checkout / Check-In on the same list from separate staff accounts. A heartbeat every five seconds shows each account’s mode and staged count. Inactive peers disappear after 20 seconds. Counts are advisory. Each operator commits through the existing atomic, retry-safe scanner path. Two tabs under one account share one indicator.
- **#101** — Use Zebra Labels on Gear List, Item or Rental Unit to download one ZPL file for a 4 × 2 inch 203 dpi target. Inspect the file before sending to a printer. For a Zebra DataWedge profile, associate the warehouse browser, enable scanner input and [keystroke output](https://techdocs.zebra.com/datawedge/8-1/guide/output/keystroke/), enable [basic formatting](https://techdocs.zebra.com/datawedge/7-5/guide/process/bdf/) with data and a single Enter suffix, and disable duplicate intent output. For USB HID use a keyboard wedge with the same suffix. Start on an empty test list. Verify one decoded row per trigger before committing. Physical printer, scanner and depot tests are pending.
- **#242** — Managers can choose Import SKU and Qty on an empty list in a draft. Use a UTF-8 CSV, a single XLSX worksheet or a text PDF of up to ten pages. Include only exact active stock SKUs and positive whole quantities with an optional first row of SKU and Qty. The maximum is 200 unique rows or 2 MiB. Use trusted files. Image-only PDFs, formulas and ambiguous matches require correction. Review all rows before approval. The server reparses the submitted file and refuses changed previews or a nonempty target.
- **#050, #241** — Fill in with AI is opt-in. Administrators can set the site configuration key `av_ollama_model` to an installed local model. Leave it empty to disable generation. The [Ollama generate endpoint](https://docs.ollama.com/api/generate) is fixed to loopback port 11434, or the private Compose service `ollama` when `av_ollama_docker` is set to integer 1. No service is installed by this app. Only the manager's pasted text is sent. Check the original manufacturer documentation for every suggestion. The preview fills empty fields on the unsaved product only. The regression uses a simulated response.

## Automation recipes (#235)

Use a test tenant and synthetic records. Do not connect real customer or warehouse data without approval. Use an HTTPS receiver with authentication, keep receiver URLs and credentials outside source control, and disable the webhook while configuring it.

1. For a Zapier Catch Hook or an n8n Webhook node, choose POST, then configure a Frappe Webhook on **Rental Event**, event **after_insert**, method POST, body type Form URL-Encoded. In Webhook Data map just `name`, `event_type` and `qty` to keys with identical names. Example decoded fields are `name=RE-001`, `event_type=Issue`, `qty=1`. Omit serials, reasons, actor details and signatures. Enable a secret and verify the Frappe signature at a trusted receiver before triggering downstream changes.
2. In Zapier filter on `event_type` and use storage keyed by `name` to skip repeats. In n8n use a persistent unique key for `name`, then route Issue and Partial Return separately. Record the key and processing outcome so failed deliveries can be retried.
3. For a read-only polling alternative, use an HTTP Request node with a dedicated least-privilege account. Send GET to `/api/resource/Rental%20Event` with `fields=["name","event_type","qty"]`, `order_by=creation asc,name asc`, `limit_page_length=100` and increment `limit_start` by 100 until a short page. Use the same deduplication key. Supply Frappe token authentication through the connector’s credential store. Confirm a restricted account cannot retrieve another project. Never replay a delivery into an issue or return mutation.

## Fresh demo tenants (#259)

On an isolated local Compose project with its backend running, set DB_PASSWORD and ADMIN_PASSWORD in the shell. Run `scripts/demo-tenant.sh demo-january.localhost empty` or replace `empty` with `seed` to include Harbour Lights. Empty retains ERPNext and app setup defaults. Reset by creating a new name. The helper has no destructive mode and leaves existing sites intact. Configure the local frontend site header separately when switching sites.

## Invoice delivery (#147)

Accounts staff with access to a submitted invoice and its rental project can open Delivery History. Record a platform, reference, status and evidence from the provider. The append-only log rejects backward transitions and deduplicates identical receipts. Retries need a new reference. This workflow records manual observations and does not send invoices or assert provider acceptance.

## Accounting exports (#132, #229–231)

Use Accounting Export on a submitted Sales Invoice. The action requires an accounts or system manager role or Accounts User, invoice read/export permission and read access to any linked rental project. Re-export from the same button. Exclude from Accounting Export blocks downloads in this workflow. No file is sent and no ledger posting is made.

Configure each enabled format under `av_invoice_exports` in the site configuration, keyed by ERPNext company name. Replace example IDs, tax mappings, legal entity and payment information before use. Omit an entire target to disable it. Zero tax uses key `"0"`. Use a separate approved mapping for each tax treatment. Keep files private and verify in the destination's sandbox before use.

```json
{
  "av_invoice_exports": {
    "Example Company": {
      "quickbooks": {"currency":"EUR","tax_codes":{"19":"VAT19"}},
      "xero": {"currency":"EUR","tax_codes":{"19":"VAT19"},"accounts":{"Sales - EC":"4000"}},
      "sage": {
        "currency":"EUR","tax_codes":{"23":"T1","13.5":"T2"},
        "customers":{"CUST-001":"C001"},"accounts":{"Sales - EC":"4000"}
      },
      "accountsiq": {
        "currency":"EUR","tax_codes":{"23":"STANDARD","13.5":"REDUCED"},
        "customers":{"CUST-001":"C001"},"accounts":{"Sales - EC":"4000"}
      },
      "exact": {
        "currency":"EUR","journal":"70","tax_codes":{"19":"V19"},
        "customers":{"CUST-001":"replace-with-account-uuid"},
        "items":{"CAM-1":"replace-with-item-uuid"}
      },
      "xrechnung": {
        "name":"Example Company","country":"DE","street":"Example 1","city":"Bonn","postcode":"53111",
        "scheme":"EM","endpoint":"billing@example.org","contact":"Accounts","phone":"+49 228 000000",
        "email":"billing@example.org","vat_id":"replace-with-seller-vat-id",
        "iban":"replace-with-approved-iban","units":{"Nos":"C62"}
      }
    }
  }
}
```

- The [QuickBooks invoice importer](https://quickbooks.intuit.com/learn-support/en-global/help-article/import-export-files/import-multiple-invoices/L7E9Xrd8l_ROW_en) takes the CSV column mapping and day/month/year dates. Check customer and item matches before accepting any new records.
- The [Xero US invoice template](https://central.xero.com/0/article/Import-customer-invoices-US) uses month/day/year dates. Enter exact account and tax codes. The export uses ERPNext customer names and item codes.
- The [Exact Online sales invoice](https://support.exactonline.com/community/s/article/All-All-DNO-Content-api--example-sales-invoice?language=en_GB) export is a reviewable JSON draft for an integration that maps customer and item UUIDs. Check the target journal, currency and payment terms. The export does not authenticate or call an API.
- Exports support a single rate on tax-exclusive line totals in a two-decimal currency. They reject returns, negative lines, multiple instalments, invoice-level discounts, adjustments and mismatched totals. Destination import, tax code correctness and any production posting remain unverified.

### Sage 50 and AccountsIQ review files

Choose the relevant review CSV in Accounting Export. Replace the illustrative tax codes with the company's approved mappings. Map ERPNext Customer IDs to account references and each income account to its destination ledger code. Use the company base currency. The file groups net amounts by mapped code, calculates VAT per group and stops if their sum differs from the submitted VAT. Missing mappings, unsafe cells or foreign exchange also stop the download.

- The [Sage 50 audit trail](https://gb-kb.sage.com/portal/app/portlets/results/viewsolution.jsp?solutionid=250321114601443) layout uses SI, day/month/year dates and a blank department. Account references and nominal codes allow eight characters, invoice references allow 30 and tax codes run from T0 to T99. Check grouping and payment terms separately.
- The [AccountsIQ sales batch](https://help.accountsiq.com/en_GB/283452-how-does-batch-invoicing-work) worksheet includes the invoice reference, currency and due date. Each batch line can create a separate invoice. Review multi-account invoices together before transferring figures. Check customer terms, dimensions and currency in AccountsIQ.

Both downloads are review worksheets. Neither has been certified for direct import. No file is uploaded or posted by the rental app.

## Electronic invoice validation (#143)

Open **Electronic Invoice Validation** on a saved Sales Invoice or open its standard Desk print preview. The sidebar runs all three checks automatically. Expand each result to see its scope, rule identifiers and findings. An Accounts User, Accounts Manager or System Manager needs read and print access to the invoice and read access to any linked Rental Project. Excluded and canceled invoices are skipped. A saved draft can be checked before posting. Accounting Export still requires a submitted invoice and export permission.

Enter a **Buyer Reference** and **Service Date** when applicable. Editing either field reruns validation. Recheck repeats the checks with the current values. These inputs affect this preview only. If the invoice changes, reload the saved document. The preview neither posts nor transmits an invoice and creates no delivery record.

| Preview | What a pass covers |
| --- | --- |
| [UBL 2.3](https://docs.oasis-open.org/ubl/os-UBL-2.3/UBL-2.3.html) | The generated UBL 2.3 Invoice passes the OASIS XML schema. This check is structural. |
| [ZUGFeRD 2.6 / Factur-X 1.10](https://fnfe-mpe.org/factur-x/factur-x_en/) | The generated Cross Industry Invoice passes the EN 16931 XML profile schema and Schematron. The PDF/A-3 container, attachment and visual consistency are outside this XML check. |
| [Peppol BIS Billing 3.0](https://docs.peppol.eu/poacc/billing/3.0/) | A separate UBL 2.1 document passes its schema, CEN EN 16931 and OpenPeppol May 2026 billing rules. A pass cannot establish network registration or delivery. |

### Setup and limits

Rebuild the image, migrate the site and reload Desk. The [installer](../scripts/install-invoice-rules.py) verifies the hashes of the OASIS archive, KoSIT UBL 2.1 schema bundle and [PHIVE Peppol](https://repo.maven.apache.org/maven2/com/helger/phive/rules/phive-rules-peppol/5.1.4/) and [ZUGFeRD](https://repo.maven.apache.org/maven2/com/helger/phive/rules/phive-rules-zugferd/5.1.4/) artifacts during the build. Validation runs locally in a separate process with a 30-second timeout. For a non-Docker bench, install `saxonche==13.1.1` alongside Frappe's lxml and run `env/bin/python /path/to/AV_Rental/scripts/install-invoice-rules.py` from the bench. To use downloaded archives, supply `--cache` with their directory.

Configure `av_invoice_exports` for the invoice company as above. Put the seller fields in `einvoice`, using the same keys as `xrechnung`. The latter is the fallback when no preview-specific mapping exists. Use the company's two-letter country code, VAT ID, IBAN, unit mappings and actual electronic address and scheme. Enter the buyer's endpoint fields on Customer and select an invoice billing address linked to that customer. The German example's email scheme can trigger Peppol rule CL008. Check the [electronic address scheme list](https://docs.peppol.eu/poacc/billing/3.0/codelist/eas/) before configuring participants.

The preview supports domestic sales with one positive, tax-exclusive standard VAT rate, two-decimal amounts and a credit transfer. Unsupported tax treatments, adjustments, returns, POS payments, multiple instalments, missing mappings and inconsistent totals produce findings. Each generated XML document is limited to 5 MB. Results show up to 30 findings per profile, errors first. A missing validator, timeout or unusable report gives **Validation unavailable**. Resolve warnings and check the applicable destination requirements before sending.

## German UBL preflight (#132)

The XML target is a narrow XRechnung 3.0 profile. It uses a German customer billing address on the invoice, the buyer's Customer endpoint, a buyer reference and a service date. The seller must be German and use EUR, an approved IBAN, mapped units and one standard category VAT rate of 7% or 19%. The exporter checks totals and required fields. The separate CLI verifies the exported XML locally against the pinned [KoSIT validation configuration](https://github.com/itplr-kosit/validator-configuration-xrechnung/blob/master/docs/usage.md). This is an offline pre-send step. No files are uploaded to the validator publisher.

Install a Java runtime. Download the [standalone validator 1.6.3](https://repo.maven.apache.org/maven2/org/kosit/validator/1.6.3/validator-1.6.3-standalone.jar) and [XRechnung 3.0.2 configuration dated 2026-08-31](https://github.com/itplr-kosit/validator-configuration-xrechnung/releases/download/v2026-08-31/xrechnung-3.0.2-validator-configuration-2026-08-31.zip). Supply the original files unchanged. The script checks their SHA-256 digests before running.

```sh
python3 scripts/test-xrechnung.py --jar /path/to/validator.jar --config /path/to/config.zip
python3 scripts/validate-xrechnung.py invoice.xml --jar /path/to/validator.jar --config /path/to/config.zip
```

Require exit status zero and review any warnings before release. Both the synthetic invoice and an ERPNext invoice from a rolled-back test passed. A changed payable total failed BR-CO-16 and a malformed invoice type failed the UBL schema. Keep this destination-specific check for the actual German export. The preview uses separate XML profiles.

## Regression suites

Run `./scripts/verify-security.sh` for offline coverage. On a disposable site follow the [test protocol](security-and-safety-testing-protocol.md). The [P2 site checks](../apps/av_rental/av_rental/p2_checks.py) roll back each scenario. The browser fixtures use temporary accounts and committed demo data. The Java validator regression above is separate from the offline suite.

To verify the ERPNext-generated sample, run the following against the disposable demo site before the concurrency checks. Keep this sample local. The command rolls back its synthetic invoice, endpoint and address.

```sh
docker compose exec -T backend bench --site safety.localhost execute av_rental.p2_checks.validation_sample |
  python3 -c 'import json, sys; print(json.load(sys.stdin)["xml"])' > /tmp/av-sample-invoice.xml
python3 scripts/validate-xrechnung.py /tmp/av-sample-invoice.xml --jar /path/to/validator.jar --config /path/to/config.zip
```
