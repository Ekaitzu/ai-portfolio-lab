# Financial Assumptions

AI Portfolio Lab is educational software. It is not a trading bot, broker
integration, or regulated financial advisory product.

## Data

The data layer uses the Version 1.8 `provider_adjusted_close` policy for
simulation-compatible provider series. The yfinance loader explicitly requests
`auto_adjust=False` and extracts `Adj Close`; raw `Close` fallback is not used
for analytics. Provider-adjusted prices are treated as adjusted market-price
series, not as official total-return indexes.

Instrument prices are converted into the selected reporting currency before
backtesting, risk analysis, strategy signals, benchmark comparisons, and
defensive-asset logic. Capital, contributions, withdrawals, and transaction
costs are interpreted as nominal amounts in the reporting currency.

FX rates use verified provider-pair mappings and raw FX close observations. The
conversion layer may use the same-date FX observation or the latest earlier FX
observation within a four-calendar-day tolerance. It never uses future FX data,
does not search arbitrary cross-rate paths, and does not model FX spreads,
conversion fees, or intraday execution timing.

API responses distinguish requested calendar dates from effective
market-observation dates. A weekend or holiday request boundary may normalize to
the first real observation on or after the requested start and the last real
observation on or before the requested end. This is not treated as missing
history.

Mixed ETF and crypto calendars are aligned by forward-filling over the union of
observed dates only after each asset's first real observation and only until its
last real observation. Forward-filled values are portfolio-alignment inputs, not
provider observations or raw market data. Excessive internal gaps are rejected as
data-quality issues rather than interpolated.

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

Drawdown recovery analytics distinguish decline duration, recovery duration,
and total underwater duration. Unrecovered drawdowns end at the final available
observation and do not invent a future recovery date.

## Strategies

Strategy signals use only prior observed data before each trade date. They are
educational rules, not predictions, recommendations, or trading instructions.
Volatility targeting does not use leverage, and inverse-volatility weighting is
a simple rule rather than institutional optimization.

In Version 1.8, strategy signals are calculated from reporting-currency prices.
Same-currency nominal results are expected to remain compatible with Version
1.7, while foreign-currency strategy paths may differ because FX movement is
included before signal generation.

## Inflation

Inflation analysis is optional and limited to a fixed annual assumption. It
creates separate real purchasing-power account values and performance wealth
indexes. It does not change nominal account values, nominal time-weighted
returns, transaction costs, contributions, withdrawals, or existing risk
formulas.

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

When genuine requested coverage is unavailable, the API identifies the limiting
instrument and reports its first and last valid observations. It does not
silently shorten simulation ranges. Data-readiness checks surface cache/provider
status before analytics execution, but analytics endpoints still perform their
own validation.

Provider requests use bounded retries only for likely transient failures such as
timeouts, connection problems, rate limits, or temporary upstream failures. There
is no retry or fallback for invalid symbols, unsupported instruments, proxy
series, empty responses, malformed responses, or coverage failures.

See `financial_engine_audit.md` and `financial_engine_spec.md` for the audited
accounting order, formulas, price-basis metadata, and engine-version policy.
