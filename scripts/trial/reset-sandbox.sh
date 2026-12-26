#!/bin/sh
# Scheduled auto-reset script for the Signals public free-trial sandbox.
# Guarded by TRIAL_SANDBOX_MODE=true and APP_ENV=trial to prevent accidental wipes.
set -eu

app_path=/var/www/signals
script_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

if [ "${TRIAL_SANDBOX_MODE:-false}" != "true" ] || [ "${APP_ENV:-}" != "trial" ]; then
    echo "ERROR: Refusing to reset database unless TRIAL_SANDBOX_MODE=true and APP_ENV=trial." >&2
    exit 1
fi

if [ ! -f "$app_path/artisan" ]; then
    echo "ERROR: Signals source is missing ($app_path/artisan not found)." >&2
    exit 1
fi

: "${DB_HOST:?DB_HOST is required}"
: "${DB_PORT:=5432}"
: "${DB_DATABASE:?DB_DATABASE is required}"
: "${DB_USERNAME:?DB_USERNAME is required}"
: "${DB_PASSWORD:?DB_PASSWORD is required}"
: "${ADMIN_NAME:?ADMIN_NAME is required}"
: "${ADMIN_EMAIL:?ADMIN_EMAIL is required}"
: "${ADMIN_PASSWORD:?ADMIN_PASSWORD is required}"
: "${TRIAL_COMPANY_NAME:=AV Rental Trial Desk}"
: "${TRIAL_COMPANY_EMAIL:=trial-desk@example.invalid}"
: "${TRIAL_WAREHOUSE_NAME:=Main Warehouse}"
: "${TRIAL_USE_UPSTREAM_DEMO:=true}"

cd "$app_path"

entered_maintenance=0
cleanup() {
    exit_code=$?
    if [ "$entered_maintenance" -eq 1 ]; then
        echo "Bringing application out of maintenance mode..."
        php artisan up || true
    fi
    exit "$exit_code"
}
trap cleanup EXIT INT TERM

started_at="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
echo "[$started_at] Entering cluster-wide maintenance mode (Redis store)..."
php artisan down --retry=60 --refresh=30
entered_maintenance=1

echo "Ensuring required PostgreSQL extensions (btree_gist, pg_trgm)..."
PGPASSWORD="$DB_PASSWORD" psql \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USERNAME" \
    -d "$DB_DATABASE" \
    -v ON_ERROR_STOP=1 \
    -c "CREATE EXTENSION IF NOT EXISTS btree_gist; CREATE EXTENSION IF NOT EXISTS pg_trgm;"

echo "Resetting database schema..."
php artisan migrate:fresh --force

echo "Re-seeding Signals trial workspace..."
if [ "$TRIAL_USE_UPSTREAM_DEMO" = "true" ]; then
    php artisan signals:setup --no-interaction --demo --force \
        --company-name="$TRIAL_COMPANY_NAME" \
        --company-email="$TRIAL_COMPANY_EMAIL" \
        --warehouse-name="$TRIAL_WAREHOUSE_NAME" \
        --admin-name="$ADMIN_NAME" \
        --admin-email="$ADMIN_EMAIL" \
        --admin-password="$ADMIN_PASSWORD"
else
    php artisan signals:setup --no-interaction --blank --force \
        --company-name="$TRIAL_COMPANY_NAME" \
        --company-email="$TRIAL_COMPANY_EMAIL" \
        --warehouse-name="$TRIAL_WAREHOUSE_NAME" \
        --admin-name="$ADMIN_NAME" \
        --admin-email="$ADMIN_EMAIL" \
        --admin-password="$ADMIN_PASSWORD"
fi

"$script_dir/provision-demo-user.sh"

echo "Clearing config, view, and queued jobs..."
php artisan config:clear || true
php artisan view:clear || true
php artisan queue:clear --force || true

php artisan up
entered_maintenance=0

# Clear cache after leaving maintenance mode because APP_MAINTENANCE_STORE=redis
# shares the Redis cache store.
echo "Clearing application cache..."
php artisan cache:clear || true

php artisan signals:status
demo_json="false"
if [ "$TRIAL_USE_UPSTREAM_DEMO" = "true" ]; then
    demo_json="true"
fi
finished_at="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
printf '{"event":"trial_sandbox_reset","status":"ok","started_at":"%s","finished_at":"%s","use_upstream_demo":%s}\n' \
    "$started_at" "$finished_at" "$demo_json"
