# Standalone static distribution website container (separate from Signals).
# Safe to build and deploy immediately before upstream framework-core is released.
FROM nginxinc/nginx-unprivileged:1.27-alpine

COPY docker/nginx/security-headers.conf /etc/nginx/snippets/security-headers.conf
COPY docker/nginx/distribution.conf /etc/nginx/conf.d/default.conf
COPY website/ /usr/share/nginx/html/

USER 101:101
EXPOSE 8080
