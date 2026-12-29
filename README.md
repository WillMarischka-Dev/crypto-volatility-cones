# Crypto Volatility Cones

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)

Realized volatility estimators (close-to-close, Parkinson, Garman-Klass, Yang-Zhang) and volatility cones for crypto assets.

## Features

- Four annualized (365-day) realized volatility estimators: Close-to-Close, Parkinson (high-low), Garman-Klass (OHLC), and Yang-Zhang (drift-independent overnight + intraday).
- Builds multi-horizon volatility cones (`7d`, `14d`, `30d`, `60d`, `90d`, `180d`) with `min`, `p10`, `p25`, `median`, `p75`, `p90`, `max`, current vol, and current percentile rank.
- Fetches public Binance daily candles with an offline GARCH-like synthetic OHLCV fallback.

## Install

```bash
git clone https://github.com/WillMarischka-Dev/crypto-volatility-cones.git
cd crypto-volatility-cones
pip install -r requirements.txt
```

## Quickstart

Run with live public market data (no API keys required):

```bash
python3 -m vol_cones --symbol SOLUSDT --days 400 --estimator yang_zhang
```

Run offline with deterministic synthetic data:

```bash
python3 -m vol_cones --symbol SOLUSDT --days 400 --estimator yang_zhang --offline
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```text
=== Crypto Volatility Cone | SOLUSDT (yang_zhang, synthetic) ===
  WIN     MIN     P25     MED     P75     P90     MAX   CURRENT    RANK
------------------------------------------------------------------------
   7d   39.2%   70.1%   84.8%  101.1%  121.0%  162.0%    148.2%     98%
  14d   50.3%   75.0%   85.0%   98.9%  112.5%  131.9%    128.7%     99%
  30d   65.9%   78.6%   85.1%   99.7%  106.6%  115.0%    104.2%     85%
  60d   74.6%   80.5%   85.5%   98.7%  106.4%  112.1%     95.0%     72%
  90d   76.7%   82.5%   87.9%   97.6%  104.3%  110.4%     88.0%     51%
 180d   80.4%   89.0%   93.3%   95.8%   96.5%   97.4%     95.8%     75%
```

## Project Structure

```text
crypto-volatility-cones/
├── vol_cones/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py          # Volatility cone table CLI
│   ├── data.py         # Public Binance daily klines + clustered-vol synthetic data
│   └── estimators.py   # 4 realized vol estimators + cone builder
├── tests/
│   └── test_vol_cones.py
├── requirements.txt
└── LICENSE
```

## How It Works

Range-based estimators (Parkinson, Garman-Klass, Yang-Zhang) extract more information per daily bar than close-to-close returns alone. By comparing current realized volatility against its historical percentile distribution across multiple lookback windows, the cone immediately reveals whether vol is compressed or stretched.

## Disclaimer

Educational/research software. Not financial advice.
