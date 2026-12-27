#!/usr/bin/env bash
# Idempotently seed the Gear Item Type and Gear Brand Template reference catalog.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

SITE_NAME="${SITE_NAME:-avrental.localhost}"
docker compose exec -T backend bench --site "$SITE_NAME" execute av_rental.api.seed_reference_catalog
