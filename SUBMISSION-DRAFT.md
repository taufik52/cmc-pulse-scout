# DoraHacks submission draft — Pulse Scout

**STATUS: BUILD CREATED, SUBMISSION DRAFT READY — do NOT submit final yet.**
Build publik: https://dorahacks.io/build/53772 (terverifikasi 9 Des 2026 ~06:03 WIB).
Form "Build Submission" terisi sebagai draf (Track: AI Agents and Automation,
teammates: No). Yang kurang: URL postingan X (wajib) + centang Terms of Use
dan Participant Agreement. Submit final ("Submit for Review") sebelum
**10 Dec 2026 06:59 WIB**.

## Form fields

- **Project title:** Pulse Scout — a new-listings scout on CoinMarketCap data
- **Track:** AI Agents and Automation
- **Tagline:** An agent-style scout that watches CoinMarketCap's new
  listings, scores each coin on early momentum and market structure,
  and writes a short HOT / WATCH / SKIP brief — paper-only, no trades.
- **GitHub repository (public):** https://github.com/taufik52/cmc-pulse-scout
- **Demo video:** https://youtu.be/GzYvnoOgWnM (Unlisted, channel "cape dong",
  uploaded 9 Dec 2026; 45 s terminal walkthrough rendered from a real
  LIVE run — every line is actual program output, see demo/DEMO-SCRIPT.md)
- **DoraHacks Build (public):** https://dorahacks.io/build/53772 — "Pulse Scout —
  a new-listings scout on CoinMarketCap data". Registered as capedong6
  (capedong6@gmail.com, GitHub taufik52 Verified, X @DongCape). Contact
  info: Telegram @cipo420, Discord togok66.
- **X/Twitter post:** [post dari browser HP Cipoz — link Build di atas +
  video https://youtu.be/GzYvnoOgWnM + #BuildwithCMC; URL postingan
  ditempel ke form submission]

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
API call: the code in `src/pulse/client.py`, the live brief
`examples/brief-2026-12-09-live.md` (20 real coins screened 9 Dec 2026
05:44 UTC — 2 HOT, 18 SKIP; market context $1,724.91B total cap,
$65.80B 24h volume), and the demo video showing the run. The sample
raw response is in `examples/api-response-listings-new.json`; the live
brief was produced by the exact same code path with live data.

## What the API made possible — and where it got in the way

Made possible: one feed carries everything a new-listing screener
needs in a single call, so a full run costs only a couple of credits
(verified: 1 credit for 20 coins); `date_added` + `sort=date_added`
make "what is new" trivial to ask.

Got in the way (verified live 9 Dec 2026): the free Basic plan
returns **403 for `/v1/cryptocurrency/listings/new` and for
`/v1/cryptocurrency/trending/latest`** ("Your API Key subscription
plan doesn't support this endpoint"). The client now falls back to
`/v1/cryptocurrency/listings/latest` sorted by `date_added` desc for
the same newest-first feed, and runs without trending enrichment when
that endpoint is blocked — so the scout works fully on the free plan,
minus the trending boost. The sandbox host was unreachable from the
build network (connection dropped), so request shapes were verified
against the documented schema + mock payloads. `listings/new` carries
no holder or liquidity-depth data, so concentration risk cannot be
checked the way an on-chain screener can.

## Gates — what is still missing before submit

- [x] **CMC API key (live evidence):** DONE 9 Dec 2026 ~05:45 WIB —
  key connected via Secure Vault; live run screened 20 real coins
  (2 HOT: ZHIPUB 75, TENCENTB 70; 18 SKIP), 1 credit used. Live brief:
  `examples/brief-2026-12-09-live.md`. Cipoz should still register on
  DoraHacks with the same email to get the Startup-tier upgrade.
- [x] **Demo video upload:** DONE 9 Dec 2026 ~05:51 WIB — live demo
  uploaded Unlisted to channel "cape dong": https://youtu.be/GzYvnoOgWnM
  (link sudah ditempel di atas).
- [ ] **X post:** from Cipoz's phone — DoraHacks submission link +
  demo video link + #BuildwithCMC; paste the post URL into the form.
- [ ] **Submit on DoraHacks** before 10 Dec 2026 06:59 WIB.
