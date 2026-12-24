#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_project.py
python3 scripts/build_maps.py
python3 pipeline/build_dataset.py
python3 scripts/verify_headlines.py
echo "Rebuild complete. Notebooks read from data/processed and charts. Dataset package in data/staging and data/modeled."
