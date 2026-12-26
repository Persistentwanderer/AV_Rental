#!/usr/bin/env bash
# Generate and apply Kubernetes secrets directly in-cluster without writing secrets to git.
# Idempotent: preserves existing Secret keys unless explicitly overridden or ROTATE_ALL=true.
set -euo pipefail

NAMESPACE="${NAMESPACE:-av-rental-trial}"
ROTATE_ALL="${ROTATE_ALL:-false}"
RESET_INTERVAL_HOURS="${RESET_INTERVAL_HOURS:-6}"
RESET_SCHEDULE_LABEL="${RESET_SCHEDULE_LABEL:-Every 6 hours (00:00, 06:00, 12:00, 18:00 UTC)}"
LOGIN_URL="${LOGIN_URL:-/login}"
WEBSITE_URL="${WEBSITE_URL:-}"
STATUS_NOTICE="${STATUS_NOTICE:-}"
PUBLISH_DEMO_CREDENTIALS_ON_LANDING="${PUBLISH_DEMO_CREDENTIALS_ON_LANDING:-false}"

command -v kubectl >/dev/null 2>&1 || { echo "ERROR: kubectl is required." >&2; exit 1; }
command -v openssl >/dev/null 2>&1 || { echo "ERROR: openssl is required." >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 is required." >&2; exit 1; }

read_existing_key() {
    local key="$1"
    if [[ "$ROTATE_ALL" == "true" ]]; then
        return 0
    fi
    if kubectl -n "$NAMESPACE" get secret signals-secrets >/dev/null 2>&1; then
        local encoded
        encoded="$(kubectl -n "$NAMESPACE" get secret signals-secrets -o "jsonpath={.data.${key}}" 2>/dev/null || true)"
        if [[ -n "$encoded" ]]; then
            printf '%s' "$encoded" | python3 -c 'import base64, sys; sys.stdout.write(base64.b64decode(sys.stdin.read()).decode("utf-8"))'
        fi
    fi
}

existing_app_key="$(read_existing_key APP_KEY)"
existing_db_pw="$(read_existing_key DB_PASSWORD)"
existing_redis_pw="$(read_existing_key REDIS_PASSWORD)"
existing_admin_name="$(read_existing_key ADMIN_NAME)"
existing_admin_email="$(read_existing_key ADMIN_EMAIL)"
existing_admin_pw="$(read_existing_key ADMIN_PASSWORD)"
existing_demo_email="$(read_existing_key TRIAL_DEMO_EMAIL)"
existing_demo_pw="$(read_existing_key TRIAL_DEMO_PASSWORD)"

APP_KEY="${APP_KEY:-${existing_app_key:-base64:$(openssl rand -base64 32)}}"
DB_PASSWORD="${DB_PASSWORD:-${existing_db_pw:-$(openssl rand -hex 24)}}"
REDIS_PASSWORD="${REDIS_PASSWORD:-${existing_redis_pw:-$(openssl rand -hex 24)}}"
ADMIN_NAME="${ADMIN_NAME:-${existing_admin_name:-Sandbox Administrator}}"
ADMIN_EMAIL="${ADMIN_EMAIL:-${existing_admin_email:-admin@example.invalid}}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-${existing_admin_pw:-$(openssl rand -base64 24 | tr -d '\n/+=' | cut -c1-24)}}"
TRIAL_DEMO_EMAIL="${TRIAL_DEMO_EMAIL:-${existing_demo_email:-trial@example.invalid}}"
TRIAL_DEMO_PASSWORD="${TRIAL_DEMO_PASSWORD:-${existing_demo_pw:-$(openssl rand -base64 18 | tr -d '\n/+=' | cut -c1-16)}}"

if [[ "$TRIAL_DEMO_EMAIL" == "$ADMIN_EMAIL" ]]; then
    echo "ERROR: TRIAL_DEMO_EMAIL must differ from ADMIN_EMAIL." >&2
    exit 1
fi

echo "Ensuring namespace ${NAMESPACE} exists..."
kubectl create namespace "$NAMESPACE" --dry-run=client -o yaml | kubectl apply -f -

if [[ "$ROTATE_ALL" == "true" ]]; then
    echo "ROTATE_ALL=true: regenerating unset secret keys..."
elif [[ -n "$existing_app_key" ]]; then
    echo "Existing signals-secrets detected: preserving unspecified keys."
fi

echo "Creating/updating Secret signals-secrets in ${NAMESPACE}..."
kubectl -n "$NAMESPACE" create secret generic signals-secrets \
    --from-literal="APP_KEY=${APP_KEY}" \
    --from-literal="DB_PASSWORD=${DB_PASSWORD}" \
    --from-literal="REDIS_PASSWORD=${REDIS_PASSWORD}" \
    --from-literal="ADMIN_NAME=${ADMIN_NAME}" \
    --from-literal="ADMIN_EMAIL=${ADMIN_EMAIL}" \
    --from-literal="ADMIN_PASSWORD=${ADMIN_PASSWORD}" \
    --from-literal="TRIAL_DEMO_EMAIL=${TRIAL_DEMO_EMAIL}" \
    --from-literal="TRIAL_DEMO_PASSWORD=${TRIAL_DEMO_PASSWORD}" \
    --dry-run=client -o yaml | kubectl apply -f -

if [[ -n "${REGISTRY_SERVER:-}" && -n "${REGISTRY_USERNAME:-}" && -n "${REGISTRY_PASSWORD:-}" ]]; then
    echo "Creating/updating imagePullSecret registry-credentials in ${NAMESPACE}..."
    kubectl -n "$NAMESPACE" create secret docker-registry registry-credentials \
        --docker-server="$REGISTRY_SERVER" \
        --docker-username="$REGISTRY_USERNAME" \
        --docker-password="$REGISTRY_PASSWORD" \
        --dry-run=client -o yaml | kubectl apply -f -
fi

landing_demo_password=""
if [[ "$PUBLISH_DEMO_CREDENTIALS_ON_LANDING" == "true" ]]; then
    landing_demo_password="$TRIAL_DEMO_PASSWORD"
    echo "Publishing demo credentials to trial-landing-config ConfigMap..."
else
    echo "Keeping demo password hidden from /trial/config.json (set PUBLISH_DEMO_CREDENTIALS_ON_LANDING=true to display it)."
fi

config_json="$(
    DEMO_EMAIL="$TRIAL_DEMO_EMAIL" \
    DEMO_PASSWORD="$landing_demo_password" \
    RESET_INTERVAL_HOURS="$RESET_INTERVAL_HOURS" \
    RESET_SCHEDULE_LABEL="$RESET_SCHEDULE_LABEL" \
    LOGIN_URL="$LOGIN_URL" \
    WEBSITE_URL="$WEBSITE_URL" \
    STATUS_NOTICE="$STATUS_NOTICE" \
    python3 -c '
import json, os
print(json.dumps({
    "demoEmail": os.environ["DEMO_EMAIL"],
    "demoPassword": os.environ["DEMO_PASSWORD"],
    "resetIntervalHours": int(os.environ["RESET_INTERVAL_HOURS"]),
    "resetScheduleLabel": os.environ["RESET_SCHEDULE_LABEL"],
    "loginUrl": os.environ["LOGIN_URL"],
    "websiteUrl": os.environ["WEBSITE_URL"],
    "statusNotice": os.environ["STATUS_NOTICE"],
}, indent=2))
'
)"

kubectl -n "$NAMESPACE" create configmap trial-landing-config \
    --from-literal="config.json=${config_json}" \
    --dry-run=client -o yaml | kubectl apply -f -

echo "Secrets applied in namespace ${NAMESPACE}."
echo "Admin credentials are stored only in Secret/signals-secrets."
