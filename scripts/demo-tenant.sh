#!/usr/bin/env bash
# Create a fresh local demo tenant. Never drop, overwrite or reuse an existing site.
set -euo pipefail
cd "$(dirname "$0")/.."
site="${1:-}"
mode="${2:-}"
if [[ ! "$site" =~ ^demo-[a-z0-9][a-z0-9-]{0,40}\.localhost$ || ! "$mode" =~ ^(empty|seed)$ || $# != 2 ]]; then
  echo "Usage: scripts/demo-tenant.sh demo-<unique-name>.localhost empty|seed" >&2
  exit 2
fi
: "${DB_PASSWORD:?Set the local database root password}"
: "${ADMIN_PASSWORD:?Set the administrator password for the new demo site}"
bench_command() {
  docker compose exec -T backend bench "$@"
}
# bench new-site fails if the name exists. Do not pass --force.
bench_command new-site "$site" --mariadb-user-host-login-scope='%' --db-root-password "$DB_PASSWORD" \
  --admin-password "$ADMIN_PASSWORD" --install-app erpnext
bench_command --site "$site" install-app av_rental
bench_command --site "$site" migrate
if [[ "$mode" == seed ]]; then
  bench_command --site "$site" execute av_rental.demo.run
fi
echo "Created $site ($mode). Existing tenants and routing were left in place."
