#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Running full domain, feature, metadata & security test suite"
./scripts/verify-domain.sh

echo "==> Auditing interface translations (FR / ES / DE)"
python3 scripts/sync-translations.py --audit

echo "==> Checking Python syntax (py_compile)"
python3 -m py_compile $(find apps/av_rental scripts -name '*.py')

echo "==> Checking shell script syntax (bash -n)"
for script in scripts/*.sh; do
  bash -n "$script"
done

echo "==> Verifying zero SVG product photo placeholders"
if find apps/av_rental/av_rental/public/images/products -name '*.svg' 2>/dev/null | grep -q .; then
  echo "ERROR: Forbidden SVG product photos detected" >&2
  exit 1
fi

echo "==> All automated safety & security checks passed"
