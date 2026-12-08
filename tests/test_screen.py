"""Unit tests for the screening rules (no network)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pulse.screen import parse_listing, score_listing, apply_trending  # noqa: E402


def _raw(**overrides):
    base = {
        "id": 1, "name": "Test Coin", "symbol": "TST",
        "slug": "test-coin", "date_added": "2026-12-08T00:00:00.000Z",
        "circulating_supply": 50000000, "total_supply": 100000000,
        "max_supply": 100000000,
        "quote": {"USD": {
            "price": 0.5, "market_cap": 25000000, "volume_24h": 2000000,
            "percent_change_24h": 25.0, "percent_change_7d": 35.0,
            "percent_change_30d": 35.0}},
    }
    base["quote"]["USD"].update(overrides.pop("quote", {}))
    base.update(overrides)
    return base


class TestParseListing(unittest.TestCase):
    def test_flattens_fields(self):
        coin = parse_listing(_raw())
        self.assertEqual(coin["symbol"], "TST")
        self.assertEqual(coin["market_cap_usd"], 25000000)
        self.assertEqual(coin["pct_24h"], 25.0)
        self.assertIsNotNone(coin["age_days"])
        self.assertGreater(coin["age_days"], 0)

    def test_missing_quote_defaults_to_zero(self):
        raw = _raw()
        raw["quote"] = {}
        coin = parse_listing(raw)
        self.assertEqual(coin["price_usd"], 0)
        self.assertEqual(coin["volume_24h_usd"], 0)


class TestScoreListing(unittest.TestCase):
    def test_strong_new_listing_is_hot(self):
        result = score_listing(parse_listing(_raw()))
        self.assertEqual(result["verdict"], "HOT")
        self.assertGreaterEqual(result["score"], 70)

    def test_dead_volume_is_skip(self):
        result = score_listing(parse_listing(_raw(quote={"volume_24h": 100})))
        self.assertEqual(result["verdict"], "SKIP")
        self.assertTrue(any("hard floor" in r for r in result["reasons"]))

    def test_hard_dump_is_skip(self):
        result = score_listing(
            parse_listing(_raw(quote={"percent_change_24h": -60.0})))
        self.assertEqual(result["verdict"], "SKIP")

    def test_thin_but_alive_is_watch(self):
        result = score_listing(parse_listing(_raw(quote={
            "volume_24h": 15000, "market_cap": 300000,
            "percent_change_24h": 2.0, "percent_change_7d": 0.0})))
        self.assertEqual(result["verdict"], "WATCH")

    def test_tiny_circulating_share_penalised(self):
        raw = _raw(circulating_supply=1000000, max_supply=1000000000)
        result = score_listing(parse_listing(raw))
        self.assertTrue(any("dilution" in r for r in result["reasons"]))

    def test_uncapped_supply_flagged_not_penalised(self):
        raw = _raw(max_supply=None)
        result = score_listing(parse_listing(raw))
        self.assertTrue(any("uncapped" in r for r in result["reasons"]))

    def test_score_stays_in_range(self):
        for quote in ({"volume_24h": 10**9, "percent_change_24h": 999.0},
                      {"volume_24h": 0, "percent_change_24h": -99.0}):
            result = score_listing(parse_listing(_raw(quote=quote)))
            self.assertGreaterEqual(result["score"], 0)
            self.assertLessEqual(result["score"], 100)


class TestTrendingBoost(unittest.TestCase):
    def test_trending_lifts_watch_to_hot(self):
        coin = parse_listing(_raw(quote={
            "volume_24h": 15000, "market_cap": 300000,
            "percent_change_24h": 2.0, "percent_change_7d": 0.0}))
        result = score_listing(coin)
        self.assertEqual(result["verdict"], "WATCH")
        result["coin_id"] = coin["id"]
        result = apply_trending(result, {coin["id"]})
        self.assertIn("trending", " ".join(result["reasons"]))

    def test_non_trending_unchanged(self):
        result = score_listing(parse_listing(_raw()))
        result["coin_id"] = 1
        before = result["score"]
        apply_trending(result, {999})
        self.assertEqual(result["score"], before)


if __name__ == "__main__":
    unittest.main()
