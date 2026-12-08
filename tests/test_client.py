"""Unit tests for the CMC client (no network — fake urlopen)."""

import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from pulse.client import Client, CMCError  # noqa: E402


class _FakeResp:
    def __init__(self, payload: dict, status: int = 200):
        self._body = json.dumps(payload).encode()
        self.status = status

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class TestClient(unittest.TestCase):
    def test_sends_api_key_header_and_builds_url(self):
        seen = {}

        def fake_urlopen(req, timeout=30):
            seen["url"] = req.full_url
            seen["key"] = req.get_header("X-cmc_pro_api_key")
            return _FakeResp({"status": {"error_code": 0}, "data": []})

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            client = Client(api_key="test-key-123", min_interval_s=0)
            client.listings_new(limit=5)
        self.assertIn("pro-api.coinmarketcap.com/v1/cryptocurrency/listings/new",
                      seen["url"])
        self.assertIn("limit=5", seen["url"])
        self.assertEqual(seen["key"], "test-key-123")

    def test_quotes_joins_ids(self):
        seen = {}

        def fake_urlopen(req, timeout=30):
            seen["url"] = req.full_url
            return _FakeResp({"status": {"error_code": 0}, "data": {}})

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            Client(api_key="k", min_interval_s=0).quotes_latest([1, 1027])
        self.assertIn("id=1%2C1027", seen["url"])

    def test_http_error_maps_to_cmc_error(self):
        def fake_urlopen(req, timeout=30):
            body = json.dumps({"status": {"error_code": 1002,
                                          "error_message": "API key invalid."}}).encode()
            raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized",
                                        {}, io.BytesIO(body))

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            with self.assertRaises(CMCError) as ctx:
                Client(api_key="bad", min_interval_s=0).listings_new()
        self.assertEqual(ctx.exception.status, 401)
        self.assertIn("API key invalid", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
