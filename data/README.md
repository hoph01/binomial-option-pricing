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
