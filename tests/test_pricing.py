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
