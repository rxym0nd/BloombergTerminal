# indicators.py — Technical indicators for Bloomberg Terminal Clone
import pandas as pd
import numpy as np


def sma(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(window=period, min_periods=1).mean()


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False, min_periods=1).mean()


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta    = series.diff()
    gain     = delta.clip(lower=0)
    loss     = (-delta).clip(lower=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period, adjust=False).mean()
    rs       = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def macd(
    series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9
):
    ema_fast    = ema(series, fast)
    ema_slow    = ema(series, slow)
    macd_line   = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    histogram   = macd_line - signal_line
    return macd_line, signal_line, histogram


def bollinger_bands(
    series: pd.Series, period: int = 20, std_dev: float = 2.0
):
    mid   = sma(series, period)
    std   = series.rolling(window=period, min_periods=1).std()
    upper = mid + std_dev * std
    lower = mid - std_dev * std
    return upper, mid, lower


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute and attach all indicators to df in-place."""
    if df.empty or "Close" not in df.columns:
        return df

    close = df["Close"].squeeze()
    df    = df.copy()

    # Trend
    df["SMA_20"] = sma(close, 20)
    df["SMA_50"] = sma(close, 50)
    df["EMA_20"] = ema(close, 20)
    df["EMA_50"] = ema(close, 50)

    # Momentum
    df["RSI"] = rsi(close, 14)

    # MACD
    ml, sl, hist = macd(close)
    df["MACD"]        = ml
    df["MACD_Signal"] = sl
    df["MACD_Hist"]   = hist

    # Bollinger Bands
    bu, bm, bl = bollinger_bands(close)
    df["BB_Upper"] = bu
    df["BB_Mid"]   = bm
    df["BB_Lower"] = bl

    return df
