#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

python -m PyInstaller EinsteinAnalyzer.spec --clean --noconfirm

echo "Built: dist/Einstein Analyzer.app"
