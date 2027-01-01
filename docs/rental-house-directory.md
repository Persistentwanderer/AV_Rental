# Rental House Directory

The sub-hire flow already uses ERPNext **Supplier** plus optional **Partner Rental House** branches for pickup routing. This directory loads public hire-desk contacts for houses the Dublin desk may sub-hire from.

## Source data

Reviewable seed file: [`apps/av_rental/av_rental/data/rental_houses.json`](../apps/av_rental/av_rental/data/rental_houses.json).

Each house records trading name, website, categories, brands, status, source URL and the date contacts were checked. Multi-branch companies are one supplier with one Partner Rental House row per branch.

Houses that publish a hire or lease offer also carry a `lease` block: supplier types, and any published minimum term, rate basis, show or season rates, insurance, deposit, and delivery or support. A blank term was not published and is listed in `lease.unverified_fields`. The source URL is the page those terms were checked against.

Blank fields were not published or could not be verified. Personal staff emails and mobiles were omitted even when a directory named them.

## Load

Imports are optional. Both scripts preview missing records by default. Review the names, then use PREVIEW=0 to insert them. Only active entries are included unless INCLUDE_INACTIVE=1.

```sh
./scripts/seed-rental-houses.sh
COUNTRIES="Ireland,Northern Ireland,France" ./scripts/seed-rental-houses.sh
PREVIEW=0 COUNTRIES="Hong Kong" LIMIT=10 INCLUDE_INACTIVE=0 ./scripts/seed-rental-houses.sh
```

Existing branches and studios are skipped. Import branches before studios. No Supplier, Contact or Address is created or changed. After verifying a trading partner, link its approved Supplier on Partner Rental House.

## Staff use

1. Open **Sub Hire Order**.
2. Click **Pick Rental House**.
3. Filter by country, city, category or brand.
4. Choose the nearest branch. Check the **Supplier** link before creating a sub-hire order.
5. Confirm dates and raise the sub-hire as usual. Pickup routing still uses the partner address.

For a multi-week or monthly supplier agreement, open **Supplier Lease Agreement** instead of a daily sub-hire. Set the supplier, start date, and either an end date or leave the end blank for an open lease. Enter the billing period, rate per period, minimum term, buyout, deposit and insurance certificate. Link each item and its serials. Confirming the agreement adds that quantity to availability until the return due date. **Create Period Purchase Order** raises a draft ERPNext Purchase Order for the current billing period. A daily job opens a ToDo when the renewal reminder or return due date arrives.

ERPNext Subscription bills customers, so it is not used for gear leased in from a supplier. A Purchase Order alone does not keep leased serials in availability or remind staff to return them. The lease agreement owns the term; the Purchase Order remains the accounts document.

The same rows are on **AV Rental → Rental House Directory**, with filters for country, city, category, brand and status.

## Studios

Studio and venue contacts are in [`apps/av_rental/av_rental/data/studios.json`](../apps/av_rental/av_rental/data/studios.json). The loader writes **Studio Venue** records, including published stages and any on-site rental house already in this directory.

```sh
./scripts/seed-studios.sh
```

On a **Rental Project**, choose **Studio Venue**. The form fills Venue Name, Venue Address and, when the phone is published, Site Phone. Quotes and the carnet use that venue name. A hold, sub-hire or shipment can point at the same studio. **Studio Directory** filters by country, city, type and minimum stage size.

Every active studio stores an official website, or an official film-commission listing when the studio site could not be read. A studio with no confirmation stays inactive. The seed currently holds 111 active studios. France has 20, the United Kingdom 25 and the United States 21. Closed, rebranded, unverified and non-studio names stay in the file and are not offered as active venues.

## Coverage notes

Priority markets are Ireland, Northern Ireland, the UK, France, the United States and Hong Kong. Secondary hubs include Spain, Belgium, the Netherlands, Germany, Italy, Singapore, mainland China, Japan, Taiwan, the UAE and Australia. Further markets added for visiting productions include Portugal, Switzerland, Austria, the Czech Republic, Hungary, Poland, Malta, the Nordics, Canada, South Korea, Thailand, Malaysia, the Philippines, Vietnam, India, South Africa, Morocco, Mexico, New Zealand and Puerto Rico. Macau desks are stored with country China and market Macau. South Korea desks are stored with country `Korea, Republic of` and market South Korea. Puerto Rico desks are stored with country and market Puerto Rico. US branch `region` is the state or DC code.

Irish and UK addresses that are a registered office, a corporate suite, or a residential address are flagged in the branch notes and shown on the Rental House Directory report.

Closed, merged, rebranded or unverified names stay in the JSON with that status and are not offered as active hire desks. Examples: Transpalux merged into TRANSPA, Panavision Alga is now Panavision Paris, Gearhouse Broadcast is Gravity Media, Hollywood Rentals now trades from the MBS Sylmar depot, Pixipixel closed in November 2024, Movietech merged into Sunbelt, Media Film Service is now ARRI Rental UK, XL Video is now PRG, PSAV is now Encore, Panavision Lee Lighting is now Panalux, Resolution Rentals in Pittsburgh is now Lightbulb Rentals, TRANSPA Lille closed after liquidation, BorrowLenses merged into Lensrentals, Location Sound and Coffey Sound now trade through Trew Audio, VER is now PRG Gear, Cinequipt Minneapolis is now Red Star, and Cinevo Culver City closed in March 2024.

This is a working hire directory, not a claim that every freelance kit owner in each city is listed. Remaining gaps include smaller regional French desks whose street address was not published, Japanese houses whose official contact page was not confirmed, Irish AV names that could not be matched to a live hire desk, and hotel-only Encore desks that were not transcribed one by one.
