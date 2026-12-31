# Catalogue data model: items, atomised sets, and spare parts

The hire catalogue lives in the ERPNext / Frappe app on the `erpnext` branch.

| Layer | Where it lives | Role |
| --- | --- | --- |
| Taxonomy | `apps/av_rental/av_rental/catalog.py` | Departments, `Gear Item Type`, brand templates |
| Hire SKUs | `catalog_products.py` plus `catalog_products_extra.py`, `catalog_products_brands.py`, `catalog_products_expand.py`, `catalog_products_rental.py`, `catalog_products_legacy.py` | `Gear Product Reference` seed rows |
| Rental-house references | `catalog_rental_refs.py` → `rental_reference_url` | Public listing URL when a rental house stocks the item or kit |
| Hidden sub-assemblies | `COMPOSITE_ASSEMBLIES` | Frankenstein roles (head / PSU / cable). Stay collapsed on gear lists |
| Combination contents | `catalog_set_contents.py` → `Gear Product Reference.set_contents` | Rentman-style default content: component SKU + qty |
| Spare parts | `catalog_spare_parts.py` and `catalog_spare_parts_legacy.py` → `Gear Product Reference.spare_parts` | Replacement parts with MPN, source URL, or `part_number_unverified` |

## Combination / kit SKUs

A lens set, battery kit, or Titan 8-tube case remains a bookable parent SKU. Its default contents list each component as its own catalogue item:

- Individual cine primes (for example `LNS-ARRI-SIGP-35`, MPN `KK.0019102`)
- Flightcases already in the catalogue (`LOC-PEL-1650`, Sigma `PMC-002`)
- Battery and charger singles (`PW-AB-XT150V` ×4 + `PW-AB-LP4VM`)
- Existing tube SKUs (`LT-AST-TITAN-FP1` ×8)

`is_combination` is set when `set_contents` is non-empty. Seed writes those child rows onto `Gear Product Reference`.

## Spare parts

Spare-part rows are model-specific replacement parts only. Generic placeholders (unnamed caps, cables, foam, or fasteners) are not generated. A SKU with no confirmed model-specific spare has an empty `spare_parts` table. Verified MPNs keep a manufacturer or dealer `source_url`. If a number cannot be confirmed, `manufacturer_part_no` is empty and `part_number_unverified` is ticked. The same rule applies to catalogue SKUs whose individual order number is not published.

A name containing kit, set, combo, pack, or package is atomised when the hire item is a combination of separately identifiable components. Single manufactured products and manufacturer bundles hired as one order code are listed in `NOT_COMBINATIONS` in `catalog_set_contents.py`.

## Rental-house references

New hire SKUs are chosen from public catalogues of working rental houses, including VMI, Sunbelt / Movietech, Panalux, Brownian Motion, Lensrentals, Shoot Blue, and Cine Electric. When a house lists what ships in a kit, that manifest sets `set_contents`. `rental_reference_url` stores the listing URL. Manufacturer part numbers are still taken only from manufacturer or dealer pages.

## Similar rental software (catalogue / inventory features)

These are the inventory features rental houses typically expect. Status is relative to this `erpnext` implementation.

| Feature | Rentman | Current RMS | Flex | This app |
| --- | --- | --- | --- | --- |
| Bulk vs serialised stock | Yes | Yes | Yes | ERPNext Item + `Rental Unit` serials |
| Combinations / kits with default contents | Yes | Yes | Yes | `set_contents` on `Gear Product Reference`; `Gear Kit` still expands onto gear lists |
| Accessories, alternatives, suppliers | Yes | Yes | Yes | `Gear Product Companion`; ERPNext suppliers / sub-hire |
| Hidden composite internals / repair swap | Partial | Partial | Partial | `COMPOSITE_ASSEMBLIES` + Frankenstein rescue |
| Spare / replacement part numbers | Workshop lists | Limited | Workshop | `spare_parts` child table with source URLs |
| Nested gear lists (show → truck → case) | Yes | Limited | Yes | `Gear List` tree |
| Holds, shortages, sub-hire | Yes | Yes | Yes | `Rental Hold`, availability, `Sub Hire Order` |

## Counts after this expansion

See the pull request summary for live counts of SKUs added, sets atomised, and verified vs unverified part numbers.
