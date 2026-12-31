# Rental house directory

The sub-hire flow uses ERPNext **Supplier** records plus **Partner Rental House** records for pickup routing. After install or migrate, `av_rental` seeds a researched directory of rental houses that Irish productions commonly sub-hire from.

## What is loaded

Each active house becomes:

- a **Supplier** in the **Rental Houses** supplier group
- a primary **Contact** named `{house} Hire Desk`
- a primary **Address**
- a **Partner Rental House** linked to that supplier, with categories, public phone, hire email, source URL, and the date the contact was checked

Closed or merged houses are stored as Partner Rental House records only. They are not created as active suppliers.

## How staff use it

1. Open **Sub Hire Order**.
2. Choose **Rental House Directory** to filter by country (Ireland, Northern Ireland, United Kingdom) and category.
3. Open the partner record, or set **Partner Rental House** on the sub-hire. The linked supplier is filled in automatically.
4. Create the purchase order from the sub-hire as before.

## Skip or re-run

- Tick **Skip Rental House Seed** on **AV Rental Settings**, or set `AV_RENTAL_SKIP_RENTAL_HOUSE_SEED=1`, to leave the directory unchanged on migrate.
- Use **Seed Rental House Directory** on AV Rental Settings to insert any missing houses. Re-running does not create duplicate suppliers.

Blank fields were not published on the source page. They are listed in **Unverified Fields**. Contacts were checked on 2026-12-31.
