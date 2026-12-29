"""Annualized (365d) realized volatility estimators and volatility cones."""

from __future__ import annotations

import numpy as np
import pandas as pd

ANNUAL_FACTOR = 365.0


def close_to_close_vol(df: pd.DataFrame, window: int = 30) -> pd.Series:
    log_ret = np.log(df["close"] / df["close"].shift(1))
    return log_ret.rolling(window, min_periods=window).std(ddof=1) * np.sqrt(ANNUAL_FACTOR)


def parkinson_vol(df: pd.DataFrame, window: int = 30) -> pd.Series:
    """Parkinson (1980) high-low range volatility estimator."""
    hl = np.log(df["high"] / df["low"]) ** 2
    coef = 1.0 / (4.0 * np.log(2.0))
    return np.sqrt((coef * hl).rolling(window, min_periods=window).mean() * ANNUAL_FACTOR)


def garman_klass_vol(df: pd.DataFrame, window: int = 30) -> pd.Series:
    """Garman-Klass (1980) OHLC volatility estimator."""
    hl = 0.5 * (np.log(df["high"] / df["low"]) ** 2)
    co = (2.0 * np.log(2.0) - 1.0) * (np.log(df["close"] / df["open"]) ** 2)
    var = (hl - co).clip(lower=0.0)
    return np.sqrt(var.rolling(window, min_periods=window).mean() * ANNUAL_FACTOR)


def yang_zhang_vol(df: pd.DataFrame, window: int = 30) -> pd.Series:
    """Yang-Zhang (2000) drift-independent overnight + open-to-close + Rogers-Satchell estimator."""
    prev_close = df["close"].shift(1)
    log_oc = np.log(df["open"] / prev_close)
    log_co = np.log(df["close"] / df["open"])
    log_ho = np.log(df["high"] / df["open"])
    log_lo = np.log(df["low"] / df["open"])
    log_hc = np.log(df["high"] / df["close"])
    log_lc = np.log(df["low"] / df["close"])

    rs = (log_ho * log_hc + log_lo * log_lc).rolling(window, min_periods=window).mean()
    var_o = log_oc.rolling(window, min_periods=window).var(ddof=1)
    var_c = log_co.rolling(window, min_periods=window).var(ddof=1)
    k = 0.34 / (1.34 + (window + 1.0) / max(window - 1.0, 1.0))
    yz_var = (var_o + k * var_c + (1.0 - k) * rs).clip(lower=0.0)
    return np.sqrt(yz_var * ANNUAL_FACTOR)


ESTIMATORS = {
    "close_to_close": close_to_close_vol,
    "parkinson": parkinson_vol,
    "garman_klass": garman_klass_vol,
    "yang_zhang": yang_zhang_vol,
}


def build_volatility_cone(
    df: pd.DataFrame,
    windows: list[int] | None = None,
    estimator: str = "yang_zhang",
) -> pd.DataFrame:
    """Build volatility cone percentiles and current percentile rank across windows."""
    if estimator not in ESTIMATORS:
        raise ValueError(f"Unknown estimator '{estimator}'. Choose from {list(ESTIMATORS)}")
    fn = ESTIMATORS[estimator]
    windows = windows or [7, 14, 30, 60, 90, 180]
    rows = []
    for w in windows:
        s = fn(df, window=w).dropna()
        if len(s) == 0:
            continue
        cur = float(s.iloc[-1])
        pct_rank = float((s <= cur).mean() * 100.0)
        rows.append(
            {
                "window_days": w,
                "min": float(s.min()),
                "p10": float(s.quantile(0.10)),
                "p25": float(s.quantile(0.25)),
                "median": float(s.quantile(0.50)),
                "p75": float(s.quantile(0.75)),
                "p90": float(s.quantile(0.90)),
                "max": float(s.max()),
                "current": cur,
                "current_pct_rank": pct_rank,
            }
        )
    return pd.DataFrame(rows)
