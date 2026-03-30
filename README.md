# 📊 Bloomberg Terminal Clone
### Ochugi Holdings — Market Terminal

A functional Bloomberg Terminal clone in Python covering **Forex, Crypto, and Commodities** with live data, candlestick charts, and full technical analysis. Two interfaces: a web dashboard and a terminal TUI.

---

## Features

| Feature | Detail |
|---|---|
| 📈 Candlestick charts | Full OHLCV with live auto-refresh |
| 📊 Technical indicators | SMA 20/50, EMA 20, Bollinger Bands, RSI, MACD |
| 💱 Asset coverage | Forex (9 pairs), Crypto (6), Commodities (6) |
| 👁 Live watchlist | Prices + % change, refreshes every 60s |
| ⌨️ Ticker search | Type any yfinance symbol and hit Enter |
| 📉 Performance panel | 1W / 1M / 3M / 6M / 1Y returns |
| 🔔 Signals panel | RSI, MACD crossover, trend direction |
| 🖥 Web dashboard | Full charts (Dash + Plotly) |
| 💻 Terminal TUI | Quick quotes (Textual) |

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch web terminal (full charts)
python app.py
# Open: http://localhost:8050

# 3. Or launch TUI (quick quotes)
python tui.py
```

---

## Interface

### Web Terminal (`python app.py`)
```
┌─────────────────────────────────────────────────────┐
│ ▌ OCHUGI HOLDINGS  MARKET TERMINAL          ● LIVE  │
├──────────┬──────────────────────────────┬───────────┤
│ WATCHLIST│  EUR/USD — FOREX             │ MARKET    │
│          │  1.08423  ▲ 0.00218 (+0.20%) │ DATA      │
│ FOREX    │  [1D][1W][1M][3M][6M][1Y]   │           │
│ EUR/USD  │  [SMA 20/50][EMA][BB][RSI]   │ PERFORM.  │
│ GBP/USD  │                              │           │
│ ...      │  [Candlestick Chart]         │ SIGNALS   │
│ CRYPTO   │  [Volume]                    │           │
│ BTC/USD  │  [RSI]                       │           │
│ ...      │  [MACD]                      │           │
└──────────┴──────────────────────────────┴───────────┘
```

### TUI (`python tui.py`)
- Type any ticker and press Enter for instant quote
- Press `R` to refresh all watchlist prices
- Press `?` for help, `Q` to quit

---

## Ticker Reference

| Category | Name | Ticker |
|---|---|---|
| Forex | EUR/USD | `EURUSD=X` |
| Forex | GBP/USD | `GBPUSD=X` |
| Forex | USD/KES | `USDKES=X` |
| Forex | USD/JPY | `USDJPY=X` |
| Crypto | Bitcoin | `BTC-USD` |
| Crypto | Ethereum | `ETH-USD` |
| Commodity | Gold | `GC=F` |
| Commodity | Crude Oil | `CL=F` |
| Commodity | Silver | `SI=F` |
| Commodity | Natural Gas | `NG=F` |

Any valid Yahoo Finance symbol also works (stocks, ETFs, indices).

---

## Timeframes

| Button | Period | Interval |
|---|---|---|
| 1D | 1 day | 5 min |
| 1W | 5 days | 30 min |
| 1M | 1 month | 1 hour |
| 3M | 3 months | 1 day |
| 6M | 6 months | 1 day |
| 1Y | 1 year | 1 day |
| 5Y | 5 years | 1 week |

---

## Data Source
Yahoo Finance via `yfinance` — **free, no API key required**.

For higher-frequency data or institutional depth, consider:
- [Twelve Data](https://twelvedata.com) — real-time forex/crypto
- [Polygon.io](https://polygon.io) — tick-level data
- [Alpha Vantage](https://alphavantage.co) — free tier available

---

## File Structure
```
bloomberg/
├── app.py            Web dashboard (Dash + Plotly)
├── tui.py            Terminal UI (Textual)
├── data_fetcher.py   Data layer (yfinance)
├── indicators.py     Technical indicators (pandas)
├── requirements.txt
├── README.md
└── assets/
    └── style.css     Bloomberg dark theme
```

---

*Built by Ochugi Holdings Ltd.*
