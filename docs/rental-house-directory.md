# Rental House Directory

The sub-hire flow already uses ERPNext **Supplier** plus optional **Partner Rental House** branches for pickup routing. This directory loads public hire-desk contacts for houses the Dublin desk may sub-hire from.

## Source data

Reviewable seed file: [`apps/av_rental/av_rental/data/rental_houses.json`](../apps/av_rental/av_rental/data/rental_houses.json).

Each house records trading name, website, categories, brands, status, source URL and the date contacts were checked. Multi-branch companies are one supplier with one Partner Rental House row per branch.

Blank fields were not published or could not be verified. Personal staff emails and mobiles were omitted even when a directory named them.

## Load

After migrate, the directory seeds automatically. To re-run or limit by country:

```sh
./scripts/seed-rental-houses.sh
COUNTRIES="Ireland,Northern Ireland,France" ./scripts/seed-rental-houses.sh
COUNTRIES="Hong Kong" LIMIT=10 INCLUDE_INACTIVE=0 ./scripts/seed-rental-houses.sh
```

The loader is idempotent: re-running updates the same Supplier, Contact, Address and Partner Rental House records.

## Staff use

1. Open **Sub Hire Order**.
2. Click **Pick Rental House**.
3. Filter by country, city, category or brand.
4. Choose the nearest branch. The form fills **Partner Rental House** and **Supplier**.
5. Confirm dates and raise the sub-hire as usual. Pickup routing still uses the partner address.

The same rows are on **AV Rental → Rental House Directory**, with filters for country, city, category, brand and status.

## Coverage notes

Priority markets are Ireland, Northern Ireland, the UK, France, the United States and Hong Kong. Secondary hubs include Spain, Belgium, the Netherlands, Germany, Italy, Singapore, mainland China, Japan, Taiwan, the UAE and Australia. Further markets added for visiting productions include Portugal, Switzerland, Austria, the Czech Republic, Hungary, Poland, Malta, the Nordics, Canada, South Korea, Thailand, Malaysia, the Philippines, Vietnam, India, South Africa, Morocco, Mexico, New Zealand and Puerto Rico. Macau desks are stored with country China and market Macau. South Korea desks are stored with country `Korea, Republic of` and market South Korea. Puerto Rico desks are stored with country and market Puerto Rico. US branch `region` is the state or DC code.

Irish and UK addresses that are a registered office, a corporate suite, or a residential address are flagged in the branch notes and shown on the Rental House Directory report.

Closed, merged, rebranded or unverified names stay in the JSON with that status and are not offered as active hire desks. Examples: Transpalux merged into TRANSPA, Panavision Alga is now Panavision Paris, Gearhouse Broadcast is Gravity Media, Hollywood Rentals now trades from the MBS Sylmar depot, Pixipixel closed in November 2024, Movietech merged into Sunbelt, Media Film Service is now ARRI Rental UK, XL Video is now PRG, PSAV is now Encore, Panavision Lee Lighting is now Panalux, Resolution Rentals in Pittsburgh is now Lightbulb Rentals, TRANSPA Lille closed after liquidation, BorrowLenses merged into Lensrentals, Location Sound and Coffey Sound now trade through Trew Audio, VER is now PRG Gear, Cinequipt Minneapolis is now Red Star, and Cinevo Culver City closed in March 2024.

This is a working hire directory, not a claim that every freelance kit owner in each city is listed. Remaining gaps include smaller regional French desks whose street address was not published, Japanese houses whose official contact page was not confirmed, Irish AV names that could not be matched to a live hire desk, and hotel-only Encore desks that were not transcribed one by one.
