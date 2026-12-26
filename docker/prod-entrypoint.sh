#!/bin/sh
set -eu

app_path=/var/www/signals
marker="$app_path/public/do-not-use-as-application"

if [ -f "$marker" ] || [ ! -f "$app_path/artisan" ]; then
    echo "Signals source is unavailable. Refusing to start a placeholder container." >&2
    echo "Restore official framework-core source before building; see README.md and SPIKE.md." >&2
    exit 1
fi

# Ensure writable Laravel runtime directories exist on emptyDir mounts.
mkdir -p \
    "$app_path/storage/app/public" \
    "$app_path/storage/framework/cache/data" \
    "$app_path/storage/framework/sessions" \
    "$app_path/storage/framework/views" \
    "$app_path/storage/logs"

cd "$app_path"

primary_cmd="${1:-}"
app_role="${APP_ROLE:-}"

if [ "${SKIP_ARTISAN_CACHE:-0}" != "1" ] && { [ "$app_role" = "web" ] || [ "$primary_cmd" = "php-fpm" ]; }; then
    php artisan config:cache
    php artisan route:cache
    php artisan view:cache
fi

exec "$@"
