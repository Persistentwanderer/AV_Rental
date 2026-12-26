# Website & Distribution Page Copy Template — [BRAND_NAME]

Copy-paste-ready marketing, trial-landing, and self-hosting distribution copy for **[BRAND_NAME]** (built on the Signals Rental Framework / AGPL-3.0, packaged for OVH Public Cloud Managed Kubernetes). Replace every `[PLACEHOLDER]` before publishing.

> **Honesty note:** Keep the upstream availability notice accurate while `signals-rental/framework-core` remains unreleased (see [SPIKE.md](../SPIKE.md) and [OUTCOME.md](../OUTCOME.md)). Do not advertise a live Signals sandbox until real upstream source is deployed and [SCENARIO.md](../SCENARIO.md) passes.

---

## Placeholders Reference

| Placeholder | Example |
|---|---|
| `[BRAND_NAME]` | `Harbour Desk` / `AV Rental Signals` |
| `[TAGLINE]` | `Nested dry-hire operations that survive week two.` |
| `[DOMAIN]` | `avrental.example.com` |
| `[TRIAL_URL]` | `https://trial.example.com/trial/` |
| `[REPO_URL]` | `https://github.com/Persistentwanderer/AV_Rental` |
| `[DOCS_URL]` | `https://github.com/Persistentwanderer/AV_Rental/blob/signals/docs/ovh-mks-trial-deployment.md` |
| `[WAITLIST_URL]` | `https://example.com/waitlist` |
| `[CONTACT_EMAIL]` | `hello@example.com` |
| `[OVH_REGION]` | `GRA11 (Gravelines, EU)` |
| `[RESET_SCHEDULE]` | `Every 6 hours (00:00, 06:00, 12:00, 18:00 UTC)` |

---

## 1. Hero Section (Choose 1 Headline Variant)

**Eyebrow Badge:**
- Live mode: `Public Free Trial · Self-Hostable on OVH MKS`
- Pre-release mode: `Open-Source Distribution Kit · Upstream Signals Pending`

**Headline Variant A (Problem-led — recommended):**
> Dry-hire software built for the second week of the show.

**Headline Variant B (Technical / direct):**
> Nested AV rental trees, partial returns, and extensions — without rewriting the job.

**Headline Variant C (Short / portfolio):**
> Keep Truck B untouched when Truck A comes home broken.

**Subheadline:**
> [BRAND_NAME] packages the Signals Rental Framework for real AV and lighting dry-hire workflows: break a festival into trucks, stages, and nested accessories, log partial returns and damage where they happen, and extend one truck without moving another's dates.

**Primary & Secondary CTAs:**
- Pre-release: `Join Release Notification →` (`[WAITLIST_URL]`) | `Browse Deployment Kit` (`[REPO_URL]`)
- Live trial: `Launch Free Trial →` (`[TRIAL_URL]`) | `Self-Host on OVH MKS` (`[DOCS_URL]`)

---

## 2. The Problem — Why Flat Sales Orders Break on Week Two

**Section Title:** One editable order is fine until reality hits the loading bay.

**Lead Copy:**
Most general invoicing or inventory tools treat a festival hire as one flat document. That works on quote day. It breaks the second week of the run:

- **Truck A** arrives back early with two damaged wash fixtures and one missing power cable.
- The promoter keeps the rest of **Truck A** for an extra three days.
- **Truck B** stays on schedule and comes home clean.

In a flat sales order, logging that incident rewrites the whole job — erasing the baseline plan, mixing Truck A's exceptions into Truck B's manifest, and losing the audit trail of who changed what.

**Solution Callout:**
[BRAND_NAME] models each show as a tree of independent rentals (`Show R0 → Truck A, Truck B`) with nested accessories persisted directly under parent lines. Every dispatch, partial return, disposition, and extension stays scoped to the node it touches.

---

## 3. Core Capabilities

| Capability | Headline | Body Copy |
|---|---|---|
| Nested Trees | Job → Truck → Zone | Organize complex shows with associated child rentals and persisted included accessories (fixture → clamp → power cable), not visual indentation. |
| Partial Returns | Check in what actually arrived | Process partial manifests, record damaged/missing/repair dispositions, and keep remaining items open without blocking sibling rentals. |
| Safe Extensions | Extend one truck, freeze the rest | Extending Truck A creates a follow-on rental (`A1`) for the new window while leaving Truck A's original record and Truck B's dates intact. |
| Open Architecture | API-first & EU-hostable | Runs on PHP 8.4, PostgreSQL 17 (`btree_gist`, `pg_trgm`), and Redis 7 with an OpenAPI-documented REST API and Sanctum tokens. |

---

## 4. Public Free Trial Sandbox

**Section Title:** Try the two-truck scenario in 5 minutes — no credit card, no signup form.

**Body Copy:**
Our shared public sandbox opens directly to a guided demo workspace (`R0` festival root, **Truck A**, and **Truck B**) with a restricted non-admin demo account.

**Sandbox Rules (Transparent Banner):**
- Shared environment: please do **not** enter real customer or confidential data.
- Automatic reset: **[RESET_SCHEDULE]** (cluster-wide Redis maintenance mode during wipe & re-seed).
- Outbound email disabled (`MAIL_MAILER=log`); public self-registration blocked (`403`).
- EU-hosted on OVH Public Cloud (**[OVH_REGION]**).

**5-Minute Guided Tour:**
1. Open the festival tree (`R0` → **Truck A**, **Truck B**).
2. Inspect nested accessories persisted under a Truck B fixture line.
3. Dispatch both trucks and confirm independent fulfilment traces.
4. Partially return **Truck A** with damaged/missing dispositions — confirm **Truck B** is unchanged.
5. Extend **Truck A** into `A1` — verify `A`'s original version/dates and `B`'s state stay untouched.

---

## 5. Distribution & Self-Hosting on OVH MKS

**Section Title:** Deploy the same stack in your own OVH Public Cloud account.

**Body Copy:**
Every container, Kubernetes manifest, NetworkPolicy, Helm values file, and optional Terraform module used for our trial is included in this repository. No vendor lock-in, no hidden control plane.

- **Free MKS control plane** with autoscaling `b3-8` worker pool (2–3 nodes).
- **Hardened non-root containers**: `php:8.4-fpm-bookworm` + `nginxinc/nginx-unprivileged:1.27-alpine`.
- **Automatic TLS & rate limiting**: `ingress-nginx` + `cert-manager` Let's Encrypt on OVH Octavia Load Balancer.
- **Strict egress isolation**: `default-deny-all` `NetworkPolicy` blocking outbound internet traffic from app pods.
- **Managed DB option**: Drop-in Kustomize overlay to switch to OVH Managed PostgreSQL + Valkey/Redis with TLS.
- **Repeatable operations**: `make ovh-configure`, `make ovh-preflight`, `make ovh-secrets`, `make ovh-deploy`, `make ovh-bootstrap`, `make ovh-reset`, and `make ovh-verify`.

**Quickstart Snippet:**
```sh
git clone [REPO_URL].git
cd AV_Rental
git checkout signals

./scripts/ovh/configure.sh --domain trial.your-domain.tld --registry ghcr.io/your-org --ops-email ops@your-domain.tld
./scripts/ovh/preflight.sh
./scripts/ovh/create-secrets.sh
./scripts/ovh/deploy.sh
./scripts/ovh/bootstrap.sh
```

> **Note:** Production image builds intentionally fail fast until official `signals-rental/framework-core` source is present in `framework-core/`.

---

## 6. Built For vs. Out of Scope

| Built for (Current Scope) | Out of Scope (Not Claimed) |
|---|---|
| Nested AV & lighting dry-hire jobs (show → truck → zone) | Crew scheduling & call-sheet payroll |
| Partial returns, damage & missing item dispositions | Truck routing & GPS fleet telematics |
| Independent child extensions without mutating siblings | Automated invoicing & payment processing |
| Shared public sandbox with automated 6h reset | Barcode / RFID hardware integrations |
| Self-hosted OVH MKS deployment with Kustomize & Terraform | Custom fork of upstream Signals core |

---

## 7. FAQ

**When will the live Signals trial be available?**
Official `signals-rental/framework-core` source is pending upstream public release (checked on 6 November 2026; see `SPIKE.md`). The OVH MKS deployment kit, landing portal, auto-reset jobs, and `SCENARIO.md` verification harness are ready to go the moment upstream source ships.

**Why does the sandbox reset every 6 hours?**
A scheduled Kubernetes `CronJob` wipes and re-seeds PostgreSQL inside cluster-wide Redis maintenance mode so every visitor starts with a clean, predictable festival scenario and shared data cannot accumulate or leak.

**Is EU hosting supported?**
Yes. The Terraform module defaults to OVH Public Cloud region `[OVH_REGION]` with `csi-cinder-high-speed` storage and optional OVH Managed PostgreSQL / Valkey.

**Can I run this without Kubernetes?**
Yes. The repository retains `compose.yaml` and `compose.infrastructure.yaml` for local PostgreSQL 17 + Redis 7 + PHP 8.4 development, and `docker/distribution.Dockerfile` packages this distribution website as a lightweight static Nginx container.

---

## 8. Release & Social Distribution Blurbs

**GitHub Repository Description (≤ 160 chars):**
> AV & lighting dry-hire distribution kit for Signals: nested rental trees, isolated truck extensions, /trial/ sandbox portal, and OVH MKS deployment manifests.

**OpenGraph / SEO Meta Copy:**
- `og:title`: `[BRAND_NAME] — Nested AV Dry-Hire & OVH MKS Trial Kit`
- `og:description`: `Dry-hire workflows built for week two: break shows into independent trucks, log partial returns and damage without rewriting siblings, and deploy cleanly on OVH MKS.`

**Short Announcement Post (LinkedIn / Forum / Discord):**
> We put together a production-ready distribution and public free-trial kit for **[BRAND_NAME]** on OVH Public Cloud Managed Kubernetes (`MKS`).
>
> Built for the awkward part of AV dry-hire: when Truck A returns early with a broken wash and needs a 3-day extension while Truck B keeps running untouched.
>
> Includes: non-root PHP 8.4 + Nginx containers, a `/trial/` sandbox portal with automated 6-hour resets, strict `NetworkPolicy` isolation, Kustomize + optional Terraform for OVH MKS, and a 7-step API acceptance verifier.
>
> Note: upstream `signals-rental/framework-core` source is still pending public release — our kit fails fast until official code lands, and ships zero fake placeholders.
>
> Explore the kit: `[REPO_URL]`
