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
