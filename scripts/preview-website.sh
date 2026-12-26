#!/usr/bin/env bash
# Local preview server for the standalone distribution website or the /trial/ portal.
set -euo pipefail
cd "$(dirname "$0")/.."

TARGET="${1:-website}"
PORT="${2:-8088}"

case "$TARGET" in
    website)
        DIR="website"
        URL="http://127.0.0.1:${PORT}/"
        ;;
    trial)
        DIR="docker/landing"
        URL="http://127.0.0.1:${PORT}/index.html"
        ;;
    *)
        echo "Usage: $0 [website|trial] [port]" >&2
        exit 1
        ;;
esac

echo "Serving ${DIR} at ${URL} (Ctrl+C to stop)..."
exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$DIR"
