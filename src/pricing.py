"""Cox–Ross–Rubinstein binomial pricing under the no-dividend assumption."""

from math import exp, isfinite, sqrt
from numbers import Integral
import numpy as np


def european_call_crr(S0: float, K: float, r: float, sigma: float, T: float, n: int = 100) -> float:
    """Price a European call with the CRR tree and no dividend before expiry.

    S0: current stock price; K: strike; r: continuous risk-free rate;
    sigma: annual volatility; T: time-to-expiry in years; n: tree steps.
    """
    if not all(isfinite(x) for x in (S0, K, r, sigma, T)):
        raise ValueError("Pricing inputs must be finite.")
    if isinstance(n, bool) or not isinstance(n, Integral) or n < 1:
        raise ValueError("Tree steps n must be a positive integer.")
    if S0 <= 0 or K <= 0 or T <= 0 or sigma <= 0:
        raise ValueError("Require S0,K,T,sigma > 0 and n >= 1")
    dt = T / n
    u = exp(sigma * sqrt(dt))
    d = 1 / u
    p_up = (exp(r * dt) - d) / (u - d)
    if not (0 <= p_up <= 1):
        raise ValueError("No-arbitrage risk-neutral probability outside [0,1]; adjust n or parameters")
    k = np.arange(n + 1)
    terminal_stock = S0 * np.power(u, k) * np.power(d, n-k)
    values = np.maximum(terminal_stock - K, 0)
    discount = exp(-r * dt)
    for _ in range(n):
        values = discount * (p_up * values[1:] + (1 - p_up) * values[:-1])
    return float(values[0])
