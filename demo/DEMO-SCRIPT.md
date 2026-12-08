# Demo — how to record the Pulse Scout video (2 minutes)

The submission needs a working demo: a deployed link, or a screen
recording of the project running. This repo has no deployed frontend —
record the terminal run instead.

## Record (on any machine with Python 3.11+)

```bash
git clone https://github.com/taufik52/cmc-pulse-scout.git
cd cmc-pulse-scout
bash demo/run-demo.sh        # tests + mock run + brief preview
```

Record the terminal while it runs (macOS: QuickTime / `Cmd+Shift+5`;
Windows: Xbox Game Bar; Linux: `peek` or OBS). 30–60 seconds is enough:
tests passing, the mock run printing `2 HOT · 1 WATCH · 2 SKIP`, and
the brief on screen.

## Record the LIVE run (needs a CoinMarketCap key)

```bash
cp .env.example .env         # put your CMC_API_KEY in .env
cd src
python3 -m pulse.run --limit 20 --out ../examples/brief-$(date +%F).md
```

Or, with the key in the Secure Vault, run the connector live runner
(`~/workspace/custom-connectors/custom.coinmarketcap/bin/pulse_live_run.py`)
via `demo/run-demo-live.sh`, which captures the whole terminal session;
`demo/render-live-video.py` turns that capture into the video. The
live run prints the mode (`LIVE`), the credit count per call, and
the verdict totals. Never show the key on screen — `.env` is gitignored
and the program never prints it.

## What the shipped demo video shows

`demo/pulse-scout-demo.mp4` (45 s, 1280×720) is a terminal
walkthrough rendered from a real **LIVE** run of this exact code on
9 Dec 2026 (05:46 WIB): 19 unit tests passing, the live run screening
20 newly listed coins from the CoinMarketCap API (2 HOT · 0 WATCH ·
18 SKIP, 1 credit used), and the live brief it wrote. Every line on
screen is actual program output — including the honest `trending
failed (HTTP 403)` line, because the free plan blocks that endpoint
(see README "Got in the way"). Rendered with
`demo/render-live-video.py` from the captured output of
`demo/run-demo-live.sh`; the previous mock-based video was replaced
by this live one. The brief in the video is a real brief, not SAMPLE.
