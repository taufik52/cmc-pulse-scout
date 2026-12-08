"""Unit tests for the brief renderer (no network)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pulse.brief import render_brief  # noqa: E402
from pulse.mock_data import GLOBAL_METRICS_SAMPLE, LISTINGS_NEW_SAMPLE  # noqa: E402
from pulse.screen import parse_listing, score_listing  # noqa: E402


def _items():
    out = []
    for raw in LISTINGS_NEW_SAMPLE["data"]:
        coin = parse_listing(raw)
        result = score_listing(coin)
        result["coin_id"] = coin["id"]
        out.append({"coin": coin, "result": result})
    return out


class TestBrief(unittest.TestCase):
    def test_mock_brief_is_stamped_sample(self):
        brief = render_brief(_items(), GLOBAL_METRICS_SAMPLE["data"], mock=True)
        self.assertIn("SAMPLE DATA", brief)
        self.assertIn("mock mode", brief)

    def test_live_brief_has_no_sample_stamp(self):
        brief = render_brief(_items(), GLOBAL_METRICS_SAMPLE["data"], mock=False)
        self.assertNotIn("SAMPLE DATA", brief)

    def test_all_verdict_sections_present(self):
        brief = render_brief(_items(), GLOBAL_METRICS_SAMPLE["data"], mock=True)
        self.assertIn("## HOT", brief)
        self.assertIn("## WATCH", brief)
        self.assertIn("## SKIP", brief)

    def test_mock_run_spread(self):
        verdicts = [i["result"]["verdict"] for i in _items()]
        self.assertIn("HOT", verdicts)
        self.assertIn("WATCH", verdicts)
        self.assertIn("SKIP", verdicts)

    def test_links_point_to_coinmarketcap(self):
        brief = render_brief(_items(), GLOBAL_METRICS_SAMPLE["data"], mock=True)
        self.assertIn("coinmarketcap.com/currencies/", brief)
        self.assertNotIn("coingecko", brief.lower())


if __name__ == "__main__":
    unittest.main()
