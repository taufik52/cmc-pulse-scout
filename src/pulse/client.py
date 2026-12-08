"""CoinMarketCap API client for Pulse Scout.

Stdlib only (urllib). Two bases, same code path:
- Production: https://pro-api.coinmarketcap.com — needs a real key
  (free Basic plan, or the Startup tier granted to hackathon
  participants after they register on DoraHacks).
- Sandbox: https://sandbox-api.coinmarketcap.com — returns sample data
  for the same endpoints; useful to verify request shapes without
  spending credits. Some networks block the sandbox host; if it is
  unreachable, use --mock mode instead (bundled sample payloads).

Auth: header X-CMC_PRO_API_KEY. Throttles to one call per
`min_interval_s` (default 1s) to stay well under the free-tier limits.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request

PRO_BASE = "https://pro-api.coinmarketcap.com"
SANDBOX_BASE = "https://sandbox-api.coinmarketcap.com"


class CMCError(Exception):
    """Raised for non-200 responses, with the HTTP status attached."""

    def __init__(self, status: int, message: str):
        super().__init__(f"CoinMarketCap HTTP {status}: {message}")
        self.status = status


class Client:
    def __init__(self, api_key: str, base: str = PRO_BASE,
                 min_interval_s: float = 1.0):
        self.api_key = api_key
        self.base = base.rstrip("/")
        self.min_interval_s = min_interval_s
        self._last_call = 0.0

    def _get(self, path: str, params: dict | None = None) -> dict:
        wait = self.min_interval_s - (time.monotonic() - self._last_call)
        if wait > 0:
            time.sleep(wait)
        url = self.base + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={
            "Accept": "application/json",
            "X-CMC_PRO_API_KEY": self.api_key,
        })
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                self._last_call = time.monotonic()
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            self._last_call = time.monotonic()
            try:
                body = json.loads(e.read().decode("utf-8"))
                msg = body.get("status", {}).get("error_message", e.reason)
            except Exception:
                msg = e.reason
            raise CMCError(e.code, msg) from e

    # -- Discovery feed: the core input -----------------------------------
    def listings_new(self, limit: int = 20) -> dict:
        """Newest coins listed on CoinMarketCap, newest first.

        Costs credits on the free plan (1 credit per call + 1 per 100
        results); a run with limit=20 costs a couple of credits.

        Plan note (verified live 9 Dec 2026): the free Basic plan
        returns 403 for /v1/cryptocurrency/listings/new, so this falls
        back to /v1/cryptocurrency/listings/latest sorted by
        date_added desc — the same newest-first feed, from an endpoint
        the free plan does support.
        """
        try:
            return self._get("/v1/cryptocurrency/listings/new", {
                "limit": limit, "sort": "date_added", "sort_dir": "desc",
            })
        except CMCError as e:
            if e.status != 403:
                raise
            return self._get("/v1/cryptocurrency/listings/latest", {
                "limit": limit, "sort": "date_added", "sort_dir": "desc",
            })

    # -- Per-coin detail ---------------------------------------------------
    def quotes_latest(self, ids: list[int]) -> dict:
        """Price, % changes, volume, market cap and supplies per coin id."""
        return self._get("/v2/cryptocurrency/quotes/latest", {
            "id": ",".join(str(i) for i in ids),
        })

    # -- Market context -----------------------------------------------------
    def global_metrics(self) -> dict:
        """Total market cap, 24h volume, BTC/ETH dominance."""
        return self._get("/v1/global-metrics/quotes/latest")

    # -- Enrichment: is a new listing also trending? -----------------------
    def trending(self, limit: int = 10) -> dict:
        return self._get("/v1/cryptocurrency/trending/latest", {
            "limit": limit,
        })
