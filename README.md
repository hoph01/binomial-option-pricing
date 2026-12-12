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
│   ├── 00_data_processing.ipynb
│   ├── 00_option_data_processing.ipynb
│   ├── 01_volatility_analysis.ipynb
│   └── 02_option_pricing.ipynb
├── report/               # final_report.md and original outline
├── scripts/              # command to execute the full analysis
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

The historical-data notebook reuses `data/raw/spy_history_2026-11-12.json` when present and otherwise downloads the configured Yahoo history. It creates `data/raw/spy_prices.csv` with `Date`, `Adj Close`, and `Close`. Raw market data are not included in Git. Supply the original Cboe export as `data/raw/spy_quotedata.csv`; see [data conventions](data/README.md). The pinned FRED rate input is included.

Run `notebooks/00_data_processing.ipynb` and `notebooks/00_option_data_processing.ipynb` first, then `notebooks/01_volatility_analysis.ipynb` and `notebooks/02_option_pricing.ipynb`. The current comparison is pinned to the November 13, 2026, 2:45 PM EST option snapshot, with completed daily price history through November 12. The historical response is cached under `data/raw/`; quotes and generated research outputs remain local and ignored by Git. The public FRED rate snapshot is tracked explicitly.

For one-command execution after preparing the inputs:
```bash
python scripts/run_analysis.py
```

The runner executes all four notebooks in dependency order, stops on errors, and saves executed copies under ignored `build/notebooks/`. Analysis CSVs are regenerated under `data/processed/`, and the comparison chart is regenerated under `figures/`. The historical download requires network access only when the cache is missing or refresh is enabled. Reproducing the original results requires the original saved snapshot and history; a newly downloaded option chain represents a different experiment and requires updating the snapshot, selected contracts, rate, history cutoff, and dividend assumptions together.

Read the [detailed LaTeX write-up](report/final_report.tex) and its [build instructions](report/README.md), or the [shorter research report](report/final_report.md) for the model derivation, per-strike comparison, results, numerical diagnostics, and limitations. Its tables describe the pinned snapshot; update them if you change the experiment.

## Research limitations
- Historical volatility is backward-looking and may differ from option-implied volatility.
- With one option quote snapshot, results compare windows **within this sample**, not universally.
- Dividend, early exercise, bid–ask spread, and inconsistent quote timestamps can affect market comparisons.
- The daily-volatility annualization rule assumes reasonably stable variance and negligible serial covariance.

## Status
The four notebooks, final research report, comparison figure, and command-line analysis runner are complete for the pinned snapshot. The test suite checks volatility conventions, invalid inputs, one-step risk-neutral pricing, no-arbitrage bounds, and convergence to an independent Black–Scholes benchmark. The pricing notebook records its rate approximation, dividend check, calendar-time convention, and tree-refinement diagnostics. Raw data stay local; no credentials are required or included.
