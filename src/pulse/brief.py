"""Render a screening run as a daily brief in Markdown.

Ready to paste into Telegram/Discord. Every figure links back to its
source (the coin's CoinMarketCap page). Scores and verdicts are
computed by this project, not by CoinMarketCap.
"""

from __future__ import annotations

from datetime import datetime, timezone

CMC_COIN = "https://coinmarketcap.com/currencies/{slug}/"


def _fmt_usd(value: float) -> str:
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"${value / 1_000:.1f}k"
    return f"${value:,.0f}"


def _fmt_price(value: float) -> str:
    if value >= 1000:
        return f"${value:,.2f}"
    if value >= 1:
        return f"${value:.2f}"
    if value >= 0.01:
        return f"${value:.4f}"
    if value > 0:
        return f"${value:.6f}"
    return "$0"


def _row(item: dict) -> str:
    c = item["coin"]
    age = f"{c['age_days']:.1f}d" if c["age_days"] is not None else "?"
    return (
        f"| {c['name']} ({c['symbol']}) | {item['result']['score']} | "
        f"{_fmt_usd(c['market_cap_usd'])} | {_fmt_usd(c['volume_24h_usd'])} | "
        f"{c['pct_24h']:+.1f}% | {age} | "
        f"[CMC]({CMC_COIN.format(slug=c['slug'])}) |"
    )


def render_brief(items: list[dict], context: dict | None = None,
                 *, mock: bool = False, generated_at=None) -> str:
    now = generated_at or datetime.now(timezone.utc)
    by_verdict = {"HOT": [], "WATCH": [], "SKIP": []}
    for item in items:
        by_verdict[item["result"]["verdict"]].append(item)

    lines = [
        f"# Pulse Scout — new-listings brief ({now.strftime('%Y-%m-%d %H:%M UTC')})",
        "",
    ]
    if mock:
        lines += [
            "**SAMPLE DATA — mock mode.** The numbers below are hand-written "
            "sample values shaped like real CoinMarketCap responses, NOT live "
            "market data. Run with `CMC_API_KEY` set for a real brief.",
            "",
        ]
    lines += [
        f"Screened **{len(items)}** newly listed coins from the CoinMarketCap API. "
        f"**{len(by_verdict['HOT'])} HOT** · **{len(by_verdict['WATCH'])} WATCH** · "
        f"**{len(by_verdict['SKIP'])} SKIP**. Paper-only: no trades, no transactions.",
        "",
    ]
    if context:
        q = (context.get("quote", {}) or {}).get("USD", {}) or {}
        total_mcap = q.get("total_market_cap")
        total_vol = q.get("total_volume_24h")
        btc_dom = q.get("btc_dominance")
        if total_mcap:
            lines.append(
                f"Market context: total market cap {_fmt_usd(total_mcap)}, "
                f"24h volume {_fmt_usd(total_vol or 0)}, "
                f"BTC dominance {btc_dom:.1f}%." if btc_dom else
                f"Market context: total market cap {_fmt_usd(total_mcap)}, "
                f"24h volume {_fmt_usd(total_vol or 0)}."
            )
            lines.append("")

    if by_verdict["HOT"]:
        lines += ["## HOT — worth a closer look", "",
                  "| Coin | Score | Market cap | 24h vol | 24h % | Age | Data |",
                  "|---|---|---|---|---|---|---|"]
        lines += [_row(i) for i in by_verdict["HOT"]]
        lines.append("")
        for item in by_verdict["HOT"]:
            c = item["coin"]
            lines.append(f"### {c['name']} ({c['symbol']}) — score {item['result']['score']}")
            lines.append(f"Coin: [{c['name']}]"
                         f"({CMC_COIN.format(slug=c['slug'])}) · "
                         f"price {_fmt_price(c['price_usd'])} "
                         f"· listed {c['date_added'][:10] if c['date_added'] else '?'}")
            for reason in item["result"]["reasons"]:
                lines.append(f"- {reason}")
            lines.append("")

    if by_verdict["WATCH"]:
        lines += ["## WATCH — interesting but thin or noisy", "",
                  "| Coin | Score | Market cap | 24h vol | 24h % | Age | Data |",
                  "|---|---|---|---|---|---|---|"]
        lines += [_row(i) for i in by_verdict["WATCH"]]
        lines.append("")
        for item in by_verdict["WATCH"]:
            c = item["coin"]
            lines.append(f"### {c['name']} ({c['symbol']}) — score {item['result']['score']}")
            for reason in item["result"]["reasons"]:
                lines.append(f"- {reason}")
            lines.append("")

    lines += [f"## SKIP — {len(by_verdict['SKIP'])} coins",
              "Skipped: dead volume, dust-level market cap, hard dumps or "
              "heavy dilution risk. Top reasons across the batch:"]
    from collections import Counter
    counter: Counter = Counter()
    for item in by_verdict["SKIP"]:
        for reason in item["result"]["reasons"]:
            if reason.startswith("listed less than"):
                continue
            counter[reason.split(" — ")[0]] += 1
    for reason, count in counter.most_common(5):
        lines.append(f"- {reason} ×{count}")
    lines += [
        "",
        "---",
        "Data: CoinMarketCap API (pro-api.coinmarketcap.com). "
        "Scores and verdicts are computed by the Pulse Scout project, "
        "not by CoinMarketCap. Paper-only research brief.",
    ]
    return "\n".join(lines) + "\n"
