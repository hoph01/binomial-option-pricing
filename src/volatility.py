"""Utilities for estimating historical annualized volatility from stock prices."""

from collections.abc import Iterable
from numbers import Integral

import numpy as np
import pandas as pd


def daily_log_returns(prices: pd.Series) -> pd.Series:
    """Calculate daily log returns from a chronologically sorted positive price series."""
    p = pd.to_numeric(prices, errors="raise")
    if p.empty or not np.isfinite(p).all() or (p <= 0).any():
        raise ValueError("Prices must be finite and positive with no missing values.")
    return np.log(p).diff().dropna()


def annualized_volatility(returns: pd.Series, window: int, days_per_year: int = 252) -> float:
    """Sample standard deviation of last `window` daily returns, annualized."""
    if isinstance(window, bool) or not isinstance(window, Integral) or window < 2:
        raise ValueError("Volatility window must be an integer of at least 2.")
    if isinstance(days_per_year, bool) or not isinstance(days_per_year, Integral) or days_per_year < 1:
        raise ValueError("Trading days per year must be a positive integer.")
    if len(returns) < window:
        raise ValueError("Not enough observations for this volatility window.")
    sample = pd.to_numeric(returns.iloc[-window:], errors="raise")
    if not np.isfinite(sample).all():
        raise ValueError("Returns in the estimation window must be finite with no missing values.")
    sigma = sample.std(ddof=1) * np.sqrt(days_per_year)
    return float(sigma)


def volatility_by_window(returns: pd.Series, windows: Iterable[int] = (21, 63, 126, 252)) -> dict[int, float]:
    return {w: annualized_volatility(returns, w) for w in windows}
