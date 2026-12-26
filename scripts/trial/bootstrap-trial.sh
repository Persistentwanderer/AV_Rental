#!/bin/sh
# Idempotent initial bootstrap for the Signals public free-trial sandbox.
set -eu

app_path=/var/www/signals
script_dir="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

if [ ! -f "$app_path/artisan" ]; then
    echo "ERROR: Signals source is missing ($app_path/artisan not found)." >&2
    exit 1
fi

: "${DB_HOST:?DB_HOST is required}"
: "${DB_PORT:=5432}"
: "${DB_DATABASE:?DB_DATABASE is required}"
: "${DB_USERNAME:?DB_USERNAME is required}"
: "${DB_PASSWORD:?DB_PASSWORD is required}"
: "${REDIS_HOST:=redis}"
: "${REDIS_PORT:=6379}"
: "${APP_URL:?APP_URL is required}"
: "${FILESYSTEM_DISK:=local}"
: "${ADMIN_NAME:?ADMIN_NAME is required}"
: "${ADMIN_EMAIL:?ADMIN_EMAIL is required}"
: "${ADMIN_PASSWORD:?ADMIN_PASSWORD is required}"
: "${TRIAL_COMPANY_NAME:=AV Rental Trial Desk}"
: "${TRIAL_COMPANY_EMAIL:=trial-desk@example.invalid}"
: "${TRIAL_WAREHOUSE_NAME:=Main Warehouse}"
: "${TRIAL_USE_UPSTREAM_DEMO:=true}"

cd "$app_path"

echo "Ensuring required PostgreSQL extensions (btree_gist, pg_trgm)..."
PGPASSWORD="$DB_PASSWORD" psql \
    -h "$DB_HOST" \
    -p "$DB_PORT" \
    -U "$DB_USERNAME" \
    -d "$DB_DATABASE" \
    -v ON_ERROR_STOP=1 \
    -c "CREATE EXTENSION IF NOT EXISTS btree_gist; CREATE EXTENSION IF NOT EXISTS pg_trgm;"

if php artisan migrate:status >/dev/null 2>&1; then
    echo "Existing schema detected; running pending migrations..."
    php artisan migrate --force
else
    echo "Running initial Signals installation..."
    php artisan signals:install --no-interaction \
        --db-host="$DB_HOST" \
        --db-port="$DB_PORT" \
        --db-database="$DB_DATABASE" \
        --db-username="$DB_USERNAME" \
        --db-password="$DB_PASSWORD" \
        --cache-driver=redis \
        --redis-host="$REDIS_HOST" \
        --redis-port="$REDIS_PORT" \
        --storage-driver="$FILESYSTEM_DISK" \
        --broadcast-driver=log \
        --app-url="$APP_URL"
fi

echo "Running Signals initial setup..."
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

php artisan signals:status
echo "Bootstrap complete."
