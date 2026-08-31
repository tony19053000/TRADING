import numpy as np
import pandas as pd
from typing import List, Dict, Any


def calculate_returns(prices: List[float]) -> np.ndarray:
    """Computes simple percentage returns vector from price series."""
    arr = np.array(prices, dtype=float)
    if len(arr) < 2:
        return np.array([])
    return np.diff(arr) / arr[:-1]


def calculate_log_returns(prices: List[float]) -> np.ndarray:
    """Computes log returns vector from price series."""
    arr = np.array(prices, dtype=float)
    if len(arr) < 2:
        return np.array([])
    return np.log(arr[1:] / arr[:-1])


def calculate_historical_volatility(prices: List[float], annualize_factor: int = 252) -> float:
    """Computes annualized historical volatility (standard deviation of log returns)."""
    log_rets = calculate_log_returns(prices)
    if len(log_rets) < 2:
        return 0.20  # Default baseline 20% vol if insufficient bars
    vol = float(np.std(log_rets, ddof=1) * np.sqrt(annualize_factor))
    return round(vol, 4)


def calculate_rsi(prices: List[float], period: int = 14) -> float:
    """Computes Relative Strength Index (RSI)."""
    if len(prices) < period + 1:
        return 50.0  # Neutral midpoint fallback

    series = pd.Series(prices)
    delta = series.diff()

    gain = delta.clip(lower=0)
    loss = -1 * delta.clip(upper=0)

    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()

    rs = avg_gain / avg_loss.replace(0, 1e-9)
    rsi = 100 - (100 / (1 + rs))

    last_val = rsi.iloc[-1]
    return round(float(last_val), 2) if not np.isnan(last_val) else 50.0


def calculate_moving_average_trend(prices: List[float], short_window: int = 5, long_window: int = 20) -> Dict[str, Any]:
    """Computes Short & Long Moving Averages and Trend Indicator."""
    if len(prices) < long_window:
        return {"trend": "NEUTRAL", "sma_short": prices[-1], "sma_long": prices[-1]}

    sma_short = float(np.mean(prices[-short_window:]))
    sma_long = float(np.mean(prices[-long_window:]))

    if sma_short > sma_long * 1.005:
        trend = "BULLISH"
    elif sma_short < sma_long * 0.995:
        trend = "BEARISH"
    else:
        trend = "NEUTRAL"

    return {
        "trend": trend,
        "sma_short": round(sma_short, 2),
        "sma_long": round(sma_long, 2)
    }
