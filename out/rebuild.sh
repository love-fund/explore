#!/bin/bash
# One command to regenerate all generated artifacts after a box wipe.
cd "$(dirname "$0")"
HARNESS="$(cd .. && pwd)"
export PYTHONPATH="$HARNESS"
# 1. ensure base data exists (mechanisms, hybrids, top5)
[ -f ../data/mechanisms.json ] || { echo "FATAL: mechanisms.json missing"; exit 1; }
[ -f ../data/top5_paths.json ] || python3 ../scan2.py
# 2. generate descriptions + page
python3 gen_desc.py
python3 build_paths_html.py
echo "rebuilt paths.html"
