# Data inventory and conventions

Raw downloaded market data go in `raw/` and are ignored by Git. Record the dates, sources, units, and licenses in the notebook or report.

Suggested historical prices CSV: `raw/spy_prices.csv` with `Date`, `Adj Close` (for log returns), and `Close` (optional; trading price).

Suggested option quotes CSV: `raw/spy_options.csv` with `quote_date`, `quote_time`, `expiration`, `strike`, `bid`, `ask`, `underlying_price`, `option_type`, and `rate`. Use consistent units and timestamps.

Use prices known **on or before** the option valuation date when estimating historical volatility. Verify whether an ex-dividend date falls between valuation and expiration.

## Downloaded option-chain processing

Save the original Cboe export as `raw/spy_quotedata.csv`, then run
`notebooks/00_option_data_processing.ipynb` before the pricing notebook. It exports:

- `processed/spy_option_quotes_clean.csv`: valid standard SPY calls and puts.
- `processed/spy_options_selected_calls.csv`: the configured expiration and call strikes.
- `processed/spy_option_quotes_rejected.csv`: rejected records and reasons.
- `processed/spy_option_snapshot.json`: source, page timestamp, and underlying quote.

The page timestamp is not an individual contract quote timestamp. The pricing
underlying is the export's bid–ask midpoint. The interest rate, expiration-time
convention, and dividend check must be supplied separately before pricing.

## Risk-free interest-rate snapshot

The public FRED rate files are explicitly tracked as exceptions to the market-data
ignore rules:

- `raw/fred_DGS1MO.csv`: one-month Treasury constant maturity yields downloaded from FRED.
- `processed/spy_risk_free_rate.csv`: the selected pricing-rate input.
- `processed/spy_risk_free_rate.json`: source, publication timing, and modeling assumptions.

For the November 13, 2026, 2:45 PM EST option snapshot, the downloaded series'
latest observation is November 10 at 4.05%, with FRED showing an update on
November 12. Use `r = 0.0405` as an approximate continuously compounded annual
rate, rather than an exact conversion to a maturity-matched zero rate. The
one-month maturity is a proxy for the approximately 17-day option horizon.
Source: https://fred.stlouisfed.org/series/DGS1MO.

## Snapshot-aligned pricing workflow

The November 13, 2026, 14:45 EST comparison uses completed daily prices only
through November 12. The Yahoo response is cached as
`raw/spy_history_2026-11-12.json`; the earlier local CSV is preserved as
`raw/spy_prices_before_refresh.csv`. Notebook 00 reuses the response unless
`refresh_history` is enabled. Vendor-adjusted history is a current download,
not an independently audited point-in-time vintage.

Notebook 01 exports `processed/spy_historical_volatility.csv`. Notebook 02
exports `processed/spy_option_pricing_comparison.csv`,
`processed/spy_option_pricing_summary.csv`, and
`processed/spy_pricing_assumptions.json`, plus
`figures/spy_option_market_comparison.png`.

The next scheduled SPY ex-dividend date is December 18, after the November 30
expiration. Source: https://www.ssga.com/au/en_gb/institutional/resources/global-holiday-schedule.
The pricing model uses 16:15 US Eastern on November 30 as its explicit horizon
convention, ACT/365 fixed, and checks sensitivity to a 15-minute earlier endpoint.
This convention is not a verified legal exercise cutoff.

To execute the full workflow with the saved inputs, run
`python scripts/run_analysis.py` from the project root. Executed notebook copies
are saved under `build/notebooks/`; source notebooks are preserved. Processed
tables and figures are regenerated. The completed interpretation is in
[`report/final_report.md`](../report/final_report.md).
