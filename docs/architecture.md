# Architecture

`av_rental` is a Frappe app on ERPNext. ERPNext stays upstream. The app does not encode a nested hire as one editable Sales Order.

## Documents

```mermaid
flowchart TD
  project["Rental Project<br/>customer, company, planned window, status"]
  show["Gear List Show"]
  truckA["Gear List Truck A"]
  truckB["Gear List Truck B"]
  foh["Gear List FOH"]
  left["Gear List Stage Left"]
  right["Gear List Stage Right"]
  lines["Rental Lines<br/>Item, qty, planned out/in"]
  events["Rental Events<br/>append-only"]
  view["Effective On Hire<br/>computed"]

  project --> show
  show --> truckA
  show --> truckB
  truckA --> foh
  truckA --> left
  truckB --> right
  foh --> lines
  left --> lines
  right --> lines
  lines --> events
  lines --> view
  events --> view
```

| DocType | Role |
|---|---|
| Rental Project | Stable job identity: customer, company, venue/production schedule, `pricing_profile`, prep/turnaround buffers, read-only logistics/hire rollups, and links to ERPNext `Quotation` / `Sales Invoice`. |
| Rental Hold / Rental Hold Item | Temporary booking hold (pencil): `1st Hold` / `2nd Hold`, `expires_at` (auto-expired hourly by `av_rental.api.expire_stale_holds`), challenge window tracking (`challenged_by`, `challenged_at`, `challenge_hours`), conflict assessment, and one-click conversion to a confirmed `Rental Project` + `Gear List` + `Rental Line`s. |
| Gear List | Named tree node (`Show`, `Truck`, `Room / Zone`, `Department`, `Case / Rack`) with `prep_status`, `vehicle_ref`, and weight/power rollups. `parent_gear_list` is optional. |
| Rental Line | Item, planned qty, `parent_rental_line` (for nested accessories), `kit_source`, `is_consumable`, warehouse, serials, weight/power, pricing (`daily_rate`, `charge_days`, `discount_pct`, `line_total`, `replacement_value`), and planned out/in. |
| Rental Event | Append-only `Issue`, `Partial Return`, `Extend`, `Damage`, `Missing`, or `Found`: qty, timestamp, reason, actor, serial numbers, optional linked `Gear Maintenance Ticket`, and batch id. |
| Gear Kit / Gear Kit Item | Reusable flightcase/package template that explodes onto a `Gear List` with accessories attached via `parent_rental_line`. |
| Gear Item Type | Canonical taxonomy reference across 20 departments (154 types: Camera Bodies, Cinema Lenses, Camera Rigging & Cages, Viewfinders & Eyepieces, Support & Movement, FIZ, Filtration, Media/Power, DIT/Timecode/Comms, Drones & Aerial Systems, Video, Lighting, Modifiers, Grip, Power, Audio, FX, Catering & Craft Services, Location & Production Support, Consumables). |
| Gear Brand Template / Gear Brand Supported Type | Maps 97 ERPNext `Brand` records to supported `Gear Item Type` entries with SKU prefixes, typical models, and default specs. |
| Gear Product Reference / Gear Product Companion | 733 standardised product SKUs with MPNs, official spec/manual URLs, technical specs, recommended/required companions, atomised `set_contents`, spare-part rows, genuine manufacturer photos (`image` + `photo_status` + `photo_source_url`), 1:1 ERPNext `Item` linking, and one-click **Place Temporary Hold** booking (`create_hold_from_product_reference`). Missing photos are tracked in [missing-product-photos-todo.md](./missing-product-photos-todo.md). See [catalogue-data-model.md](./catalogue-data-model.md). |
| Sub Hire Order | Cross-rental order from an ERPNext `Supplier` covering shortages. `Confirmed` and `Received` orders add supply to availability; bridges to draft `Purchase Order`. |
| Supplier Lease Agreement | Multi-week or monthly supplier lease. `Confirmed` and `Received` agreements add leased-in quantity to availability until the return due date. Each billing period can raise a draft `Purchase Order`. |
| Gear Maintenance Ticket | Workshop repair & quarantine ticket. Open quarantined tickets subtract from available fleet; billable repair costs flow into `Sales Invoice` creation. |
| Effective On Hire | Read-only Script Report (`av_rental.api.effective_on_hire`) showing issued, returned, damaged, missing, on-hire, line total, and effective expected return. |
| Active Rental Holds | Read-only Script Report showing open/all temporary holds, hours remaining, priority, challenge details, and converted project links. |
| Equipment Availability | Read-only Script Report (`av_rental.availability`) using a sweep-line across overlapping hires, blocking `1st Hold`s, buffers, extensions, quarantines, and confirmed sub-hires. |
| Warehouse Pull Sheet | Read-only Script Report (`av_rental.api.warehouse_pull_sheet`) with pick quantities, warehouse `Bin` stock, serials, weight (kg), and power (W). |

## Write boundaries

The rental action locks the project and checks configured commercial and payload rules. The event controller validates current line balances and calls `dispatch.validate_movement` for serialized custody. Only server-created actions can insert events or bench records. The scanner can reuse a request UUID for an identical retry. QC history, inspection, open tickets and seals can each block a unit independently.

Reservation windows include outstanding, missing and returned quantities. Confirming a hold locks its items and rechecks competing bookings. Reports count competing demand across assignments while hiding restricted details. Project assignment also governs direct reads, lists and exports of linked records, including shipments, crew, deposits and custody. Managers and operational warehouse, stock and service roles retain their existing broader scope where their DocType permissions allow access. Other sales users see hold details only as owner or account manager. Availability Viewer combined with Sales User remains restricted to aggregate demand. Hidden holds still use capacity.

Quote acceptance archives the reviewed revision. New Sales Invoices link back through `av_rental_project`. Billing includes both draft and posted net amounts, excludes cancelled documents and counts legacy links once. Transfers and invoices remain drafts until reviewed in ERPNext.

## Pure-Python engines (zero Frappe imports)

- `av_rental/domain.py`: event validation (`Issue`, `Partial Return`, `Extend`, `Damage`, `Missing`, `Found`), consumable handling, subtree scoping, logistics rollups (weight, power, 230V amps), kit expansion, and pull sheets.
- `av_rental/pricing.py`: `3-Day Week`, `Linear Daily`, and `Weekend Single` rate factors, consumable flat billing, extension surcharges, missing replacement charges, and billable repair rollups.
- `av_rental/availability.py`: sweep-line peak concurrent demand across overlapping intervals with prep/turnaround buffers, extensions, quarantined tickets, confirmed sub-hires, and non-expired `1st Hold`s.
- `av_rental/holds.py`: temporary hold blocking/expiry rules, challenge tightening (`min(existing, now + challenge_hours)`), and conflict assessment (`1st Hold`, `2nd Hold` + challengeable list, or `Shortage`).
- `av_rental/assemblies.py`: hidden composite sub-component health evaluation, Frankenstein candidate detection, swap/assembly transfer plans, and restoration to `home_unit`. See [composite-items-and-frankenstein-strategy.md](./composite-items-and-frankenstein-strategy.md).
- `av_rental/barcodes.py`: deterministic Mod-36 checksum barcodes (`AVR-ITM`, `AVR-SER`, `AVR-CMP`, `AVR-LST`), scanner input parsing, and ISO/IEC 15417 Code 128B SVG label rendering.
- `av_rental/compliance.py`: COI & Loss & Damage Waiver, security deposit gating, vehicle payload limits, PAT/safety inspection evaluations, and ATA Carnet manifest generation.
- `av_rental/utilization.py`: fleet utilization %, prorated hire revenue, ROI %, payback months, and buy-vs-sub-hire recommendations.
- Feature benchmark & roadmap: [rental-software-feature-roadmap.md](./rental-software-feature-roadmap.md).
- Safety & security testing protocol: [security-and-safety-testing-protocol.md](./security-and-safety-testing-protocol.md) (`./scripts/verify-security.sh`).
- Interface localization (EN / FR / ES / DE): [localization-guide.md](./localization-guide.md) (`python3 scripts/sync-translations.py --audit`).
- Project process & verbatim requirements log: [project-development-log.md](./project-development-log.md).

## Roles & ERPNext bridges

`install.py` provisions `Rental Manager`, `Warehouse Technician`, and `Service Technician` alongside `Stock User` and `Sales User`. No role is granted `write` or `delete` on `Rental Event`.

Whitelisted bridges in `av_rental.api` create draft ERPNext documents without modifying upstream ERPNext code:
- `create_quotation_from_project` → draft `Quotation`
- `create_sales_invoice_from_project` → draft `Sales Invoice` (hire + extensions + billable repairs)
- `create_purchase_order_from_sub_hire` → draft `Purchase Order`
- `create_purchase_order_from_lease` → draft `Purchase Order` for the current lease period
- `create_stock_transfer_for_gear_list` → draft `Stock Entry` (`Material Transfer`)

Read-only rollup updates (`refresh_logistics`) use `update_modified=False` so baseline `modified` timestamps on untouched `Rental Project` and `Gear List` documents remain unchanged.

Planned dates and planned qty are the baseline. Once a line, list, or project has events, those planned fields are locked. An extension stores `extended_until` on the event. The effective expected return is the latest extension, otherwise the planned return.

List status (`Planned`, `Issued`, `Partially Returned`, `Returned`) is a cache derived from events. An action refreshes the gear list it targeted and that list's descendants. Ancestors such as Show, and siblings such as Truck B, are not saved.

Damage records an incident against issued quantity. It does not reduce on-hire. On-hire is issued minus partial returns.

Events cannot be edited or deleted. The controller rejects updates and deletes, and the System Manager permission does not grant write or delete. That is deliberate: a cancelled or amended document would rewrite the trail.

## What one action is allowed to touch

Issuing, returning, extending, or recording damage on Truck A:

- inserts one Rental Event per affected line under Truck A, FOH, and Stage Left
- refreshes list status for that subtree only
- leaves Truck B, Stage Right, Show, the project, and every line's planned window unsaved

The pure version of this rule is `av_rental.domain` and `av_rental.festival`. `python3 -m unittest discover -s apps/av_rental/tests -v` runs it with no site. `av_rental.demo.run` performs the same story through the whitelisted API and checks the database.

Desk buttons are Client Scripts copied from `av_rental/public/js` on install and migrate, so they work on the production image without a separate asset build. The same whitelisted methods serve the buttons and the demo.

## Compose topology

```mermaid
flowchart LR
  browser["Browser 127.0.0.1:18080"]
  frontend["frontend nginx :8080"]
  backend["backend gunicorn :8000"]
  socket["websocket :9000"]
  workers["queue-short, queue-long, scheduler"]
  db["mariadb 11.8"]
  cache["redis-cache"]
  queue["redis-queue"]

  browser --> frontend
  frontend --> backend
  frontend --> socket
  workers --> db
  backend --> db
  backend --> cache
  backend --> queue
  socket --> queue
```

`compose.yaml` is a single-file merge of the current [frappe_docker](https://github.com/frappe/frappe_docker) `compose.yaml` plus the MariaDB, Redis, and no-proxy overrides. Image pins at the time of writing:

| Image | Tag | Role |
|---|---|---|
| Built locally as `avrental-erpnext` | `v16.54.0` | `FROM frappe/erpnext:v16.54.0`, then `pip install -e apps/av_rental` |
| `mariadb` | `11.8` | Same major as the upstream override. No host port. |
| `redis` | `8.6-alpine` | Cache (no volume) and queue (append-only volume). No host port. |

The configurator runs once, writes `sites/apps.txt` from the apps directory (so `av_rental` is included), and points the bench at `db`, `redis-cache`, and `redis-queue`. Site creation is a second step (`scripts/create-site.sh`) because upstream frappe_docker does not create a site inside `up`.

Host port **18080** is bound on **127.0.0.1** only. Container nginx still listens on **8080**. `FRAPPE_SITE_NAME_HEADER` defaults to `avrental.localhost`, which is also the site name. Open `http://avrental.localhost:18080` to match the Socket.IO origin. The configurator tells the Socket.IO container to authenticate with the internal back end at `backend:8000`.

MariaDB and Redis are not published. The root password is `DB_PASSWORD` from `.env`, falling back to the local placeholder `change-me`. The first database initialisation stores that password; changing `.env` later does not rotate it.

Workers and the scheduler are part of the default stack so background jobs match a normal frappe_docker bench. The demo itself is synchronous. On a small machine, `docker compose stop queue-short queue-long scheduler` frees memory without affecting the desk actions.

## Scope of the ERPNext branch

The core workflow covers nested dry hires, temporary bookings, warehouse custody, maintenance and draft ERPNext documents. A Rental Event records custody. Posting a stock movement is a separate ERPNext action.

Crew and call-sheet records, route estimates, RFID lookup and authenticated online quotes extend the original MVP. Public self-service, physical reader integration, payment capture and autonomous invoicing remain outside the verified workflow. The [safety review](safety-todo.md) lists gaps between the intended rules and the current controllers, reports and Desk actions.
