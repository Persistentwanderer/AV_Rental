#!/usr/bin/env bash
# Configure OVH MKS overlay and cert-manager issuer values without manual YAML hunting.
set -euo pipefail
cd "$(dirname "$0")/../.."

DOMAIN="${DOMAIN:-}"
REGISTRY="${REGISTRY:-}"
TAG="${TAG:-}"
OPS_EMAIL="${OPS_EMAIL:-}"
PRIVATE_REGISTRY="${PRIVATE_REGISTRY:-}"

usage() {
    cat <<'EOF'
Usage: ./scripts/ovh/configure.sh [options]

Options:
  --domain <hostname>           Public trial hostname (e.g. trial.example.org)
  --registry <prefix>           Container registry prefix (e.g. ghcr.io/org or harbor.ovh/proj)
  --tag <tag>                   Immutable image tag (e.g. v0.1.0)
  --ops-email <email>           Contact email for Let's Encrypt ClusterIssuers
  --private-registry <true|false> Enable or disable imagePullSecrets patch
  -h, --help                    Show this help
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --domain) DOMAIN="${2:-}"; shift 2 ;;
        --registry) REGISTRY="${2:-}"; shift 2 ;;
        --tag) TAG="${2:-}"; shift 2 ;;
        --ops-email) OPS_EMAIL="${2:-}"; shift 2 ;;
        --private-registry) PRIVATE_REGISTRY="${2:-}"; shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) echo "ERROR: Unknown option: $1" >&2; usage >&2; exit 1 ;;
    esac
done

if [[ -z "$DOMAIN" && -z "$REGISTRY" && -z "$TAG" && -z "$OPS_EMAIL" && -z "$PRIVATE_REGISTRY" ]]; then
    usage >&2
    exit 1
fi

DOMAIN="$DOMAIN" REGISTRY="$REGISTRY" TAG="$TAG" OPS_EMAIL="$OPS_EMAIL" PRIVATE_REGISTRY="$PRIVATE_REGISTRY" python3 - <<'PY'
import os
import re
from pathlib import Path

domain = os.environ["DOMAIN"].strip()
registry = os.environ["REGISTRY"].strip().rstrip("/")
tag = os.environ["TAG"].strip()
ops_email = os.environ["OPS_EMAIL"].strip()
private_reg = os.environ["PRIVATE_REGISTRY"].strip().lower()

updated = []

def update_file(path_str: str, transform):
    path = Path(path_str)
    old = path.read_text(encoding="utf-8")
    new = transform(old)
    if new != old:
        path.write_text(new, encoding="utf-8")
        updated.append(path_str)

if domain:
    domain = re.sub(r"^https?://", "", domain).rstrip("/")
    update_file(
        "k8s/overlays/ovh-mks/patches/ingress-patch.yaml",
        lambda s: re.sub(r"(?m)^(\s*- )[^\s:]+$", rf"\1{domain}", re.sub(r"(?m)^(\s*- host: )\S+$", rf"\1{domain}", s)),
    )
    update_file(
        "k8s/overlays/ovh-mks/patches/configmap-patch.yaml",
        lambda s: re.sub(r'(?m)^(\s*APP_URL: )"[^"]+"$', rf'\1"https://{domain}"', s),
    )
    update_file(
        "k8s/website/ingress.yaml",
        lambda s: re.sub(r"(?m)^(\s*- )[^\s:]+$", rf"\1{domain}", re.sub(r"(?m)^(\s*- host: )\S+$", rf"\1{domain}", s)),
    )
    update_file(
        "k8s/website/configmap.yaml",
        lambda s: re.sub(r'(?m)^(\s*"trialUrl": )"[^"]+"(,?)$', rf'\1"https://{domain}/trial/"\2', s),
    )

if registry or tag:
    def patch_kustomization_images(s: str) -> str:
        if registry:
            s = re.sub(
                r"(?m)^(\s*newName: )\S+-php$",
                rf"\1{registry}/av-rental-signals-php",
                s,
            )
            s = re.sub(
                r"(?m)^(\s*newName: )\S+-web$",
                rf"\1{registry}/av-rental-signals-web",
                s,
            )
        if tag:
            s = re.sub(r"(?m)^(\s*newTag: )\S+$", rf"\1{tag}", s)
        return s

    update_file("k8s/overlays/ovh-mks/kustomization.yaml", patch_kustomization_images)

    def patch_website_image(s: str) -> str:
        if registry and tag:
            return re.sub(
                r"(?m)^(\s*image: )\S+/av-rental-website:\S+$",
                rf"\1{registry}/av-rental-website:{tag}",
                s,
            )
        if registry:
            return re.sub(
                r"(?m)^(\s*image: )\S+/av-rental-website:(\S+)$",
                rf"\1{registry}/av-rental-website:\2",
                s,
            )
        if tag:
            return re.sub(
                r"(?m)^(\s*image: \S+/av-rental-website:)\S+$",
                rf"\1{tag}",
                s,
            )
        return s

    update_file("k8s/website/deployment.yaml", patch_website_image)

if private_reg in ("true", "false"):
    def patch_private_registry(s: str) -> str:
        block_uncommented = """  - target:
      kind: ServiceAccount
      name: signals-app
    patch: |-
      - op: add
        path: /imagePullSecrets
        value:
          - name: registry-credentials"""
        block_commented = "\n".join(f"# {line}" for line in block_uncommented.splitlines())
        if private_reg == "true":
            if block_uncommented in s:
                return s
            if block_commented in s:
                return s.replace(block_commented, block_uncommented)
            return s.replace("patches:\n", f"patches:\n{block_uncommented}\n", 1)
        if block_uncommented in s:
            return s.replace(block_uncommented, block_commented)
        return s

    update_file("k8s/overlays/ovh-mks/kustomization.yaml", patch_private_registry)

if ops_email:
    update_file(
        "k8s/platform/cert-manager-issuers.yaml",
        lambda s: re.sub(r"(?m)^(\s*email: )\S+$", rf"\1{ops_email}", s),
    )

if updated:
    print("Updated files:")
    for item in updated:
        print(f"  - {item}")
else:
    print("No changes needed (values already matched).")
PY

if command -v kubectl >/dev/null 2>&1; then
    echo "Validating rendered Kustomize overlay (k8s/overlays/ovh-mks)..."
    kubectl kustomize k8s/overlays/ovh-mks >/dev/null
    echo "PASS: k8s/overlays/ovh-mks renders cleanly."
fi
