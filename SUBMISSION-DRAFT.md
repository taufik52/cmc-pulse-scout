# DoraHacks submission draft — Pulse Scout

**STATUS: DRAFT — do NOT submit yet.** DoraHacks submission + the X post
need Cipoz (account + form + phone). Fill in the bracketed fields,
review, then submit before **10 Dec 2026 06:59 WIB** (9 Dec 23:59 UTC).

## Form fields

- **Project title:** Pulse Scout — a new-listings scout on CoinMarketCap data
- **Track:** AI Agents and Automation
- **Tagline:** An agent-style scout that watches CoinMarketCap's new
  listings, scores each coin on early momentum and market structure,
  and writes a short HOT / WATCH / SKIP brief — paper-only, no trades.
- **GitHub repository (public):** https://github.com/taufik52/cmc-pulse-scout
- **Demo video:** [UPLOAD demo/pulse-scout-demo.mp4 to YouTube, paste link here]
  (38 s terminal walkthrough rendered from a real `--mock` run; the
  brief it produces is stamped SAMPLE — see demo/DEMO-SCRIPT.md)
- **X/Twitter post:** [Cipoz posts from his phone with the DoraHacks
  submission link + demo video link + #BuildwithCMC, then pastes the
  post URL into the form]

## Description (paste into the form)

Pulse Scout is a research agent for newly listed coins. Every day it
pulls CoinMarketCap's new-listings feed, scores each coin on 24h volume,
market cap, volume-vs-market-cap turnover, 24h/7d momentum, supply
structure (circulating vs max supply — dilution risk) and age since
listing, enriches with market context and the trending list, and writes
a short Markdown brief: HOT / WATCH / SKIP, with a reason for every
call and a link to the coin's CoinMarketCap page.

It is paper-only: it reads market data and writes a brief. No wallet,
no signing, no transactions, no trades. Verdicts are research flags,
not trade signals.

Built with Python 3.11+, standard library only — no dependencies, runs
anywhere. Thresholds live in `config/rules.json`, so the scoring can be
tuned without touching code. A `--mock` mode runs the whole pipeline on
bundled sample payloads (no key, no network) so the screener can be
verified without spending API credits; the brief it produces is stamped
SAMPLE. 19 unit tests, all passing, no network.

## CMC API endpoints used (name them explicitly)

1. `GET /v1/cryptocurrency/listings/new` — the discovery feed and core
   input: date added, price, market cap, 24h volume, 24h/7d/30d
   changes, circulating / total / max supply.
2. `GET /v1/global-metrics/quotes/latest` — market context in the
   brief header: total market cap, 24h volume, BTC dominance.
3. `GET /v1/cryptocurrency/trending/latest` — enrichment: a new listing
   that is also trending gets +10 and can be promoted WATCH → HOT.
4. `GET /v2/cryptocurrency/quotes/latest` — implemented in the client
   for per-coin detail by id (used when enriching a single coin).

Auth: `X-CMC_PRO_API_KEY` header, base
`https://pro-api.coinmarketcap.com`. A live run makes 3 calls and costs
a couple of credits on the free Basic plan. Visible evidence of a real
API call: the code in `src/pulse/client.py`, the sample raw response in
`examples/api-response-listings-new.json`, and the demo video showing
the run. A live run with a key is still pending (see Gates below) —
the mock run uses the exact same code path with bundled sample payloads.

## What the API made possible — and where it got in the way

Made possible: one feed (`listings/new`) carries everything a
new-listing screener needs in a single call, so a full run costs only a
couple of credits; `date_added` + `sort=date_added` make "what is new"
trivial to ask.

Got in the way: no single "new listings with full quotes" call —
per-coin detail needs a second `quotes/latest` call by id; the sandbox
was unreachable from the build network (connection dropped), so request
shapes were verified against the documented schema + mock payloads;
`listings/new` carries no holder or liquidity-depth data, so
concentration risk cannot be checked the way an on-chain screener can.

## Gates — what is still missing before submit

- [ ] **CMC API key (live evidence):** no key exists yet. Cipoz creates
  a free account at https://coinmarketcap.com/api/ (Basic, no card),
  puts the key in `.env` as `CMC_API_KEY`, runs
  `python3 -m pulse.run --limit 20 --out examples/brief-$(date +%F).md`,
  and replaces the SAMPLE brief with the live one. Then registers on
  DoraHacks with the same email to get the Startup-tier upgrade.
- [ ] **Demo video upload:** upload `demo/pulse-scout-demo.mp4` to
  YouTube (or re-record the live run once the key exists — better) and
  paste the link above.
- [ ] **X post:** from Cipoz's phone — DoraHacks submission link +
  demo video link + #BuildwithCMC; paste the post URL into the form.
- [ ] **Submit on DoraHacks** before 10 Dec 2026 06:59 WIB.
