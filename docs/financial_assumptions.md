# Financial Assumptions

AI Portfolio Lab is educational software. It is not a trading bot, broker
integration, or regulated financial advisory product.

## Data

The data layer uses adjusted prices when available. Mixed ETF and crypto
calendars are aligned by forward-filling over the union of observed dates. This
is simple and deterministic, but it can affect daily returns, correlations, and
volatility when assets trade on different calendars.

## Backtesting

The backtester uses a simplified close-price execution model with fractional
shares. External contributions and withdrawals are excluded from time-weighted
returns. Transaction costs are included as performance drag. Taxes, slippage,
bid/ask spreads, cash interest, and real broker execution are not modeled.

## Risk

Risk views use time-weighted returns for drawdowns, worst periods, and rolling
portfolio risk so cash flows do not distort the charts. Stress scenarios are
deterministic educational shocks, not forecasts. Exposure metadata is approximate
and educational.

## Strategies

Strategy signals use only prior observed data before each trade date. They are
educational rules, not predictions, recommendations, or trading instructions.
Volatility targeting does not use leverage, and inverse-volatility weighting is
a simple rule rather than institutional optimization.

## Web App

The v1.3 web app uses deterministic artificial demo prices by default so the app
can run offline. Demo prices are not real market history. Live mode requests
historical data from the external provider when a matching cache entry is
unavailable or when a recent cache entry is older than the freshness policy.
Historical closed ranges are treated as reusable after the request end date is
more than seven days old. Cache-only mode never contacts the provider and fails
clearly when matching saved data is unavailable or incompatible.

Cached data may be older than a new provider request. External providers can be
temporarily unavailable or return incomplete data. Live failures are not silently
replaced with demo data.
