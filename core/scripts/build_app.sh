#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

python3 -m PyInstaller TensorForge.spec --clean --noconfirm

echo "Built: dist/TensorForge.app"
