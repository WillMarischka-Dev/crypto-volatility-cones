"""Public Binance daily candle fetcher + synthetic OHLCV generator."""

from __future__ import annotations

import numpy as np
import pandas as pd
import requests

BINANCE_KLINES_URL = "https://data-api.binance.vision/api/v3/klines"


def fetch_binance_daily(symbol: str = "BTCUSDT", days: int = 500, timeout: int = 15) -> pd.DataFrame:
    resp = requests.get(
        BINANCE_KLINES_URL,
        params={"symbol": symbol.upper(), "interval": "1d", "limit": min(days, 1000)},
        timeout=timeout,
    )
    resp.raise_for_status()
    rows = resp.json()
    recs = [
        {
            "timestamp": pd.to_datetime(int(k[0]), unit="ms", utc=True),
            "open": float(k[1]),
            "high": float(k[2]),
            "low": float(k[3]),
            "close": float(k[4]),
            "volume": float(k[5]),
        }
        for k in rows
    ]
    return pd.DataFrame(recs).set_index("timestamp")


def generate_synthetic_ohlcv(days: int = 400, seed: int = 41, start_price: float = 100.0) -> pd.DataFrame:
    """Synthetic OHLCV with volatility clustering (GARCH-like)."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-01", periods=days, freq="1D", tz="UTC")
    sigma = np.full(days, 0.03)
    rets = np.zeros(days)
    for t in range(1, days):
        sigma[t] = np.sqrt(0.00008 + 0.12 * (rets[t - 1] ** 2) + 0.80 * (sigma[t - 1] ** 2))
        rets[t] = rng.normal(0.0005, sigma[t])
    close = start_price * np.exp(np.cumsum(rets))
    open_ = np.roll(close, 1) * np.exp(rng.normal(0.0, 0.003, size=days))
    open_[0] = start_price
    span = np.abs(rng.normal(0.0, sigma * 0.9))
    high = np.maximum(open_, close) * np.exp(span)
    low = np.minimum(open_, close) * np.exp(-span)
    vol = rng.lognormal(12.0, 0.4, size=days)
    return pd.DataFrame(
        {"open": open_, "high": high, "low": low, "close": close, "volume": vol},
        index=idx,
    )
