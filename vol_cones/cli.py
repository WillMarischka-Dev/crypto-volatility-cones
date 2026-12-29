"""CLI entrypoint for crypto-volatility-cones."""

from __future__ import annotations

import argparse
from .data import fetch_binance_daily, generate_synthetic_ohlcv
from .estimators import ESTIMATORS, build_volatility_cone


def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Crypto realized volatility cones CLI.")
    parser.add_argument("--symbol", default="SOLUSDT", help="Binance spot symbol")
    parser.add_argument("--days", type=int, default=400, help="Historical daily candles")
    parser.add_argument(
        "--estimator",
        default="yang_zhang",
        choices=list(ESTIMATORS.keys()),
        help="Volatility estimator",
    )
    parser.add_argument("--offline", action="store_true", help="Use synthetic OHLCV")
    args = parser.parse_args(argv)

    if args.offline:
        df = generate_synthetic_ohlcv(days=args.days)
        src = "synthetic"
    else:
        try:
            df = fetch_binance_daily(args.symbol, days=args.days)
            src = "binance-public"
        except Exception:
            df = generate_synthetic_ohlcv(days=args.days)
            src = "synthetic-fallback"

    cone = build_volatility_cone(df, estimator=args.estimator)
    lines = [
        f"=== Crypto Volatility Cone | {args.symbol} ({args.estimator}, {src}) ===",
        f"{'WIN':>5} {'MIN':>7} {'P25':>7} {'MED':>7} {'P75':>7} {'P90':>7} {'MAX':>7} {'CURRENT':>9} {'RANK':>7}",
        "-" * 72,
    ]
    for _, r in cone.iterrows():
        lines.append(
            f"{int(r['window_days']):>4}d {r['min']*100:>6.1f}% {r['p25']*100:>6.1f}% "
            f"{r['median']*100:>6.1f}% {r['p75']*100:>6.1f}% {r['p90']*100:>6.1f}% "
            f"{r['max']*100:>6.1f}% {r['current']*100:>8.1f}% {r['current_pct_rank']:>6.0f}%"
        )
    out = "\n".join(lines)
    print(out)
    return out
