#!/usr/bin/env bash
# Verify cluster resources and public HTTP endpoints for the Signals trial sandbox.
set -euo pipefail

NAMESPACE="${NAMESPACE:-av-rental-trial}"
BASE_URL="${BASE_URL:-}"

command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl is required." >&2; exit 1; }

echo "=== Pods (${NAMESPACE}) ==="
kubectl -n "$NAMESPACE" get pods -o wide

echo "=== PVCs ==="
kubectl -n "$NAMESPACE" get pvc

echo "=== CronJobs ==="
kubectl -n "$NAMESPACE" get cronjob

echo "=== Ingress & Certificates ==="
kubectl -n "$NAMESPACE" get ingress
kubectl -n "$NAMESPACE" get certificate 2>/dev/null || echo "cert-manager Certificate CRD not found or no certificates yet."

echo "=== NetworkPolicies ==="
kubectl -n "$NAMESPACE" get networkpolicy

if [[ -n "$BASE_URL" ]]; then
    command -v curl >/dev/null 2>&1 || { echo "ERROR: curl is required for HTTP checks." >&2; exit 1; }
    base="${BASE_URL%/}"
    echo "=== HTTP Checks (${base}) ==="
    for path in /healthz /readyz /trial/ /trial/config.json; do
        code="$(curl -sS -o /dev/null -w '%{http_code}' "${base}${path}")"
        echo "${path} -> HTTP ${code}"
    done
    root_code="$(curl -sS -o /dev/null -w '%{http_code}' "${base}/")"
    echo "/ (unauthenticated) -> HTTP ${root_code} (expect 302 to /trial/)"
    reg_code="$(curl -sS -o /dev/null -w '%{http_code}' "${base}/register")"
    echo "/register -> HTTP ${reg_code} (expect 403)"
else
    echo "Tip: pass BASE_URL=https://trial.your-domain.tld to run live HTTP probes."
fi
