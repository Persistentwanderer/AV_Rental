#!/usr/bin/env bash
# Idempotently seed the international rental-house directory.
# Optional: COUNTRIES="Ireland,France" LIMIT=20 INCLUDE_INACTIVE=0
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi

SITE_NAME="${SITE_NAME:-avrental.localhost}"
COUNTRIES="${COUNTRIES:-}"
LIMIT="${LIMIT:-}"
INCLUDE_INACTIVE="${INCLUDE_INACTIVE:-1}"

args=("countries=${COUNTRIES}" "include_inactive=${INCLUDE_INACTIVE}")
if [[ -n "$LIMIT" ]]; then
  args+=("limit=${LIMIT}")
fi

docker compose exec -T backend bench --site "$SITE_NAME" execute av_rental.rental_houses.seed_rental_house_directory --kwargs "$(python3 - <<PY
import json, os
payload = {"include_inactive": int(os.environ.get("INCLUDE_INACTIVE", "1"))}
countries = os.environ.get("COUNTRIES", "").strip()
limit = os.environ.get("LIMIT", "").strip()
if countries:
    payload["countries"] = countries
if limit:
    payload["limit"] = int(limit)
print(json.dumps(payload))
PY
)"
