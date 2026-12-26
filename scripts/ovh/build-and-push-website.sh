#!/usr/bin/env bash
# Build and push the standalone distribution website image (linux/amd64) for OVH MKS.
# Does not depend on upstream framework-core/.
set -euo pipefail
cd "$(dirname "$0")/../.."

: "${REGISTRY:?Set REGISTRY (for example ghcr.io/<org> or <ovh-harbor-host>/<project>)}"
TAG="${TAG:-v0.1.0}"
PLATFORM="${PLATFORM:-linux/amd64}"
IMAGE="${REGISTRY}/av-rental-website:${TAG}"

echo "Building and pushing ${IMAGE} (${PLATFORM})..."
docker buildx build \
    --platform "$PLATFORM" \
    --file docker/distribution.Dockerfile \
    --tag "$IMAGE" \
    --push \
    .

echo "Done: ${IMAGE}"
echo "Update k8s/website/deployment.yaml (or run ./scripts/ovh/configure.sh --registry ${REGISTRY} --tag ${TAG})."
