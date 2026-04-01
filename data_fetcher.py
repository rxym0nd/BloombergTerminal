# data_fetcher.py — Market data layer for Bloomberg Terminal Clone
import yfinance as yf
import pandas as pd
from typing import Optional, Dict, Any, Tuple

# ─── Asset Universes ──────────────────────────────────────────────────────────

FOREX_PAIRS: Dict[str, str] = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "USD/JPY": "USDJPY=X",
    "USD/CHF": "USDCHF=X",
    "AUD/USD": "AUDUSD=X",
    "USD/CAD": "USDCAD=X",
    "NZD/USD": "NZDUSD=X",
    "EUR/GBP": "EURGBP=X",
    "USD/KES": "USDKES=X",
}

CRYPTO: Dict[str, str] = {
    "BTC/USD": "BTC-USD",
    "ETH/USD": "ETH-USD",
    "SOL/USD": "SOL-USD",
    "BNB/USD": "BNB-USD",
    "XRP/USD": "XRP-USD",
    "ADA/USD": "ADA-USD",
}

COMMODITIES: Dict[str, str] = {
    "Gold":        "GC=F",
    "Silver":      "SI=F",
    "Crude Oil":   "CL=F",
    "Natural Gas": "NG=F",
    "Copper":      "HG=F",
    "Platinum":    "PL=F",
}

# Flat lookups
ALL_TICKERS:  Dict[str, str] = {**FOREX_PAIRS, **CRYPTO, **COMMODITIES}
TICKER_NAMES: Dict[str, str] = {v: k for k, v in ALL_TICKERS.items()}

PERIOD_MAP: Dict[str, Tuple[str, str]] = {
    "1D":  ("1d",   "5m"),
    "1W":  ("5d",   "30m"),
    "1M":  ("1mo",  "1h"),
    "3M":  ("3mo",  "1d"),
    "6M":  ("6mo",  "1d"),
    "1Y":  ("1y",   "1d"),
    "5Y":  ("5y",   "1wk"),
}

TIMEFRAMES = list(PERIOD_MAP.keys())

# ─── Data Functions ───────────────────────────────────────────────────────────

def get_ohlcv(ticker: str, period: str = "3M") -> pd.DataFrame:
    """Download OHLCV data and return a clean flat DataFrame."""
    p, interval = PERIOD_MAP.get(period, ("3mo", "1d"))
    try:
        df = yf.download(
            ticker, period=p, interval=interval,
            progress=False, auto_adjust=True, repair=True,
        )
        # Flatten MultiIndex columns (newer yfinance versions)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.dropna(inplace=True)
        return df
    except Exception as e:
        print(f"[OHLCV] Error fetching {ticker}: {e}")
        return pd.DataFrame()


def get_quote(ticker: str) -> Dict[str, Any]:
    """Return latest quote dict for a ticker."""
    try:
        fi = yf.Ticker(ticker).fast_info
        price = float(fi.last_price)
        prev  = float(fi.previous_close)
        chg   = price - prev
        chgp  = (chg / prev * 100) if prev else 0.0

        def _safe(val):
            try: return round(float(val), 5)
            except: return None

        return {
            "price":      round(price, 5),
            "prev_close": round(prev, 5),
            "change":     round(chg, 5),
            "change_pct": round(chgp, 3),
            "day_high":   _safe(fi.day_high),
            "day_low":    _safe(fi.day_low),
            "year_high":  _safe(fi.year_high),
            "year_low":   _safe(fi.year_low),
        }
    except Exception as e:
        print(f"[QUOTE] Error for {ticker}: {e}")
        return {}


def fmt_price(value, cat: str) -> str:
    """Format price to correct decimal places based on asset category."""
    if value is None:
        return "—"
    try:
        return f"{float(value):,.5f}" if cat == "FOREX" else f"{float(value):,.2f}"
    except Exception:
        return "—"


def get_category(ticker: str) -> str:
    if ticker in FOREX_PAIRS.values():      return "FOREX"
    if ticker in CRYPTO.values():           return "CRYPTO"
    if ticker in COMMODITIES.values():      return "COMMODITY"
    return "UNKNOWN"
