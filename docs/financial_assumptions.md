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

The web app uses real market observations only. `auto` mode is the default: it
uses a verified cache entry when the exact instrument/listing/provider identity
and requested coverage match, otherwise it requests observations from the
configured third-party provider and persists validated results. `cache_only`
mode never contacts the provider and fails clearly when matching saved data is
unavailable or incompatible.

Historical closed ranges are treated as reusable after the request end date is
more than seven days old. Recent live cache entries expire after 24 hours.
Legacy cache entries without sufficient provenance metadata are treated as
unverifiable and are bypassed or rejected.

The current provider boundary uses yfinance as a third-party market-data
interface, not an official issuer or exchange source. Provider symbols,
retrieval timestamps, series semantics, adjustment basis, and validation policy
are recorded in cache metadata and API provenance.

When complete requested coverage is unavailable, the API identifies the limiting
instrument and reports its first and last valid observations. It does not
silently shorten simulation ranges. Forward filling remains only a
portfolio-alignment operation after the first real observation and is not
represented as an actual market observation.
