#!/usr/bin/env bash
# Bundle the engine into the plugin and package it as teif-checker.plugin.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
rm -rf "$root/plugin/engine"
mkdir -p "$root/plugin/engine"
cp -r "$root/src/teif_checker" "$root/plugin/engine/teif_checker"
find "$root/plugin/engine" -name "__pycache__" -type d -prune -exec rm -rf {} +
out="${1:-$root/teif-checker.plugin}"
rm -f "$out"
(cd "$root/plugin" && zip -qr "$out" . -x "*.DS_Store")
echo "built $out"
