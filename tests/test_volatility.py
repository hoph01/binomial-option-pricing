import numpy as np
import pandas as pd
import pytest

from src.volatility import annualized_volatility, daily_log_returns, volatility_by_window


def test_log_returns_values_and_dates():
    dates = pd.date_range('2026-01-01', periods=4)
    prices = pd.Series([100, 110, 99, 108.9], index=dates)
    result = daily_log_returns(prices)
    np.testing.assert_allclose(result, np.log([1.1, 0.9, 1.1]))
    assert result.index.equals(dates[1:])
    assert result.sum() == pytest.approx(np.log(108.9 / 100))


@pytest.mark.parametrize('prices', [[], [100, 0], [100, -1], [100, np.nan], [100, np.inf]])
def test_invalid_prices_rejected(prices):
    with pytest.raises(ValueError):
        daily_log_returns(pd.Series(prices, dtype=float))


def test_sample_standard_deviation_uses_only_requested_window():
    returns = pd.Series([np.nan, 0.01, -0.02, 0.03])
    expected = np.std([0.01, -0.02, 0.03], ddof=1) * np.sqrt(252)
    assert annualized_volatility(returns, 3) == pytest.approx(expected)


@pytest.mark.parametrize('window', [1, 0, -1, 2.5, True, 5])
def test_invalid_window_rejected(window):
    with pytest.raises(ValueError):
        annualized_volatility(pd.Series([0.01, 0.02, 0.03]), window)


@pytest.mark.parametrize('bad_return', [np.nan, np.inf, -np.inf])
def test_invalid_return_in_window_rejected(bad_return):
    with pytest.raises(ValueError):
        annualized_volatility(pd.Series([0.01, bad_return]), 2)


@pytest.mark.parametrize('days', [0, -252, 252.5, True])
def test_invalid_annualization_rejected(days):
    with pytest.raises(ValueError):
        annualized_volatility(pd.Series([0.01, 0.02]), 2, days)


def test_default_windows_require_253_prices():
    prices = pd.Series(100 * np.exp(np.cumsum(np.sin(np.arange(253)) / 100)))
    returns = daily_log_returns(prices)
    estimates = volatility_by_window(returns)
    assert list(estimates) == [21, 63, 126, 252]
    assert all(np.isfinite(x) and x > 0 for x in estimates.values())
    with pytest.raises(ValueError):
        volatility_by_window(returns.iloc[1:])
