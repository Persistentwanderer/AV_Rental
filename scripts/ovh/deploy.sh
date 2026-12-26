#!/usr/bin/env bash
# Deploy the Signals public free-trial sandbox to OVH MKS via Kustomize.
set -euo pipefail
cd "$(dirname "$0")/../.."

OVERLAY="${1:-k8s/overlays/ovh-mks}"
NAMESPACE="${NAMESPACE:-av-rental-trial}"

command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl is required." >&2; exit 1; }

if [[ ! -d "$OVERLAY" ]]; then
    echo "ERROR: Overlay directory not found: ${OVERLAY}" >&2
    exit 1
fi

echo "Current Kubernetes context: $(kubectl config current-context)"
if ! kubectl -n "$NAMESPACE" get secret signals-secrets >/dev/null 2>&1; then
    echo "ERROR: Secret signals-secrets not found in namespace ${NAMESPACE}." >&2
    echo "Run ./scripts/ovh/create-secrets.sh first." >&2
    exit 1
fi

echo "Applying ${OVERLAY}..."
kubectl apply -k "$OVERLAY"

echo "Waiting for core rollouts..."
if kubectl -n "$NAMESPACE" get statefulset postgres >/dev/null 2>&1; then
    kubectl -n "$NAMESPACE" rollout status statefulset/postgres --timeout=300s
fi
if kubectl -n "$NAMESPACE" get deployment redis >/dev/null 2>&1; then
    kubectl -n "$NAMESPACE" rollout status deployment/redis --timeout=180s
fi
kubectl -n "$NAMESPACE" rollout status deployment/signals-app --timeout=300s
kubectl -n "$NAMESPACE" rollout status deployment/signals-worker --timeout=180s
kubectl -n "$NAMESPACE" rollout status deployment/signals-scheduler --timeout=180s

echo
echo "Deployment rollouts complete."
echo "For a first-time database bootstrap, run a one-shot Job executing /usr/local/bin/trial/bootstrap-trial.sh"
echo "(see docs/ovh-mks-trial-deployment.md)."
