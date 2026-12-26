# Production multi-stage, multi-target Dockerfile for Signals on OVH MKS.
# Targets:
#   - php : PHP 8.4-FPM runtime (also used for worker, scheduler, bootstrap, and reset jobs)
#   - web : Unprivileged Nginx serving Signals public assets and the /trial/ landing portal
#
# Preserves the repository fail-fast rule: builds stop immediately when
# official upstream source is absent from framework-core/.

FROM alpine:3.21 AS source-guard
WORKDIR /src
COPY framework-core/ /src/
RUN if [ -f /src/public/do-not-use-as-application ] || [ ! -f /src/artisan ]; then \
        echo "ERROR: Signals source is missing in framework-core/." >&2; \
        echo "Refusing to build a placeholder production image. See README.md and SPIKE.md." >&2; \
        exit 1; \
    fi

FROM php:8.4-cli-bookworm AS composer-deps
RUN apt-get update && apt-get install -y --no-install-recommends \
        git unzip libpq-dev libicu-dev libzip-dev \
    && docker-php-ext-install bcmath intl pdo_pgsql pcntl zip \
    && pecl install redis \
    && docker-php-ext-enable redis \
    && rm -rf /var/lib/apt/lists/* /tmp/pear
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer
WORKDIR /var/www/signals
COPY --from=source-guard /src /var/www/signals
RUN composer install \
        --no-dev \
        --no-interaction \
        --prefer-dist \
        --optimize-autoloader \
        --no-scripts

FROM node:22-bookworm-slim AS frontend-assets
WORKDIR /var/www/signals
COPY --from=composer-deps /var/www/signals /var/www/signals
RUN if [ -f package-lock.json ]; then \
        npm ci && npm run build; \
    elif [ -f package.json ]; then \
        npm install && npm run build; \
    else \
        echo "No package.json found; skipping frontend asset build."; \
    fi

FROM php:8.4-fpm-bookworm AS php
RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq-dev libicu-dev libzip-dev librsvg2-bin postgresql-client \
    && docker-php-ext-install bcmath intl opcache pdo_pgsql pcntl zip \
    && pecl install redis \
    && docker-php-ext-enable redis \
    && rm -rf /var/lib/apt/lists/* /tmp/pear

RUN groupadd --gid 1000 signals \
    && useradd --uid 1000 --gid 1000 --create-home --shell /bin/sh signals

COPY docker/php/prod.ini /usr/local/etc/php/conf.d/99-signals-prod.ini
COPY docker/nginx/php-fpm-www.conf /usr/local/etc/php-fpm.d/zz-signals-www.conf
COPY --chmod=755 docker/prod-entrypoint.sh /usr/local/bin/prod-entrypoint.sh
COPY --chmod=755 scripts/trial/ /usr/local/bin/trial/

WORKDIR /var/www/signals
COPY --from=frontend-assets --chown=1000:1000 /var/www/signals /var/www/signals

USER 1000:1000
EXPOSE 9000

ENTRYPOINT ["/usr/local/bin/prod-entrypoint.sh"]
CMD ["php-fpm", "-F"]

FROM nginxinc/nginx-unprivileged:1.27-alpine AS web
COPY docker/nginx/security-headers.conf /etc/nginx/snippets/security-headers.conf
COPY docker/nginx/default.conf /etc/nginx/conf.d/default.conf
COPY docker/landing/ /usr/share/nginx/trial/
COPY --from=frontend-assets --chown=101:101 /var/www/signals/public /var/www/signals/public

USER 101:101
EXPOSE 8080
