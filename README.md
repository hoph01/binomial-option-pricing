# Binomial Option Pricing: Volatility Estimation and Market Comparison

**Integrative project: MATH 353 (Probability) × ECON 267 (Finance)**

## Research question
How sensitive are theoretical SPY call-option prices to historical volatility estimates calculated from 21, 63, 126, and 252 trading days, and how do the resulting values compare with observed option-market quotes?

## Research approach
1. Download historical SPY prices through the option valuation date, preferably with an adjusted-price column for computing returns.
2. Calculate daily log returns and annualized historical volatility for four rolling windows.
3. Implement a Cox–Ross–Rubinstein (CRR) binomial tree, with up/down price factors and risk-neutral probabilities.
4. Record a **single timestamped options-chain snapshot** with 5–8 SPY call options (same expiration, different strikes), together with the underlying price at the quote time and the risk-free rate.
5. Compare theoretical call prices against option bid–ask midpoints. Report pricing errors and mean absolute error (MAE).
6. Plot sensitivity to volatility and discuss data and model limitations.

## Probability and statistics connection
- **Random variables / binomial PMF:** number of upward movements, `X ~ Binomial(n, p*)`.
- **Conditional expectation:** discount the risk-neutral value at each node of a binomial tree.
- **Expected payoff:** `C_T = max(S_T − K, 0)`.
- **Variance and standard deviation:** estimate annual volatility as `sample_std(daily_log_returns) * sqrt(252)`.
- **Statistical estimation:** compare estimates from multiple lookback windows.

**Important:** The risk-neutral `p*` in the pricing tree is not the actual frequency of stock-price increases. The tree below assumes no dividend is paid during the option's remaining life; do not use it unmodified across a SPY ex-dividend date. SPY-listed options are generally American-style. For non-dividend-paying calls with nonnegative interest rates, early exercise is not optimal, so the European-call result is appropriate. If an ex-dividend date falls before expiration, incorporate dividends and American early-exercise logic instead.

## Suggested data sources
- SPY historical prices: <https://finance.yahoo.com/quote/SPY/history/>
- SPY option quotes: <https://www.cboe.com/delayed_quotes/spy/quote_table/>
- Risk-free rate (3-month Treasury proxy): <https://fred.stlouisfed.org/series/DGS3MO>

**Do not commit credentials, API keys, or nonpublic datasets.** Raw market-data CSV files are excluded from Git by `.gitignore`. Include retrieval date, source, and quote timestamp in your analysis.

## Directory layout
```
.
├── data/
│   ├── raw/              # download prices and quote snapshots here (not committed)
│   └── processed/        # intermediate derived CSV files (not committed)
├── figures/              # output charts
├── notebooks/
│   ├── 01_volatility_analysis.ipynb
│   └── 02_option_pricing.ipynb
├── report/               # final research report
├── src/
│   ├── volatility.py
│   └── pricing.py
├── tests/
│   └── test_pricing.py
└── requirements.txt
```

## Quick start
Install Python 3.10+ and run:
```bash
python -m pip install -r requirements.txt
python -m pytest -q
jupyter lab
```

Place a historical-price CSV at `data/raw/spy_prices.csv` containing `Date` and `Adj Close` (or edit the notebook to match your downloaded columns). The initial notebook does not ship with real data.

Start with `notebooks/01_volatility_analysis.ipynb`, then proceed to `notebooks/02_option_pricing.ipynb`. Before the final market comparison, save matching timestamps for the stock price, option quotes, and the risk-free rate.

## Research limitations to discuss
- Historical volatility is backward-looking and may differ from option-implied volatility.
- With one option quote snapshot, results compare windows **within this sample**, not universally.
- Dividend, early exercise, bid–ask spread, and inconsistent quote timestamps can affect market comparisons.
- The daily-volatility annualization rule assumes reasonably stable variance and negligible serial covariance.

## Status
Project scaffold created; data collection and empirical results are not yet completed.
