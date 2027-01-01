# Localization (i18n) Guide

`av_rental` uses Frappe's native CSV translation loader under `apps/av_rental/av_rental/translations/`.

## Supported Languages

| Code | Language | Catalog | Status |
| --- | --- | --- | --- |
| `en` | English | Source strings (JS `__()`, Python `frappe._()`, DocType JSONs) | Default |
| `fr` | French | [fr.csv](../apps/av_rental/av_rental/translations/fr.csv) | Complete (100% coverage) |
| `es` | Spanish | [es.csv](../apps/av_rental/av_rental/translations/es.csv) | Complete (100% coverage) |
| `de` | German | [de.csv](../apps/av_rental/av_rental/translations/de.csv) | Complete (100% coverage) |

Public intake pages use the same catalogs for field labels and form actions.

## What Is Localized

- All **DocType names, field labels, and Select options** across all `av_rental` DocTypes and ERPNext Custom Fields.
- All **10 Desk Client Scripts** (`public/js/*.js`): buttons, dialogs, alerts, table headers, scanner modal, barcode label popups, compliance summaries, and ATA Carnet manifest printouts.
- All **8 Script Reports**: column headers, summary KPI cards, chart dataset names, and prompt messages.
- All **20 Workspace shortcuts**.

> **Note:** Industry manufacturer names, SKUs, MPNs, serial numbers, and user-entered project/client notes are intentionally kept untranslated.

## Switching Language in ERPNext

- **Per user:** Open **User** → select user → set **Language** (`fr`, `es`, `de`, or `en`) → **Save**.
- **Site-wide default:** Open **System Settings** → set **Language** → **Save**.
- **After updating translation CSVs:**

```bash
docker compose exec backend bench --site avrental.localhost clear-cache
```

## Auditing & Adding New Languages

```bash
# Validate all existing catalogs (missing keys, empty values, duplicates, {0} placeholder parity)
python3 scripts/sync-translations.py --audit

# Extract all UI strings
python3 scripts/sync-translations.py --list

# Scaffold a new locale (e.g. Italian)
python3 scripts/sync-translations.py --template it
```

The automated test suite ([test_i18n.py](../apps/av_rental/tests/test_i18n.py)) and `./scripts/verify-security.sh` enforce **100% translation coverage**, valid `{0}` placeholder parity, zero untranslated `<th>` literals in client JS, and runtime translation calls in every Script Report.
