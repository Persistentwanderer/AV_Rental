# AV Rental — Gmail RMA Tracking Add-on (Zero-PII)

A deployable **Google Workspace Gmail Add-on** (Apps Script V8) that inspects the currently selected email inside desktop or mobile Gmail, matches serialized units/components and supplier brands against your AV Rental server, offers pre-filled RMA fields, and keeps subscribed threads synced automatically every 5 minutes.

## Privacy & Security Model (Zero-PII)

- **No Gmail OAuth tokens stored on AV Rental.** All Gmail access runs inside Google Workspace under the user's own Apps Script authorization.
- **No personal sender addresses or names leave Gmail.** `extractDomain_()` strips `Name <user@arri.com>` to `arri.com` and `scrubEmails_()` replaces email addresses in subjects/bodies with `[redacted-email]` before any `UrlFetchApp` call.
- **Per-thread capability tokens (`CapGmailThreadSync`).** Each subscribed thread receives a 90-day HMAC-SHA256 token scoped strictly to one subscription & one `thread_id`, so the background 5-minute sync trigger never needs the user's full API bearer token.

## Installation

### Option A — Google Apps Script Editor (quickest)
1. Go to https://script.google.com and create a **New Project**.
2. In **Project Settings**, enable **Show "appsscript.json" manifest file in editor**.
3. Replace `appsscript.json` and `Code.gs` with the files from this directory.
4. Click **Deploy → Test deployments → Install** to load the Add-on directly into your Gmail sidebar.
5. Open Gmail, select the **AV Rental RMA Tracker** sidebar icon, enter your **AV Rental Server URL** (e.g. `https://rental-erp.zalfie.com`) and API Bearer Token, then click **Save Settings & Enable 5-min Sync**.

### Option B — `clasp` CLI
```sh
npm install -g @google/clasp
clasp login
clasp create --title "AV Rental RMA Tracker" --type standalone
cp appsscript.json Code.gs .
clasp push
```

## How Thread Sync Works

1. Open any supplier RMA email in Gmail. The contextual trigger `onGmailMessageOpen` extracts unit SNs, supplier domains, RMA numbers, carrier tracking numbers, status, and ETA.
2. Confirm or adjust the pre-filled fields, leave **Keep subscribed to thread** enabled, and click **Create RMA & Subscribe** (auto-quarantines the unit) or **Link Existing RMA & Subscribe**.
3. `ensureSyncTrigger_()` creates a 5-minute time-driven trigger running `syncSubscribedThreads()`. Each reply is posted idempotently to `/api/v1/integrations/gmail/sync/{token}` — duplicate message IDs are ignored, tracking URLs & statuses update automatically, and a PAT/QC reminder is emitted when status reaches `Received Back`.
