# av_rental

Frappe app that turns ERPNext into a dry-hire **AV & lighting gear rental house** desk without forking ERPNext.

## What is included

- **Nested dry-hire jobs & append-only events:** `Rental Project` (venue schedule, buffers, pricing profile), `Gear List` (`Show`, `Truck`, `Room / Zone`, `Department`, `Case / Rack`, `prep_status`), `Rental Line` (`parent_rental_line`, consumables, weight/power, rates), and immutable `Rental Event` (`Issue`, `Partial Return`, `Extend`, `Damage`, `Missing`, `Found`, serial numbers).
- **Gear Kits & nested accessories:** `Gear Kit` + `Gear Kit Item` templates explode onto any `Gear List`, linking accessories under the primary fixture line.
- **Time-window fleet availability:** Pure-Python sweep-line engine (`av_rental/availability.py`) and `Equipment Availability` Script Report factoring prep/turnaround buffers, active extensions, quarantined repairs, and confirmed sub-hires.
- **Warehouse pull sheets:** `Warehouse Pull Sheet` Script Report with `to_pull_qty`, warehouse stock (`Bin`), serials, weight (kg), power (W), and estimated 230V amps.
- **Workshop quarantine & sub-hires:** `Gear Maintenance Ticket` (auto-created from `Damage` events; open quarantined tickets subtract from available fleet) and `Sub Hire Order` (bridged to ERPNext `Purchase Order`).
- **AV pricing & native ERPNext bridges:** `av_rental/pricing.py` (`3-Day Week`, `Linear Daily`, `Weekend Single`, consumables, extension & damage charges) plus one-click draft `Quotation`, `Sales Invoice`, `Purchase Order`, and `Stock Entry` (Material Transfer).
- **Gear-house roles:** `Rental Manager`, `Warehouse Technician`, and `Service Technician` (none granted `write` or `delete` on `Rental Event`).

Install and the two-truck demo are documented in the repository root [README](../../README.md). The pure rules (`domain.py`, `pricing.py`, `availability.py`) and app metadata can be tested with no Frappe runtime:

```sh
python3 -m unittest discover -s tests -v
```
