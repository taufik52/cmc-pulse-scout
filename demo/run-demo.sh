#!/usr/bin/env bash
# Demo script for Pulse Scout — runs the full pipeline in mock mode
# (no key, no network) and shows the brief it writes.
# Record this with any screen recorder for the submission video.
set -e
cd "$(dirname "$0")/../src"
echo "=== Pulse Scout — demo ==="
echo
echo "$ python3 -m unittest discover -s ../tests 2>&1 | tail -3"
python3 -m unittest discover -s ../tests 2>&1 | tail -3
echo
echo "$ python3 -m pulse.run --mock --limit 5 --out ../examples/brief-demo.md"
python3 -m pulse.run --mock --limit 5 --out ../examples/brief-demo.md
echo
echo "=== brief (first 40 lines) ==="
head -40 ../examples/brief-demo.md
