"""Screening rules for newly listed coins on CoinMarketCap.

Works on the data the CMC API returns: date added, price, market cap,
24h volume, 24h/7d/30d changes, circulating / total / max supply.
Enrichment (quotes + trending) folds in when available.

Verdicts are computed by this project, not by CoinMarketCap:
- HOT   : worth a closer look (score >= hot_score)
- WATCH : interesting but thin or noisy (watch_score <= score < hot_score)
- SKIP  : fails a hard rule or scores below watch_score

Paper-only: a HOT verdict is a research flag, never a trade signal.
"""

from __future__ import annotations

from datetime import datetime, timezone

FALLBACK = {
    "hard_min_volume_24h_usd": 1000.0,
    "hard_min_market_cap_usd": 1000.0,
    "hard_max_drop_24h_pct": -50.0,
    "min_volume_24h_usd": 10000.0,
    "strong_volume_24h_usd": 100000.0,
    "huge_volume_24h_usd": 1000000.0,
    "min_market_cap_usd": 100000.0,
    "solid_market_cap_usd": 1000000.0,
    "strong_market_cap_usd": 10000000.0,
    "hot_score": 70,
    "watch_score": 40,
    "max_supply_circulating_ratio": 0.10,
}


def _f(value, default=0.0) -> float:
    try:
        return float(value) if value is not None else default
    except (TypeError, ValueError):
        return default


def parse_listing(raw: dict) -> dict:
    """Flatten one listings/new entry into the fields the rules use."""
    quote = (raw.get("quote", {}) or {}).get("USD", {}) or {}
    added = raw.get("date_added")
    age_days = None
    if added:
        try:
            born = datetime.fromisoformat(added.replace("Z", "+00:00"))
            age_days = (datetime.now(timezone.utc) - born).total_seconds() / 86400.0
        except ValueError:
            pass
    return {
        "id": raw.get("id"),
        "name": raw.get("name", "?"),
        "symbol": raw.get("symbol", "?"),
        "slug": raw.get("slug", ""),
        "date_added": added,
        "age_days": age_days,
        "price_usd": _f(quote.get("price")),
        "market_cap_usd": _f(quote.get("market_cap")),
        "volume_24h_usd": _f(quote.get("volume_24h")),
        "pct_24h": _f(quote.get("percent_change_24h")),
        "pct_7d": _f(quote.get("percent_change_7d")),
        "pct_30d": _f(quote.get("percent_change_30d")),
        "circulating_supply": _f(raw.get("circulating_supply")),
        "total_supply": _f(raw.get("total_supply")),
        "max_supply": raw.get("max_supply"),
    }


def score_listing(coin: dict, rules: dict | None = None) -> dict:
    """Score one parsed listing. Returns {score, verdict, reasons}."""
    r = {**FALLBACK, **(rules or {})}
    score = 50
    reasons: list[str] = []
    hard_skip = False

    vol = coin["volume_24h_usd"]
    if vol < r["hard_min_volume_24h_usd"]:
        hard_skip = True
        reasons.append(
            f"24h volume ${vol:,.0f} below hard floor "
            f"${r['hard_min_volume_24h_usd']:,.0f} (dead on arrival)")
    elif vol >= r["huge_volume_24h_usd"]:
        score += 20
        reasons.append(f"24h volume ${vol:,.0f} huge for a new listing")
    elif vol >= r["strong_volume_24h_usd"]:
        score += 12
        reasons.append(f"24h volume ${vol:,.0f} strong")
    elif vol >= r["min_volume_24h_usd"]:
        score += 5
        reasons.append(f"24h volume ${vol:,.0f} active")
    else:
        score -= 10
        reasons.append(f"24h volume ${vol:,.0f} thin")

    mcap = coin["market_cap_usd"]
    if mcap < r["hard_min_market_cap_usd"]:
        hard_skip = True
        reasons.append("market cap missing or dust-level")
    elif mcap >= r["strong_market_cap_usd"]:
        score += 10
        reasons.append(f"market cap ${mcap:,.0f} substantial")
    elif mcap >= r["solid_market_cap_usd"]:
        score += 5
        reasons.append(f"market cap ${mcap:,.0f} solid")
    elif mcap < r["min_market_cap_usd"]:
        score -= 10
        reasons.append(f"market cap ${mcap:,.0f} dust-level")
    else:
        reasons.append(f"market cap ${mcap:,.0f} modest")

    # Turnover: volume relative to market cap (real trading vs. parked cap).
    if mcap > 0 and vol > 0:
        turnover = vol / mcap
        if turnover >= 0.5:
            score += 15
            reasons.append(f"turnover {turnover:.1f}x — volume is half the market cap")
        elif turnover >= 0.1:
            score += 8
            reasons.append(f"turnover {turnover:.2f}x — healthy trading")
        elif turnover < 0.01:
            score -= 10
            reasons.append(f"turnover {turnover:.3f}x — barely trading vs its cap")

    chg24 = coin["pct_24h"]
    if chg24 <= r["hard_max_drop_24h_pct"]:
        hard_skip = True
        reasons.append(f"24h price {chg24:+.0f}% — dumped hard since listing")
    elif chg24 >= 20:
        score += 10
        reasons.append(f"24h price {chg24:+.0f}% — strong early momentum")
    elif chg24 >= 5:
        score += 5
        reasons.append(f"24h price {chg24:+.0f}% up")
    elif chg24 <= -20:
        score -= 15
        reasons.append(f"24h price {chg24:+.0f}% — fading fast")
    else:
        reasons.append(f"24h price {chg24:+.1f}% flat")

    chg7 = coin["pct_7d"]
    if chg7 >= 30:
        score += 8
        reasons.append(f"7d price {chg7:+.0f}% — momentum holding")
    elif chg7 <= -30:
        score -= 10
        reasons.append(f"7d price {chg7:+.0f}% — week-long slide")

    # Supply structure: tiny circulating share of max supply = dilution risk.
    max_supply = coin["max_supply"]
    circ = coin["circulating_supply"]
    if max_supply:
        try:
            ratio = circ / float(max_supply)
            if ratio < r["max_supply_circulating_ratio"]:
                score -= 10
                reasons.append(
                    f"only {ratio:.1%} of max supply circulating "
                    f"— heavy future dilution")
            else:
                reasons.append(f"{ratio:.0%} of max supply circulating")
        except (TypeError, ValueError, ZeroDivisionError):
            pass
    else:
        reasons.append("max supply uncapped — check tokenomics")

    if coin["age_days"] is not None and coin["age_days"] < 1:
        score -= 5
        reasons.append("listed less than a day ago (unproven)")

    score = max(0, min(100, score))
    if hard_skip or score < r["watch_score"]:
        verdict = "SKIP"
    elif score >= r["hot_score"]:
        verdict = "HOT"
    else:
        verdict = "WATCH"
    return {"score": score, "verdict": verdict, "reasons": reasons}


def apply_trending(result: dict, trending_ids: set) -> dict:
    """Enrichment: a new listing that is also trending gets a boost."""
    if result.get("coin_id") in trending_ids:
        result["score"] = min(100, result["score"] + 10)
        result["reasons"].append("also trending on CoinMarketCap right now")
        if result["verdict"] == "WATCH" and result["score"] >= FALLBACK["hot_score"]:
            result["verdict"] = "HOT"
    return result
