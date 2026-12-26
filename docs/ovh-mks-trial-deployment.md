# OVH Public Cloud / Managed Kubernetes (MKS) — Public Free Trial Deployment

> **Status: Infrastructure ready, upstream source still blocked.**
> As recorded in [SPIKE.md](../SPIKE.md) and [OUTCOME.md](../OUTCOME.md), official `signals-rental/framework-core` source is not yet publicly obtainable. Every image build and container entrypoint in this repository intentionally fails fast until real upstream source is placed in `framework-core/`.

This runbook deploys the **shared public free-trial sandbox** of AV Rental (Signals) on **OVH Public Cloud Managed Kubernetes (MKS)** with:

- Production multi-target container images (`php:8.4-fpm-bookworm` + `nginxinc/nginx-unprivileged:1.27-alpine`).
- A static public trial landing portal at `/trial/` with session-aware redirect from `/`.
- Disabled public self-registration (`/register` and `/signup` return `403`).
- Restricted non-admin demo user provisioning (`scripts/trial/provision-demo-user.sh`).
- Cluster-wide Redis-backed maintenance mode and scheduled 6-hour auto-reset `CronJob`.
- Disabled outbound email (`MAIL_MAILER=log`), strict `NetworkPolicy` egress isolation, NGINX Ingress rate limiting, security headers, and bounded HPA (`2..4` replicas).

## Architecture

```mermaid
flowchart LR
    visitor["Public Visitor"] --> lb["OVH Octavia Load Balancer"]
    lb --> ingress["ingress-nginx (TLS via cert-manager)"]
    ingress --> app["signals-app (2..4 pods)\nweb (nginx :8080) + php-fpm (:9000)"]
    app --> pg["PostgreSQL 17 StatefulSet\n(csi-cinder-high-speed 20Gi)"]
    app --> redis["Redis 7 (cache/sessions/queues/maintenance)"]
    worker["signals-worker"] --> pg
    worker --> redis
    scheduler["signals-scheduler"] --> pg
    scheduler --> redis
    reset["CronJob: signals-sandbox-reset\n(every 6h UTC)"] --> pg
    reset --> redis
```

`NetworkPolicy` (`default-deny-all`) isolates the `av-rental-trial` namespace:
- Only `ingress-nginx` can reach `signals-app` on TCP `8080`.
- Only `app`, `worker`, `scheduler`, and `reset` can reach PostgreSQL (`5432`) and Redis (`6379`).
- Outbound internet egress from application workloads is blocked (DNS + Postgres + Redis only).

## Cost & Sizing Baseline (OVH Public Cloud)

| Component | Baseline | Notes |
|---|---|---|
| OVH MKS control plane | Managed | Free on OVH Public Cloud |
| Worker node pool | 2 × `b3-8` (max 3 autoscale) | General purpose, anti-affinity enabled, hourly billing for trial |
| Load Balancer | 1 × Octavia `small` | Provisioned automatically by `ingress-nginx` Service |
| Persistent Volume | 20 Gi `csi-cinder-high-speed` | Used by in-cluster PostgreSQL 17 (`PGDATA=/var/lib/postgresql/data/pgdata`) |
| Optional registry | OVH Private Registry `SMALL` or GHCR | Set `enable_private_registry = true` in Terraform if desired |

## 1. Provision the OVH MKS Cluster

Create the cluster in the **OVHcloud Control Panel** (Public Cloud → Managed Kubernetes) or use the optional Terraform module under `infra/ovh/terraform/`:

```sh
cd infra/ovh/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your OVH Public Cloud project ID (ovh_service_name)
export OVH_ENDPOINT=ovh-eu
export OVH_APPLICATION_KEY=...
export OVH_APPLICATION_SECRET=...
export OVH_CONSUMER_KEY=...

terraform init
terraform plan
terraform apply
terraform output -raw kubeconfig > ~/.kube/av-rental-ovh-mks.yaml
chmod 600 ~/.kube/av-rental-ovh-mks.yaml
export KUBECONFIG=~/.kube/av-rental-ovh-mks.yaml
```

Confirm nodes are ready:

```sh
kubectl get nodes -o wide
kubectl get storageclass
```

## 2. Install Cluster Add-ons (`ingress-nginx` & `cert-manager`)

Install once per cluster:

```sh
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm repo add jetstack https://charts.jetstack.io
helm repo update

helm upgrade --install ingress-nginx ingress-nginx/ingress-nginx \
  --namespace ingress-nginx --create-namespace \
  -f k8s/platform/ingress-nginx-values.yaml

helm upgrade --install cert-manager jetstack/cert-manager \
  --namespace cert-manager --create-namespace \
  --set crds.enabled=true
```

Edit `ops@example.com` in `k8s/platform/cert-manager-issuers.yaml`, then apply:

```sh
kubectl apply -f k8s/platform/cert-manager-issuers.yaml
```

Get the external Load Balancer IP and point your DNS `A` record (`trial.your-domain.tld`) to it:

```sh
kubectl -n ingress-nginx get svc ingress-nginx-controller
```

## Standalone Distribution Website (`rental-erp.zalfie.com`)

The standalone pre-release/distribution website (`website/` + `docker/distribution.Dockerfile`) has no dependency on `framework-core/` and can be deployed immediately to OVH MKS using `k8s/website/`:

```sh
export REGISTRY=ghcr.io/<your-org>   # or <ovh-harbor-host>/<project>
export TAG=v0.1.0
./scripts/ovh/build-and-push-website.sh
kubectl apply -k k8s/website
kubectl -n av-rental-website rollout status deployment/av-rental-website --timeout=180s
```

`k8s/website/` is configured for `https://rental-erp.zalfie.com` (TLS secret `rental-erp-zalfie-tls` via `letsencrypt-prod`) with strict `default-deny-all` NetworkPolicy (ingress from `ingress-nginx` only, zero egress). Update `k8s/website/configmap.yaml` before flipping `"mode"` from `"pre-release"` to `"live"` once the Signals trial stack is running.

## 3. Obtain Upstream Source & Build/Push Images

Once official `signals-rental/framework-core` is available and placed in `framework-core/`:

```sh
export REGISTRY=ghcr.io/<your-org>   # or <ovh-harbor-host>/<project>
export TAG=v0.1.0
./scripts/ovh/build-and-push.sh
```

Update the deployment values with one command (or edit the overlay files directly):

```sh
./scripts/ovh/configure.sh \
  --domain trial.your-domain.tld \
  --registry ghcr.io/<your-org> \
  --tag v0.1.0 \
  --ops-email ops@your-domain.tld
# Add --private-registry true if pulling from a private registry.
```

This updates `k8s/overlays/ovh-mks/kustomization.yaml`, `patches/ingress-patch.yaml`, `patches/configmap-patch.yaml` (`APP_URL`), and `k8s/platform/cert-manager-issuers.yaml`.

Run preflight checks before deploying:

```sh
./scripts/ovh/preflight.sh
```

## 4. Create Secrets & Configure Trial Landing Page

Generate strong secrets directly in Kubernetes (nothing written to git). Subsequent runs preserve existing secret keys unless overridden or `ROTATE_ALL=true` is set:

```sh
export ADMIN_EMAIL="ops@your-domain.tld"
export TRIAL_DEMO_EMAIL="trial@your-domain.tld"
export WEBSITE_URL="https://www.your-domain.tld"
export PUBLISH_DEMO_CREDENTIALS_ON_LANDING=true   # or false to distribute credentials manually
./scripts/ovh/create-secrets.sh
```

If using a private registry, also export `REGISTRY_SERVER`, `REGISTRY_USERNAME`, and `REGISTRY_PASSWORD` before running `create-secrets.sh` so `registry-credentials` is created.

## 5. Deploy to OVH MKS

```sh
./scripts/ovh/deploy.sh
```

To migrate later to OVH Managed PostgreSQL and OVH Managed Valkey/Redis:
1. Update endpoints in `k8s/overlays/ovh-managed-db/patches/managed-db-config.yaml`.
2. Tighten the egress CIDR in `k8s/overlays/ovh-managed-db/patches/managed-db-networkpolicy.yaml` to your OVH Private Network / DB IP.
3. Run `./scripts/ovh/deploy.sh k8s/overlays/ovh-managed-db`.

## 6. First-Time Database Bootstrap

Run the one-shot bootstrap Job (`k8s/jobs/bootstrap-job.yaml`) using the deployed `signals-php` image:

```sh
./scripts/ovh/bootstrap.sh
```

Then verify exact Signals role names and evaluate captured acceptance responses from [SCENARIO.md](../SCENARIO.md) with:

```sh
python3 scripts/trial/verify-scenario.py --evidence-json path/to/evidence.json --output-md report.md
```

## 7. Verify & Operate

Check cluster resources and public HTTP endpoints:

```sh
BASE_URL=https://trial.your-domain.tld ./scripts/ovh/verify-trial.sh
```

Expected HTTP codes:
- `/healthz` → `200`
- `/readyz` → `200`
- `/trial/` → `200`
- `/trial/config.json` → `200`
- `/` (unauthenticated) → `302` (to `/trial/`)
- `/register` → `403`

Trigger a manual sandbox reset:

```sh
./scripts/ovh/reset-now.sh
```

Rotate only the demo credentials without touching `DB_PASSWORD`/`APP_KEY` or rebuilding images:

```sh
TRIAL_DEMO_PASSWORD="new-demo-password" PUBLISH_DEMO_CREDENTIALS_ON_LANDING=true ./scripts/ovh/create-secrets.sh
kubectl -n av-rental-trial rollout restart deployment/signals-app
```

Common shortcuts are also available via `Makefile` (`make help`, `make validate`, `make test`, `make preview-website`, `make preview-trial`, `make ovh-preflight`, `make ovh-deploy`, `make ovh-bootstrap`, `make ovh-reset`).

## 8. Clean Teardown

```sh
kubectl delete namespace av-rental-trial
# Wait for the Octavia Load Balancer to be removed before destroying the cluster:
helm -n ingress-nginx uninstall ingress-nginx
helm -n cert-manager uninstall cert-manager
```

If provisioned with Terraform:

```sh
cd infra/ovh/terraform && terraform destroy
```
