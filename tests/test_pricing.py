from math import erf, exp, log, sqrt

import numpy as np
import pytest

from src.pricing import european_call_crr


def test_call_price_nonnegative_and_bounded_by_spot():
    p = european_call_crr(S0=100, K=100, r=0.03, sigma=0.2, T=30/365, n=100)
    assert 0 <= p <= 100


def test_call_price_increases_with_volatility():
    low = european_call_crr(100, 100, 0.03, 0.1, 30/365, n=100)
    high = european_call_crr(100, 100, 0.03, 0.3, 30/365, n=100)
    assert high > low


def test_deep_itm_call_greater_than_otm():
    itm = european_call_crr(100, 90, 0.03, 0.2, 30/365, n=100)
    otm = european_call_crr(100, 110, 0.03, 0.2, 30/365, n=100)
    assert itm > otm


def black_scholes_call(S0, K, r, sigma, T):
    """Independent closed-form benchmark for the continuous-time CRR limit."""
    normal_cdf = lambda z: (1 + erf(z / sqrt(2))) / 2
    d1 = (log(S0 / K) + (r + sigma**2 / 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    return S0 * normal_cdf(d1) - K * exp(-r * T) * normal_cdf(d2)


def test_single_step_matches_discounted_expected_payoff():
    u, d = exp(0.2), exp(-0.2)
    p = (exp(0.03) - d) / (u - d)
    expected = exp(-0.03) * p * (100 * u - 100)
    assert european_call_crr(100, 100, 0.03, 0.2, 1, n=1) == pytest.approx(expected)


@pytest.mark.parametrize('strike', [80, 100, 120])
def test_refined_tree_matches_black_scholes(strike):
    expected = black_scholes_call(100, strike, 0.03, 0.2, 1)
    assert european_call_crr(100, strike, 0.03, 0.2, 1, n=2000) == pytest.approx(expected, abs=0.003)


@pytest.mark.parametrize('strike', [80, 100, 120])
def test_discounted_intrinsic_lower_bound(strike):
    price = european_call_crr(100, strike, 0.03, 0.2, 1, n=200)
    assert max(0, 100 - strike * exp(-0.03)) - 1e-10 <= price <= 100


@pytest.mark.parametrize('parameter', ['S0', 'K', 'r', 'sigma', 'T'])
@pytest.mark.parametrize('value', [np.nan, np.inf, -np.inf])
def test_nonfinite_inputs_rejected(parameter, value):
    inputs = dict(S0=100, K=100, r=0.03, sigma=0.2, T=1)
    inputs[parameter] = value
    with pytest.raises(ValueError, match='finite'):
        european_call_crr(**inputs)


@pytest.mark.parametrize('steps', [0, -1, 2.5, True, np.nan])
def test_invalid_step_counts_rejected(steps):
    with pytest.raises(ValueError, match='integer'):
        european_call_crr(100, 100, 0.03, 0.2, 1, n=steps)


@pytest.mark.parametrize('parameter', ['S0', 'K', 'sigma', 'T'])
@pytest.mark.parametrize('value', [0, -1])
def test_nonpositive_inputs_rejected(parameter, value):
    inputs = dict(S0=100, K=100, r=0.03, sigma=0.2, T=1)
    inputs[parameter] = value
    with pytest.raises(ValueError):
        european_call_crr(**inputs)


def test_arbitrage_parameters_rejected():
    with pytest.raises(ValueError, match='No-arbitrage'):
        european_call_crr(100, 100, 0.5, 0.01, 1, n=1)
