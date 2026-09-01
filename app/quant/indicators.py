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
    if len(prices) < 2:
        return 50.0

    series = pd.Series(prices)
    delta = series.diff().dropna()
    if len(delta) == 0:
        return 50.0

    gain = delta.clip(lower=0)
    loss = -1 * delta.clip(upper=0)

    effective_period = min(period, len(delta))
    if effective_period > 1:
        avg_gain = gain.rolling(window=effective_period, min_periods=effective_period).mean().iloc[-1]
        avg_loss = loss.rolling(window=effective_period, min_periods=effective_period).mean().iloc[-1]
    else:
        avg_gain = float(gain.mean())
        avg_loss = float(loss.mean())

    if np.isnan(avg_gain) or np.isnan(avg_loss):
        avg_gain = float(gain.mean())
        avg_loss = float(loss.mean())

    if avg_loss == 0 or np.isnan(avg_loss):
        return 100.0 if avg_gain > 0 else 50.0

    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))
    return round(float(rsi), 2) if not np.isnan(rsi) else 50.0


def calculate_moving_average_trend(prices: List[float], short_window: int = 5, long_window: int = 20) -> Dict[str, Any]:
    """Computes Short & Long Moving Averages and Trend Indicator."""
    if len(prices) < 2:
        val = prices[0] if prices else 0.0
        return {"trend": "NEUTRAL", "sma_short": val, "sma_long": val}

    sw = min(short_window, max(2, len(prices) // 2))
    lw = min(long_window, len(prices))

    sma_short = float(np.mean(prices[-sw:]))
    sma_long = float(np.mean(prices[-lw:]))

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
