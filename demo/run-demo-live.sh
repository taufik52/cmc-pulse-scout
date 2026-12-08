#!/usr/bin/env bash
# Demo script for Pulse Scout — LIVE run (real CoinMarketCap data).
# Runs the full pipeline against the live API via the connector
# (key in Secure Vault, never printed) and shows the brief it writes.
# Record this with any screen recorder for the submission video.
set -e
cd "$(dirname "$0")/../src"
echo "=== Pulse Scout — live demo ==="
echo
echo "$ python3 -m unittest discover -s ../tests 2>&1 | tail -3"
python3 -m unittest discover -s ../tests 2>&1 | tail -3
echo
echo "$ python3 pulse_live_run.py --limit 20"
python3 /home/hatch/workspace/custom-connectors/custom.coinmarketcap/bin/pulse_live_run.py --limit 20
echo
echo "=== live brief (first 24 lines) ==="
head -24 ../examples/brief-2026-12-09-live.md
