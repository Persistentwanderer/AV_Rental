#!/usr/bin/env bash
# Build and push linux/amd64 production Signals images (php + web) for OVH MKS.
set -euo pipefail
cd "$(dirname "$0")/../.."

if [[ -f framework-core/public/do-not-use-as-application || ! -f framework-core/artisan ]]; then
    echo "ERROR: Official Signals source is missing in framework-core/." >&2
    echo "Refusing to build placeholder images. See README.md and SPIKE.md." >&2
    exit 1
fi

: "${REGISTRY:?Set REGISTRY (for example ghcr.io/<org> or <ovh-harbor-host>/<project>)}"
TAG="${TAG:-v0.1.0}"
PLATFORM="${PLATFORM:-linux/amd64}"
PHP_IMAGE="${REGISTRY}/av-rental-signals-php:${TAG}"
WEB_IMAGE="${REGISTRY}/av-rental-signals-web:${TAG}"

echo "Building and pushing ${PHP_IMAGE} (${PLATFORM})..."
docker buildx build \
    --platform "$PLATFORM" \
    --file docker/production.Dockerfile \
    --target php \
    --tag "$PHP_IMAGE" \
    --push \
    .

echo "Building and pushing ${WEB_IMAGE} (${PLATFORM})..."
docker buildx build \
    --platform "$PLATFORM" \
    --file docker/production.Dockerfile \
    --target web \
    --tag "$WEB_IMAGE" \
    --push \
    .

echo "Done:"
echo "  PHP_IMAGE=${PHP_IMAGE}"
echo "  WEB_IMAGE=${WEB_IMAGE}"
echo "Update k8s/overlays/ovh-mks/kustomization.yaml images with tag ${TAG}."
