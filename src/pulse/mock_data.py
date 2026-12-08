"""Bundled sample payloads for --mock mode.

These are HAND-WRITTEN sample values shaped exactly like the real
CoinMarketCap responses — they are NOT live data and must never be
presented as such. Every brief produced from them is stamped SAMPLE.

Use --mock to verify the screener, the brief renderer and the demo
without spending API credits or needing a key. For real data, run
with CMC_API_KEY set (see README).
"""

LISTINGS_NEW_SAMPLE = {
    "status": {"timestamp": "2026-12-09T00:00:00.000Z", "error_code": 0,
               "error_message": None, "elapsed": 10, "credit_count": 2},
    "data": [
        {
            "id": 90001, "name": "Aurora Finance", "symbol": "AUR",
            "slug": "aurora-finance", "date_added": "2026-12-08T10:00:00.000Z",
            "circulating_supply": 42000000, "total_supply": 100000000,
            "max_supply": 100000000,
            "quote": {"USD": {
                "price": 0.1842, "market_cap": 7736400,
                "volume_24h": 5210400, "percent_change_24h": 34.6,
                "percent_change_7d": 41.2, "percent_change_30d": 41.2}},
        },
        {
            "id": 90002, "name": "Nebula Protocol", "symbol": "NEB",
            "slug": "nebula-protocol", "date_added": "2026-12-07T14:30:00.000Z",
            "circulating_supply": 8500000, "total_supply": 500000000,
            "max_supply": 1000000000,
            "quote": {"USD": {
                "price": 0.0621, "market_cap": 527850,
                "volume_24h": 182300, "percent_change_24h": 8.4,
                "percent_change_7d": -12.5, "percent_change_30d": -12.5}},
        },
        {
            "id": 90003, "name": "Quantum Leap", "symbol": "QLP",
            "slug": "quantum-leap", "date_added": "2026-12-06T09:15:00.000Z",
            "circulating_supply": 120000000, "total_supply": 200000000,
            "max_supply": 200000000,
            "quote": {"USD": {
                "price": 0.4310, "market_cap": 51720000,
                "volume_24h": 940000, "percent_change_24h": -6.2,
                "percent_change_7d": 18.9, "percent_change_30d": 18.9}},
        },
        {
            "id": 90004, "name": "PixelVerse", "symbol": "PXV",
            "slug": "pixelverse", "date_added": "2026-12-05T18:45:00.000Z",
            "circulating_supply": 3000000, "total_supply": 1000000000,
            "max_supply": 1000000000,
            "quote": {"USD": {
                "price": 0.0041, "market_cap": 12300,
                "volume_24h": 820, "percent_change_24h": -61.3,
                "percent_change_7d": -74.0, "percent_change_30d": -74.0}},
        },
        {
            "id": 90005, "name": "DustCoin", "symbol": "DUST",
            "slug": "dustcoin", "date_added": "2026-12-08T22:00:00.000Z",
            "circulating_supply": 0, "total_supply": 0, "max_supply": None,
            "quote": {"USD": {
                "price": 0.0, "market_cap": 0,
                "volume_24h": 0, "percent_change_24h": 0.0,
                "percent_change_7d": 0.0, "percent_change_30d": 0.0}},
        },
    ],
}

GLOBAL_METRICS_SAMPLE = {
    "status": {"timestamp": "2026-12-09T00:00:00.000Z", "error_code": 0,
               "error_message": None, "elapsed": 10, "credit_count": 1},
    "data": {
        "quote": {"USD": {
            "total_market_cap": 1650000000000,
            "total_volume_24h": 78000000000,
            "btc_dominance": 58.4, "eth_dominance": 12.1}},
    },
}

TRENDING_SAMPLE = {
    "status": {"timestamp": "2026-12-09T00:00:00.000Z", "error_code": 0,
               "error_message": None, "elapsed": 10, "credit_count": 1},
    "data": [
        {"id": 90001, "name": "Aurora Finance", "symbol": "AUR",
         "slug": "aurora-finance"},
        {"id": 1, "name": "Bitcoin", "symbol": "BTC", "slug": "bitcoin"},
    ],
}
