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

The live run prints the mode (`LIVE`), the credit count per call, and
the verdict totals. Never show the key on screen — `.env` is gitignored
and the program never prints it.

## What the shipped demo video shows

`demo/pulse-scout-demo.mp4` (if present) is a terminal walkthrough
rendered from a real `--mock` run of this exact code — every line on
screen is actual program output. The brief it produces is stamped
SAMPLE because it runs on the bundled sample payloads; the live run
with a key produces a real brief with the same layout.
