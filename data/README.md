# Data inventory and conventions

Raw downloaded market data go in `raw/` and are ignored by Git. Record the dates, sources, units, and licenses in the notebook or report.

Suggested historical prices CSV: `raw/spy_prices.csv` with `Date`, `Adj Close` (for log returns), and `Close` (optional; trading price).

Suggested option quotes CSV: `raw/spy_options.csv` with `quote_date`, `quote_time`, `expiration`, `strike`, `bid`, `ask`, `underlying_price`, `option_type`, and `rate`. Use consistent units and timestamps.

Use prices known **on or before** the option valuation date when estimating historical volatility. Verify whether an ex-dividend date falls between valuation and expiration.
