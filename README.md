# Pulse Scout — a new-listings scout on CoinMarketCap data

An AI-agent-style scout for the **Build with CMC: API Hackathon, Round 2**
(**AI Agents and Automation** track). It watches CoinMarketCap's
new-listings feed, screens each newly listed coin on early momentum and
market structure, and writes a short daily brief — HOT / WATCH / SKIP —
with a reason for every call.

**Paper-only:** it reads market data and writes a brief. No wallet, no
signing, no transactions, no trades. Verdicts are research flags, not
trade signals.

## What it does

1. Fetches the newest coins listed on CoinMarketCap
   (`/v1/cryptocurrency/listings/new`).
2. Scores each coin on 24h volume, market cap, volume-vs-market-cap
   turnover, 24h/7d momentum, supply structure (circulating vs max
   supply — dilution risk) and age since listing.
3. Enriches with market context (`/v1/global-metrics/quotes/latest`)
   and a trending boost (`/v1/cryptocurrency/trending/latest`):
   a new listing that is also trending scores higher.
4. Writes a brief: HOT / WATCH / SKIP with a reason for every call and
   a link to the coin's CoinMarketCap page.

## Quick start

```bash
# Python 3.11+, no dependencies (stdlib only)
cd src
python3 -m pulse.run --mock --out ../examples/brief-sample.md   # no key, no network
python3 -m unittest discover -s ../tests -v                     # 19 tests, no network
```

Live run (needs a key — free Basic plan, no card):

```bash
cp .env.example .env   # then put your key in .env as CMC_API_KEY
python3 -m pulse.run --limit 20 --out ../examples/brief-$(date +%F).md
```

A live run makes 3 calls: `listings/new`, `trending/latest`,
`global-metrics/quotes/latest` (a couple of credits on the free plan).

## Configuration

Thresholds live in `config/rules.json` (volume floors, market-cap tiers,
score cut-offs, dilution limits). Edit the file, no code changes needed.

## How the CoinMarketCap API is used

| Endpoint | What it feeds |
|---|---|
| `GET /v1/cryptocurrency/listings/new` | The discovery feed: the core input. Date added, price, market cap, 24h volume, 24h/7d/30d changes, supplies. Every number in the brief traces to it. |
| `GET /v1/global-metrics/quotes/latest` | Market context in the brief header: total market cap, 24h volume, BTC dominance. |
| `GET /v1/cryptocurrency/trending/latest` | Enrichment: a new listing that is also trending gets +10 and can be promoted WATCH → HOT. |
| `GET /v2/cryptocurrency/quotes/latest` | Implemented in the client for per-coin detail (price, changes, supplies by id); the current screener gets everything it needs from `listings/new`, so this is used when enriching a single coin. |

Auth: header `X-CMC_PRO_API_KEY`, base `https://pro-api.coinmarketcap.com`.
The client also supports the sandbox base (`--sandbox`) for
request-shape checks without spending credits.

Example of a real API call (live run 9 Dec 2026, 20 coins screened —
see `examples/brief-2026-12-09-live.md`):

```
GET /v1/cryptocurrency/listings/latest?limit=20&sort=date_added&sort_dir=desc
X-CMC_PRO_API_KEY: <your key>
→ 200, data[0].symbol = "NODAL", 1 credit used
```

(The live feed uses `listings/latest` sorted by `date_added` — see
"Got in the way" below for why.)

## What the API made possible — and where it got in the way

**Made possible:** one feed (`listings/new`) carries everything a
new-listing screener needs — age, price, volume, market cap and
supplies in a single call — so a full run costs only a couple of
credits. The `date_added` + `sort=date_added` parameters make the
"what is new" question trivial to ask.

**Got in the way:**
- The free Basic plan returns **403 for
  `/v1/cryptocurrency/listings/new` and
  `/v1/cryptocurrency/trending/latest`** ("Your API Key subscription
  plan doesn't support this endpoint", verified live 9 Dec 2026).
  The client falls back to `/v1/cryptocurrency/listings/latest`
  sorted by `date_added` desc for the same newest-first feed, and
  skips trending enrichment when that endpoint is blocked — the scout
  runs fully on the free plan, minus the trending boost.
- There is no single "new listings with full quotes" call: per-coin
  detail needs a second call to `quotes/latest` by id, which costs
  extra credits for every coin screened.
- The sandbox (`sandbox-api.coinmarketcap.com`) was unreachable from
  our build network (connection dropped), so request shapes had to be
  verified against the documented schema + the mock payloads in
  `src/pulse/mock_data.py` instead of a live sandbox round-trip.
- `listings/new` returns no holder or liquidity-depth data, so the
  screener cannot check concentration risk the way an on-chain screener
  can — the brief says so explicitly where it matters.

## Project layout

```
config/rules.json          scoring thresholds
src/pulse/client.py        CMC API client (Pro + sandbox)
src/pulse/screen.py        parse + score + trending boost
src/pulse/brief.py         Markdown brief renderer
src/pulse/mock_data.py     bundled sample payloads (--mock mode)
src/pulse/run.py           CLI entry point
tests/                     19 unit tests, no network
examples/brief-2026-12-09.md   sample brief (mock run, stamped SAMPLE)
examples/brief-2026-12-09-live.md   LIVE brief (20 real coins, 2 HOT / 18 SKIP, 9 Dec 2026)
examples/api-response-listings-new.json   sample raw response
demo/                      demo script + how to record it
```

## License

MIT. Scores and verdicts are computed by this project, not by
CoinMarketCap. Data: CoinMarketCap API.
