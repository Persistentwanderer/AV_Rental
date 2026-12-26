#!/usr/bin/env bash
# Preflight checks before deploying AV Rental (Signals) to OVH MKS.
# Pass --offline to skip live cluster checks.
set -euo pipefail
cd "$(dirname "$0")/../.."

OFFLINE=false
NAMESPACE="${NAMESPACE:-av-rental-trial}"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --offline) OFFLINE=true; shift ;;
        --namespace) NAMESPACE="${2:-}"; shift 2 ;;
        -h|--help)
            echo "Usage: $0 [--offline] [--namespace <ns>]"
            exit 0
            ;;
        *) echo "ERROR: Unknown argument: $1" >&2; exit 1 ;;
    esac
done

errors=0
warnings=0

ok() { printf '[PASS] %s\n' "$1"; }
warn() { printf '[WARN] %s\n' "$1"; warnings=$((warnings + 1)); }
fail() { printf '[FAIL] %s\n' "$1"; errors=$((errors + 1)); }

echo "=== Local CLI Tools ==="
for tool in kubectl openssl python3; do
    if command -v "$tool" >/dev/null 2>&1; then
        ok "$tool found"
    else
        fail "$tool missing"
    fi
done
for tool in helm docker; do
    if command -v "$tool" >/dev/null 2>&1; then
        ok "$tool found"
    else
        warn "$tool missing (needed for platform add-ons / image builds)"
    fi
done

echo "=== Source & Placeholder Checks ==="
if [[ -f framework-core/artisan && ! -f framework-core/public/do-not-use-as-application ]]; then
    ok "framework-core/artisan present"
else
    warn "framework-core/artisan missing (expected until upstream signals-rental/framework-core is released)"
fi

if grep -q "trial\.example\.com" k8s/overlays/ovh-mks/patches/ingress-patch.yaml k8s/overlays/ovh-mks/patches/configmap-patch.yaml; then
    warn "Placeholder domain trial.example.com is still set in k8s/overlays/ovh-mks/patches/ (run scripts/ovh/configure.sh)"
else
    ok "OVH MKS domain placeholder replaced"
fi

if grep -q "ops@example\.com" k8s/platform/cert-manager-issuers.yaml; then
    warn "Placeholder email ops@example.com is still set in k8s/platform/cert-manager-issuers.yaml"
else
    ok "cert-manager contact email placeholder replaced"
fi

echo "=== Kustomize Rendering ==="
if command -v kubectl >/dev/null 2>&1; then
    for target in k8s/base k8s/overlays/ovh-mks k8s/overlays/ovh-managed-db; do
        if kubectl kustomize "$target" >/dev/null; then
            ok "kubectl kustomize $target"
        else
            fail "kubectl kustomize $target failed"
        fi
    done
fi

if [[ "$OFFLINE" == "false" ]]; then
    echo "=== Live Cluster Checks ==="
    if kubectl config current-context >/dev/null 2>&1; then
        ok "kube context: $(kubectl config current-context)"
        if kubectl get namespace ingress-nginx >/dev/null 2>&1; then
            ok "ingress-nginx namespace present"
        else
            warn "ingress-nginx namespace missing"
        fi
        if kubectl get namespace cert-manager >/dev/null 2>&1; then
            ok "cert-manager namespace present"
        else
            warn "cert-manager namespace missing"
        fi
        if kubectl -n "$NAMESPACE" get secret signals-secrets >/dev/null 2>&1; then
            ok "Secret ${NAMESPACE}/signals-secrets present"
        else
            warn "Secret ${NAMESPACE}/signals-secrets missing (run scripts/ovh/create-secrets.sh)"
        fi
    else
        fail "No active Kubernetes context (pass --offline to skip cluster checks)"
    fi
else
    echo "=== Live Cluster Checks ==="
    ok "Skipped (--offline)"
fi

echo
echo "Summary: ${errors} failure(s), ${warnings} warning(s)."
if [[ "$errors" -gt 0 ]]; then
    exit 1
fi
