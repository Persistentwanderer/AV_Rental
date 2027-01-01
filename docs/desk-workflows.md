# Desk workflows and verification

Use the [upgrade steps](../README.md) to migrate the site and reload Desk. The AV Rental workspace links to Project Timeline, My Rental Schedule and Mobile Scanner. The [open safety checks](safety-todo.md) still apply.

## Projects and people

- **#001 and #202** — Open Project Timeline from the project list to see seven days beginning on the chosen date. Select a bar to open its project. My Rental Schedule uses the signed-in account in **Staff User** on Rental Crew Assignment. It shows penciled and confirmed shifts on visible projects. An external crew reference alone does not identify a Desk user. Both pages use site time and exclude bookings ending exactly at the start of the window.
- **#004 and #006** — The General tab shows quantities issued against the plan, returns and unresolved losses. Equipment, Crew and Transport, and Subrent show up to ten recent records per type. Open the list button for all matching records. Financial includes project charges, billing and the manager estimate.
- **#032** — Project Documents opens a Warehouse Pull Sheet report, the staff quote preview, a printable contract or an ATA carnet. Previewing a quote creates no draft and sends no invitation. Signed quotes use the archived acceptance.
- **#115** — Rental Managers and System Managers see projected revenue less sub-hire, crew, repairs, services and additional costs. Enter costs in the project currency. Each penciled or confirmed shift costs its day rate per started 24 hours. Declined shifts and canceled sub-hires contribute zero. Sub-hires use the existing three-day-week profile. Avoid entering the same labor cost in both a shift and a service. Project Cashflow excludes crew costs for users without access to crew rates and labels the subtotal accordingly.

## Catalog and quotes

- **#040 and #042** — Select up to 100 distinct Items or linked Gear Product References. Use Actions to add active stock items to a gear list or print QR labels. Labels require read access to the Item. QR Labels is also available on Gear List, Rental Unit and Item. It encodes the existing scan value locally. Code 128 and Zebra remain available. Search by list barcode in the Gear List selector, then scan individual equipment.
- **#052** — Internal Remarks stay on the source record. An external remark on a selected reference can populate a new Rental Line. Otherwise the line takes the Item's external remark or falls back to its product reference. Edit the line to adjust the customer wording. Later catalog changes leave existing lines unchanged. The quote preview, contract and ERPNext quotation use the public copy.

## Warehouse

- **#079 and #085** — On a Day Board card, choose Issue outstanding or Return remaining. On a saved Gear List, open Warehouse → Packing List → Book Everything. Confirm the reason and check the list and its descendants. These actions record custody through the existing issue and return endpoints. They retain the dispatch, serial, inspection and seal checks. Use the scanner when a serial or seal is required.
- **#090** — Set Approved Alternative on the original Item. A Warehouse Technician with write access to the list can confirm only that replacement. Project and line editors may choose another active stock Item. The server checks the original SKU and rejects assigned serials, sub-hires and lines with event history. The swap retains the rate and refreshes equipment details.
- **#082 and #099** — Choose a Gear List on Mobile Scanner or use Scan Checkout / Check-In on the form. Both use the same online Frappe dialog. Choose the action, use a camera on a secure origin or enter a code followed by Enter, check warnings and seals, then commit. Scan sounds are opt-in per account and browser and respect Desk mute. A retry in the same dialog reuses the request ID.
- **#102** — For a keyboard reader, use Read RFID tags and enter one EPC per line or a comma-separated burst. Review stages the unique units. Unknown tags, ambiguous lines and units outside the selected list prevent staging the burst. A lookup never changes custody. The normal commit still checks each serial. Authenticated reader middleware can POST a JSON array in the `tags` field to `/api/method/av_rental.api.rfid_gate_scan`. A burst accepts up to 500 entries. Omit `gear_list` for lookup only. Supplying a list requires event creation rights and returns line matches. Vendor SDKs, physical reader performance, actual print quality and camera hardware remain unverified.

## Regression checks

Run `./scripts/verify-security.sh` and follow the [disposable-site protocol](security-and-safety-testing-protocol.md). The [Desk suite](../apps/av_rental/av_rental/desk_checks.py) rolls back calendar, cost, catalog, swap and reader fixtures. [Chromium](../scripts/verify-browser.py) checks the project and warehouse paths, including phone-sized RFID input and QR preview. Browser input simulates reader output. These tests leave the external release checks open.
