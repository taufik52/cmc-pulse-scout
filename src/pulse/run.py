"""CLI entry point: screen newly listed coins, write the brief.

Usage:
    cd src
    python3 -m pulse.run --limit 20 --out ../examples/brief-$(date +%F).md

Live mode needs CMC_API_KEY (free Basic plan, or the Startup tier
granted to hackathon participants after DoraHacks registration):

    cp .env.example .env   # then put your key in .env
    python3 -m pulse.run --limit 20 --out ../examples/brief-$(date +%F).md

Mock mode (no key, no network) verifies the screener end to end on
bundled sample payloads. The brief is stamped SAMPLE:

    python3 -m pulse.run --mock --out ../examples/brief-sample.md

Paper-only: reads data, writes a Markdown brief, nothing else.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pulse.brief import render_brief  # noqa: E402
from pulse.client import Client, CMCError  # noqa: E402
from pulse.mock_data import (  # noqa: E402
    GLOBAL_METRICS_SAMPLE,
    LISTINGS_NEW_SAMPLE,
    TRENDING_SAMPLE,
)
from pulse.screen import apply_trending, parse_listing, score_listing  # noqa: E402


def load_rules() -> dict:
    path = Path(__file__).resolve().parent.parent.parent / "config" / "rules.json"
    return json.loads(path.read_text())


def load_dotenv() -> None:
    env_path = Path(__file__).resolve().parent.parent.parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def screen_entries(raw_entries: list[dict], rules: dict,
                   trending_ids: set | None = None) -> list[dict]:
    items = []
    for raw in raw_entries:
        coin = parse_listing(raw)
        result = score_listing(coin, rules)
        result["coin_id"] = coin["id"]
        if trending_ids:
            result = apply_trending(result, trending_ids)
        items.append({"coin": coin, "result": result})
    return items


def run_mock(rules: dict, limit: int) -> tuple[list[dict], dict]:
    entries = LISTINGS_NEW_SAMPLE["data"][:limit]
    trending_ids = {t["id"] for t in TRENDING_SAMPLE["data"]}
    items = screen_entries(entries, rules, trending_ids)
    return items, GLOBAL_METRICS_SAMPLE["data"]


def run_live(client: Client, rules: dict, limit: int,
             enrich: bool) -> tuple[list[dict], dict | None]:
    data = client.listings_new(limit=limit)
    entries = data.get("data", [])
    print(f"listings/new: {len(entries)} coins "
          f"(credits used: {data.get('status', {}).get('credit_count')})")

    trending_ids: set = set()
    if enrich:
        try:
            t = client.trending(limit=10)
            trending_ids = {c["id"] for c in t.get("data", [])}
            print(f"trending: {len(trending_ids)} coins")
        except CMCError as e:
            print(f"trending failed (continuing without it): {e}",
                  file=sys.stderr)

    context = None
    try:
        gm = client.global_metrics()
        context = gm.get("data")
    except CMCError as e:
        print(f"global-metrics failed (continuing without it): {e}",
              file=sys.stderr)

    return screen_entries(entries, rules, trending_ids), context


def main() -> int:
    parser = argparse.ArgumentParser(description="Pulse Scout — new listings on CoinMarketCap")
    parser.add_argument("--limit", type=int, default=20,
                        help="new listings to screen (default 20)")
    parser.add_argument("--out", type=str, default=None,
                        help="brief output path")
    parser.add_argument("--mock", action="store_true",
                        help="run on bundled sample payloads (no key, no network)")
    parser.add_argument("--no-enrich", action="store_true",
                        help="skip the trending enrichment call")
    parser.add_argument("--sandbox", action="store_true",
                        help="use the CMC sandbox base (sample data, needs any key)")
    args = parser.parse_args()

    load_dotenv()
    rules = load_rules()

    if args.mock:
        print("mode: MOCK (bundled sample payloads — NOT live data)")
        items, context = run_mock(rules, args.limit)
        mock = True
    else:
        api_key = os.environ.get("CMC_API_KEY") or None
        if not api_key:
            print("ERROR: no CMC_API_KEY found.", file=sys.stderr)
            print("Get a free key at https://coinmarketcap.com/api/ "
                  "(Basic plan, no card), put it in .env as CMC_API_KEY, "
                  "or run with --mock to verify the screener on sample data.",
                  file=sys.stderr)
            return 2
        base = None
        if args.sandbox:
            from pulse.client import SANDBOX_BASE
            base = SANDBOX_BASE
        client = Client(api_key=api_key, base=base) if base else Client(api_key=api_key)
        print(f"mode: LIVE (CoinMarketCap {'sandbox' if args.sandbox else 'Pro API'})")
        try:
            items, context = run_live(client, rules, args.limit,
                                      enrich=not args.no_enrich)
        except CMCError as e:
            print(f"CoinMarketCap request failed: {e}", file=sys.stderr)
            if e.status == 401:
                print("Check that CMC_API_KEY is valid and active.",
                      file=sys.stderr)
            return 1
        mock = False

    brief = render_brief(items, context, mock=mock)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(brief)
        print(f"brief written: {out} ({len(brief)} chars)")
    else:
        print(brief)

    counts = {"HOT": 0, "WATCH": 0, "SKIP": 0}
    for item in items:
        counts[item["result"]["verdict"]] += 1
    print(f"total {len(items)} coins: {counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
