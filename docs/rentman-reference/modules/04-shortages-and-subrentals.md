# 04 — Shortages and subrentals

The Shortages menu contains Rental shortages, Sales shortages and Subrentals. These views identify insufficient stock and support resolving it internally or through external suppliers.

[Back to package overview](../README.md)

## Contents

1. Shortages — Rental shortages
2. Shortages — Sales shortages
3. Subrentals

## 1. Shortages — Rental shortages

### Rental shortage detection

Rental shortages lists negative availability counts and gives the reason for each shortage. Projects also warn automatically about double bookings and shortages.

**Reference:** RM-103 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Negative quantity
- Shortage reason

**Configuration and dependencies:**

- Invalid reservations also appear in the project list's equipment progress indicator.

### Rental shortage reasons

Four reasons for rental shortages were observed.

**Reference:** RM-104 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Standard shortage
- Available in own stock
- Out for repair
- Invalid reservation

### Rental shortage actions

Each rental shortage can be addressed from the shortages view.

**Reference:** RM-105 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Actions:** **Subrent equipment**, **Solve shortage**, **Open timeline**

### Rental shortage resolution methods

Conflicts can be resolved using preconfigured internal alternatives, transfers from other stock locations, or equipment from external suppliers.

**Reference:** RM-106 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Internal alternatives
- Transfers from other stock locations
- External suppliers

**Configuration and dependencies:**

- Internal alternatives are configured on the equipment item's Alternatives tab.

## 2. Shortages — Sales shortages

### Critical stock alerts

Sales shortages shows critical stock alerts for consumable sales items, such as gaffer tape and haze fluid.

**Reference:** RM-107 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Current stock
- Critical stock level

## 3. Subrentals

### External subrentals

Subrentals sources missing equipment from partner suppliers. Subrented items are tracked separately from owned stock.

**Reference:** RM-108 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Supplier
- Status

**Configuration and dependencies:**

- Suppliers are stored in Contacts and can be associated with equipment through the item's Suppliers tab.

### Internal inter-warehouse transfers

The Subrentals module also manages internal transfers between the rental house's own warehouses. The demo project list included an Internal rental project named Internal Subrent Housefactory.

**Reference:** RM-109 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Internal transfers
- Stock locations

**Configuration and dependencies:**

- Depends on multiple stock locations.

### Subrental status and documents

Subrentals have status tracking and support document creation.

**Reference:** RM-110 · **Plan:** Equipment Scheduling · **Verified live:** yes

**Fields, columns or values:**

- Status

**Actions:** **Create document**

### Link subrentals to purchase orders

A subrental can be added to a purchase order.

**Reference:** RM-111 · **Plan:** Quoting & Invoicing add-on · **Verified live:** yes

**Actions:** **Add to purchase order**

**Configuration and dependencies:**

- Purchase orders track supplier costs and distinguish approved costs from linked costs.

### Subrentals within projects

Each project has a Subrent tab, available in Equipment Scheduling Pro. It is populated when shortages are resolved with subrented items from the Equipment tab. Subrental costs are factored into project margins.

**Reference:** RM-112 · **Plan:** Equipment Scheduling Pro · **Verified live:** yes

**Fields, columns or values:**

- Name
- Status
- Purchase order (costs on purchase order)
- Use from
- Use until
- Projects
- Supplier
- Total

**Actions:** **Edit**, **Add to purchase order**, **Views**

### Subrental reporting

Statistics includes a report of subrentals per supplier.

**Reference:** RM-113 · **Plan:** Not specified · **Verified live:** yes

**Fields, columns or values:**

- Subrental per supplier

**Configuration and dependencies:**

- See 09-statistics-integrations-and-configuration.md.

## Summary workflow

This workflow summarises the documented capabilities; it is not a record of a separately executed end-to-end test.

1. Review Rental shortages and check the negative quantity and reason.
2. Open the timeline to inspect availability, or choose Solve shortage.
3. Resolve the shortage with an internal alternative, a transfer from another stock location, or Subrent equipment from an external supplier.
4. Track the subrental status, create its documents, and use Add to purchase order where a supplier order is required.
5. Monitor Sales shortages separately by comparing current stock with critical stock levels.

## Cross-module dependencies

| Source | Relationship |
|---|---|
| Project equipment and availability | Creates rental shortages when demand exceeds availability. |
| Equipment Alternatives | Provides internal substitutes. |
| Repairs | Equipment out for repair can cause a shortage. |
| Stock locations | Provide other locations from which equipment can be transferred. |
| Contacts | Provide external suppliers. |
| Purchase orders | Receive linked subrentals. |

## Details not recorded

- The individual options inside the Solve shortage dialogue were not recorded.
- The complete set of subrental statuses and the available subrental document types were not recorded.
- The full list of columns in the central shortage and subrental views was not recorded.
