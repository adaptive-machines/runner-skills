#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
OUT_DIR="${1:-$ROOT_DIR/dist}"

rm -rf "$OUT_DIR"
mkdir -p "$OUT_DIR"

cd "$ROOT_DIR/skills"
for dir in runner-*/; do
  name="${dir%/}"
  if [ ! -f "$name/SKILL.md" ]; then
    echo "Missing SKILL.md in skills/$name" >&2
    exit 1
  fi
  zip -rq "$OUT_DIR/$name.skill" "$name" -x "*.DS_Store"
  echo "Packaged $OUT_DIR/$name.skill"
done
