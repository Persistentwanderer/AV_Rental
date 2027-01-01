# AV Rental

A locally hosted dry-hire desk for AV and lighting. A project is either one gear list or a list of lists (a festival, two trucks, FOH and Stage Left inside Truck A). Partial returns, damage, and extensions are events on the lines they touch. They do not rewrite the job, and they do not move the other truck's dates.

This portfolio project runs on upstream ERPNext as the Frappe app `av_rental`. The core workflow covers planning, warehouse custody, returns and draft ERPNext documents. This branch also contains crew records, route estimates, RFID lookup and an authenticated quote page.

See the [P1 workflow guide](docs/p1-workflows.md) for project templates and costs, fleet scheduling, packing, repairs, lost gear and the signed-in rental request form.

See the [customer intake guide](docs/customer-intake.md) for the public company form, staff review, job enquiries and optional local AI extraction.

See the [P2 workflow guide](docs/p2-workflows.md) for reporting, scanner sessions, file imports, optional local AI and invoice export configuration. The [Sales Invoice preview](docs/p2-workflows.md#electronic-invoice-validation-143) checks UBL 2.3, Factur-X XML and Peppol BIS Billing 3.0 locally.

See the [Desk workflow guide](docs/desk-workflows.md) for project timelines, personal shifts, margins, labels, bulk booking and mobile or RFID scanning.

**Demo use only for now.** The [safety review and repair backlog](docs/safety-todo.md) tracks the dispatch, quarantine, availability and billing fixes and the remaining staging checks. Check it before relying on the [feature checklist](docs/rentman-parity-todo.md) or using the desk with live jobs.

## The problem

Rental desks such as Rentman and Locasyst are built around a show that then breaks into trucks, rooms, and zones. The awkward part is the second week of the hire: one truck comes home early with a broken wash, and the promoter keeps the other half of that truck for an extra day. The rest of the job is unchanged.

Putting that nested hire in one editable sales order means every incident rewrites the order. The original plan and the trail of who changed which quantity disappear.

## Why Signals was abandoned

The first choice was [Signals Rental Framework](https://docs.signals.rent/docs/getting-started/installation). On 6 November 2026 that source was not obtainable:

- `github.com/signals-rental/framework-core` returns 404
- `github.com/signals-rental/framework` returns 404
- Packagist package `signals-rental/framework-core` does not exist

The spike's own notes, probe logs, and the empty `framework-core` mount are in [docs/signals-spike/](docs/signals-spike/OUTCOME.md). Nothing from Signals was installed. ERPNext plus `av_rental` is the base that was actually built. The Signals Compose scaffold, kept for the day source exists, is on the [`signals` branch](https://github.com/Persistentwanderer/AV_Rental/tree/signals).

## Why ERPNext and a custom app

ERPNext already has Customer, Company, Item, Warehouse, UOM, and a place to record serial numbers. The hire-specific behaviour is a small app:

| DocType / Report | What it holds |
|---|---|
| **Rental Project** | Customer, team ownership (`account_manager`, `warehouse_lead`, `workshop_technician`), per-project client references (`client_po_number`, `production_reference`, `client_contacts`), venue schedule, pricing profile, buffers, ERPNext links (`Quotation`, `Sales Invoice`), and rollups. |
| **Rental Hold** | Temporary booking hold (pencil): `1st Hold` / `2nd Hold`, auto-expiry (`expires_at`, hourly scheduler), challenge window (`Challenge Hold`), conflict checker, and one-click conversion to a confirmed `Rental Project`. |
| **Gear List** | Named tree node (`Show`, `Truck`, `Room / Zone`, `Department`, `Case / Rack`) with `prep_status`, weight, and power rollups. |
| **Rental Line** | Item, qty, optional `parent_rental_line` accessory link, consumables, rates, weight/power, and baseline out/in. |
| **Rental Event** | Append-only `Issue`, `Partial Return`, `Extend`, `Damage`, `Missing`, or `Found` with serial numbers and optional repair ticket link. |
| **Gear Kit** | Reusable customer-facing package/flightcase template that expands onto any `Gear List`. |
| **Rental Unit** | Serialized physical unit tracking hidden internal sub-components (e.g. LED panel head, driver/PSU, dimmer, feeder cable) with automatic Code 128B barcodes and Frankenstein kit rescue/restore. See [docs/composite-items-and-frankenstein-strategy.md](docs/composite-items-and-frankenstein-strategy.md). |
| **Gear Item Type** | Reference taxonomy across 20 rental-house departments (Camera Bodies, Cinema Lenses, Camera Rigging & Cages, Viewfinders & Eyepieces, Support & Movement, FIZ, Filtration, Media/Power, DIT/Timecode/Comms, Drones & Aerial Systems, Video, Lighting, Modifiers, Grip, Power, Audio, FX, Catering & Craft Services, Location & Production Support, Consumables) with 154 item types. |
| **Gear Brand Template** | 97 brand-to-type templates across camera, lighting, grip, audio, aerial/drones (DJI, Freefly, Autel Robotics, iFlight, Gremsy), catering & craft services (La Marzocco, Bunn, Cambro, Vollrath, YETI, Dometic, E-Z UP, Honda Power, EcoFlow, Camp Chef), and location support (Motorola Solutions, Starlink, Peplink, Jiffy Steamer, Filmcraft, Lifetime, Yellow Jacket). |
| **Gear Product Reference** | 733 standardised product SKUs with MPNs, official spec URLs, technical specs, companions, atomised combination contents, spare-part rows, composite sub-assembly templates, 1:1 ERPNext `Item` linking, one-click **Place Temporary Hold** booking, and genuine manufacturer product photos (`.jpg`/`.png`/`.webp` — zero AI/placeholder SVGs). Missing photos are tracked via `photo_status` and [docs/missing-product-photos-todo.md](docs/missing-product-photos-todo.md). See [docs/gear-catalog-reference.md](docs/gear-catalog-reference.md) and [docs/catalogue-data-model.md](docs/catalogue-data-model.md). |
| **Sub Hire Order** | Partner cross-rental covering shortages; links to ERPNext `Purchase Order`. |
| **Gear Maintenance Ticket** | Workshop repair & quarantine ticket subtracting damaged units from available fleet. |
| **Effective On Hire** | Read-only report: still out, damaged, missing, line total, and effective expected return. |
| **Active Rental Holds** | Read-only report: open/all temporary holds with hours remaining, priority, challenge status, and converted project link. |
| **Equipment Availability** | Sweep-line fleet availability & shortage dashboard (default 7-day window, Category/Item Type/Brand filters, bar chart & KPI cards) across overlapping hires, 1st Holds, buffers, quarantines, and sub-hires. |
| **Project Cashflow** | Cross-project revenue, invoiced/collected cash, receivables due, sub-hire & repair costs, projected margin, and net cashflow dashboard with bar chart. |
| **Missing and Overdue Gear** | Cross-project tracker of every unrecovered missing unit and overdue return with client PO/contact phone, Quick Mark Found, salesperson/warehouse filters, days overdue, and replacement value at risk. |
| **Project Management by Person** | Per-person workload dashboard (Sales / Account Mgr, Warehouse Lead, Workshop Tech) with My Projects default view, client references, open repair tickets, missing/overdue counts, and bar chart. |
| **Fleet Utilization and ROI** | Utilization %, prorated hire revenue, sub-hire spend, ROI %, payback months, and buy-vs-sub-hire recommendations with bar chart and presets. |
| **Compliance, Safety & Carnet** | Pure-Python COI/Damage Waiver, security deposit, vehicle payload limit (`max_payload_kg`), PAT/safety inspection (auto-quarantine on fail), handoff sign-off, and ATA Carnet / Customs Manifest (`compliance.py`). See [docs/rental-software-feature-roadmap.md](docs/rental-software-feature-roadmap.md). |
| **Localization (EN / FR / ES / DE)** | Complete Frappe CSV catalogs (660 UI strings each) across DocTypes, Client Scripts, Reports, printouts, and Workspace shortcuts. See [docs/localization-guide.md](docs/localization-guide.md). |
| **Warehouse Pull Sheet** | Pick list with to-pull qty, stock on hand, serials, Frankenstein provenance (hidden when normal), weight (kg), and power (W). |

An extension does not edit `planned_in`. It adds an Extend event. The effective return date is the latest extension, otherwise the planned date. Damage is an incident; it does not take gear off hire. On-hire quantity is issued minus partial returns.

Acting on Truck A refreshes Truck A and its children only. Truck B and the project document are not saved. The model and the Compose layout are written up in [docs/architecture.md](docs/architecture.md).

## Run it

Docker with Compose v2, and about 4 GB of free memory. The first boot pulls `frappe/erpnext:v16.54.0` (about 1 GB compressed) and site creation installs ERPNext fixtures, which often takes several minutes after the containers are up.

```sh
cp .env.example .env
docker compose up -d --build
./scripts/create-site.sh
./scripts/run-demo.sh
```

`.env.example` contains only local placeholders (`change-me`). Copy it to `.env` and change the passwords before any shared use. `.env` is gitignored. The MariaDB root password is stored on first initialisation; changing `.env` later does not rotate it.

| What | Where |
|---|---|
| Desk | http://avrental.localhost:18080 |
| Site name | `avrental.localhost` |
| User | `Administrator` |
| Password | `ADMIN_PASSWORD` in `.env` |

Use the site hostname for Desk so the browser and Socket.IO proxy agree on the origin. Port **18080** is bound on loopback so it does not take the usual 8080. Inside the container, nginx still listens on 8080, which is the frappe_docker default. MariaDB and Redis are not published to the host.

The image is the official `frappe/erpnext:v16.54.0` image with `apps/av_rental` installed into the bench. `compose.yaml` follows the current frappe_docker services (configurator, backend, frontend, websocket, workers, scheduler, MariaDB 11.8, Redis 8.6). It is not a copy of the ERPNext source.

`./scripts/create-site.sh` is safe to re-run. `./scripts/run-demo.sh` seeds the festival the first time and only re-checks it after that. A failed check rolls the events back so the script can be run again.

Log in, open the **AV Rental** workspace, and open **Harbour Lights Festival 2026**. **Effective On Hire** is the computed view. Gear List forms have Hire actions: Issue outstanding, Partial return, Record damage, Extend list. The same actions exist on a Rental Line. Rental Event rows are the trail; the form does not offer a way to rewrite them.

To free memory after the demo, the workers are optional:

```sh
docker compose stop queue-short queue-long scheduler
```

## Two-truck demo

Harbour Lights Festival 2026, planned 12–14 November 2026, customer Harbour Lights Festival, company Harbour Lights Hire.

```text
Show
├── Truck A
│   ├── FOH            Moving Head Wash × 8, Lighting Console × 1
│   └── Stage Left     Moving Head Spot × 6, 12-channel Dimmer Rack × 2
└── Truck B
    └── Stage Right    Wireless LED Tube × 24, Socapex 12-way 25m × 4, Touring Hazer × 1
```

`av_rental.demo.run` (what `./scripts/run-demo.sh` calls):

1. Issues Truck A and Truck B in full.
2. Records a partial return of 2 washes from FOH, scoped to Truck A.
3. Records damage on 1 of those washes. Damage does not reduce the on-hire count.
4. Extends every line still out under Truck A through 17 November 18:00.
5. Asserts Truck B's planned dates and list status stay at the issued plan, Show's status stays Planned, the project document is not saved by the incident, and every change is a Rental Event with actor, time, quantity, and reason.

Truck A ends **Partially Returned** (6 washes still out, plus the rest of that truck). Those lines show an effective return of 17 November. Their planned return is still 14 November. Truck B stays **Issued** with an effective return of 14 November and only Issue events.

The same assertions run without Docker:

```sh
./scripts/verify-domain.sh
./scripts/verify-security.sh
```

That executes all unit, compliance, utilization, and security tests under `apps/av_rental/tests/` against the pure rules with no MariaDB or ERPNext required. See [docs/security-and-safety-testing-protocol.md](docs/security-and-safety-testing-protocol.md).

## Upgrading an existing demo

Back up the site, rebuild the image with the updated app, start the updated containers, then run `docker compose exec -T backend bench --site avrental.localhost migrate` using your site name. This installs the invoice link, authorization expiry, quote archive, QC evidence and scanner request fields. Reload Desk after migration.

- Use the rental actions for custody and bench QC. Direct event and QC inserts are rejected. Scan one serial per tracked unit and enter the seal when present. Supply limits and weights for trucks and cases before enabling the project compliance gate. Unit checks apply even when that gate is off.
- Check existing deposit holds against provider records. Only a documented, unexpired, unambiguous Stripe authorization in the project currency contributes alongside received funds. The app does not fetch or capture payments.
- Reconcile old invoices lacking project links and preserve original copies of older signed contracts. Migration cannot reconstruct an accepted quote or infer an unlinked invoice. New quotes require the designated customer’s email and an authenticated account.

For a read-only list of records needing review, use an Administrator bench session on a migrated site.

```sh
docker compose exec -T backend bench --site avrental.localhost execute av_rental.reconciliation.review
```

The [review procedure](docs/security-and-safety-testing-protocol.md#historical-records) explains how to check the returned IDs. No records are relinked automatically.

## What was verified

`docker compose --env-file .env.example config --quiet` succeeds. The image build from `frappe/erpnext:v16.54.0` succeeds, and `./scripts/create-site.sh` installs ERPNext and `av_rental`. `./scripts/run-demo.sh` then records the Harbour Lights story and passes every check, including "Truck B was not saved by the incident". Running it again only re-checks; it does not add a second set of events. The desk login at http://127.0.0.1:18080 returns HTTP 200.

A fresh `bench new-site` does not run the ERPNext setup wizard, so the demo creates the few records that wizard would have created: the `Nos` UOM, the `Transit` warehouse type, and the root territory, customer group, and item group.

`docker compose up` only starts processes. Site creation is the slow step and needs a normal Docker bridge so the backend can reach MariaDB and Redis. Plan on about 4 GB of free memory and several minutes for the first ERPNext install. The domain tests do not need any of that.

## Layout

```text
apps/av_rental/          Frappe app (DocTypes, API, demo, domain tests)
compose.yaml             ERPNext + av_rental
Dockerfile               official ERPNext image plus this app
scripts/create-site.sh   bench new-site, install erpnext, install av_rental
scripts/run-demo.sh      two-truck story
scripts/verify-domain.sh hire rules with no site
docs/architecture.md     events, nesting, Compose
docs/signals-spike/      why Signals stopped, with the original probes
```

## License

The `av_rental` app is MIT. ERPNext and Frappe keep their own licenses; this repo does not vendor them.
