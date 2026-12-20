#!/usr/bin/env bash
# Логирует деплой staging в ai/memory/deploys/YYYY-MM-DD.md
set -e
cd "$(dirname "$0")/.."
f="ai/memory/deploys/$(date +%F).md"
mkdir -p "$(dirname "$f")"
[ -f "$f" ] || echo "# Деплои $(date +%F)" > "$f"
echo "- $(date +%H:%M) $1 $2" >> "$f"
