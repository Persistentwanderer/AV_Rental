#!/usr/bin/env bash
# Run the one-shot bootstrap Job against the deployed Signals PHP image.
set -euo pipefail
cd "$(dirname "$0")/../.."

NAMESPACE="${NAMESPACE:-av-rental-trial}"
JOB_NAME="signals-bootstrap"
JOB_TEMPLATE="k8s/jobs/bootstrap-job.yaml"

command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl is required." >&2; exit 1; }

if [[ ! -f "$JOB_TEMPLATE" ]]; then
    echo "ERROR: Template not found: ${JOB_TEMPLATE}" >&2
    exit 1
fi

PHP_IMAGE="${PHP_IMAGE:-$(kubectl -n "$NAMESPACE" get deployment signals-app -o jsonpath='{.spec.template.spec.containers[?(@.name=="php")].image}' 2>/dev/null || true)}"
if [[ -z "$PHP_IMAGE" ]]; then
    echo "ERROR: Could not resolve PHP image from deployment/signals-app in ${NAMESPACE}. Set PHP_IMAGE explicitly." >&2
    exit 1
fi

echo "Using bootstrap image: ${PHP_IMAGE}"
kubectl -n "$NAMESPACE" delete job "$JOB_NAME" --ignore-not-found --wait=true

echo "Creating Job ${NAMESPACE}/${JOB_NAME}..."
sed "s|__SIGNALS_PHP_IMAGE__|${PHP_IMAGE}|g" "$JOB_TEMPLATE" | kubectl -n "$NAMESPACE" apply -f -

echo "Waiting for bootstrap pod to start..."
kubectl -n "$NAMESPACE" wait --for=condition=ready pod -l "job-name=${JOB_NAME}" --timeout=120s || true

echo "Streaming logs from Job/${JOB_NAME}..."
kubectl -n "$NAMESPACE" logs -f "job/${JOB_NAME}" || true

echo "Waiting for Job/${JOB_NAME} completion..."
if ! kubectl -n "$NAMESPACE" wait --for=condition=complete "job/${JOB_NAME}" --timeout=600s; then
    echo "ERROR: Bootstrap job did not complete cleanly. Check logs:" >&2
    kubectl -n "$NAMESPACE" logs "job/${JOB_NAME}" --tail=100 >&2 || true
    exit 1
fi

echo "PASS: Bootstrap job completed successfully."
