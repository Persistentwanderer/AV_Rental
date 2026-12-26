#!/usr/bin/env bash
# Trigger an immediate sandbox reset from CronJob/signals-sandbox-reset and stream logs.
set -euo pipefail

NAMESPACE="${NAMESPACE:-av-rental-trial}"
CRONJOB="${CRONJOB:-signals-sandbox-reset}"
JOB_NAME="manual-reset-$(date -u '+%Y%m%d%H%M%S')"

command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl is required." >&2; exit 1; }

echo "Triggering Job ${NAMESPACE}/${JOB_NAME} from CronJob/${CRONJOB}..."
kubectl -n "$NAMESPACE" create job --from="cronjob/${CRONJOB}" "$JOB_NAME"

echo "Waiting for reset pod to start..."
kubectl -n "$NAMESPACE" wait --for=condition=ready pod -l "job-name=${JOB_NAME}" --timeout=120s || true

echo "Streaming logs from Job/${JOB_NAME}..."
kubectl -n "$NAMESPACE" logs -f "job/${JOB_NAME}" || true

if kubectl -n "$NAMESPACE" wait --for=condition=complete "job/${JOB_NAME}" --timeout=600s; then
    echo "PASS: Manual reset Job/${JOB_NAME} completed."
    exit 0
fi

echo "ERROR: Manual reset Job/${JOB_NAME} failed." >&2
kubectl -n "$NAMESPACE" logs "job/${JOB_NAME}" --tail=100 >&2 || true
exit 1
