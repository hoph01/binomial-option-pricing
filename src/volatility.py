"""Utilities for estimating historical annualized volatility from stock prices."""

from collections.abc import Iterable

import numpy as np
import pandas as pd


def daily_log_returns(prices: pd.Series) -> pd.Series:
    """Calculate daily log returns from a chronologically sorted positive price series."""
    p = pd.to_numeric(prices, errors="raise")
    if p.empty or p.isna().any() or (p <= 0).any():
        raise ValueError("Prices must be positive and contain no missing values.")
    return np.log(p / p.shift(1)).dropna()


def annualized_volatility(returns: pd.Series, window: int, days_per_year: int = 252) -> float:
    """Sample standard deviation of last `window` daily returns, annualized."""
    if window < 2 or len(returns) < window:
        raise ValueError("Not enough observations for this volatility window.")
    sigma = returns.iloc[-window:].std(ddof=1) * np.sqrt(days_per_year)
    return float(sigma)


def volatility_by_window(returns: pd.Series, windows: Iterable[int] = (21, 63, 126, 252)) -> dict[int, float]:
    return {w: annualized_volatility(returns, w) for w in windows}
