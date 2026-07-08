# Financial Engine Specification

Version: 1.1

Application version: 1.8.0

Financial engine version: 1.1.0

Formula spec version: 1.1

Price policy version: 1.0

Currency policy version: 1.0

Inflation policy version: 1.0

## Price Basis

The current live provider policy is `provider_adjusted_close`.

For yfinance-backed exact market-price series, AI Portfolio Lab requests
`auto_adjust=False` and extracts `Adj Close` explicitly. The selected series is
treated as a provider-adjusted historical market-price path. The engine does not
separately add cash dividends or distributions.

Raw `Close` fallback is not allowed for simulation-compatible series under this
policy.

FX-rate series use a separate policy. The current provider pair mappings use
raw `Close` with:

```text
series_kind = fx_rate
adjustment_basis = raw_fx_close
distributions_adjusted = false
splits_adjusted = false
```

The instrument adjusted-price fallback rules do not apply to FX rates. Missing,
malformed, non-positive, or unusable FX closes still fail validation.

## Reporting Currency

Analytics consume one price frame expressed in the selected reporting currency.
The backend pipeline is:

```text
resolve instrument identities
-> load native adjusted prices
-> validate catalog/listing currencies
-> resolve and load verified FX pairs
-> align FX without lookahead
-> convert prices to reporting currency
-> call existing analytics engines
```

The canonical conversion rate is:

```text
FX_(source->reporting,t) = reporting currency units per one source unit
converted_price_t = native_price_t * FX_(source->reporting,t)
```

Verified inverse pairs are inverted explicitly from catalogued orientation.
There is no runtime inference from provider-symbol spelling and no multi-hop FX
graph in Version 1.8.

FX alignment never uses future observations. On each valuation date it uses the
same-date FX observation when present, otherwise the latest earlier genuine FX
observation. `MAX_FX_STALENESS_CALENDAR_DAYS` is 4. This is an end-of-day
historical valuation convention; local market closes and FX closes may not be
perfectly time-synchronized.

Strategy signals and portfolio valuation are calculated from prices expressed in
the selected reporting currency. This applies to momentum, trend following,
volatility targeting, inverse-volatility allocation, benchmark comparisons, and
defensive-asset behavior. Same-currency nominal strategy results remain
compatible with Version 1.7; foreign-currency strategy signals and results may
intentionally differ because FX movement is part of the reporting-currency
price path.

## Asset Returns

For a cleaned price frame and one asset price `P_t`, daily simple return is:

```text
r_t = P_t / P_(t-1) - 1
```

Missing first return rows are dropped by data-return helpers. Portfolio
backtests record an initial period return from the first allocation date.

## Portfolio Accounting

The engine uses fractional shares and deterministic close-price execution.

Initial date:

```text
target_value_i = initial_capital * target_weight_i after transaction costs
shares_i = target_value_i / price_i
portfolio_value_0 = sum(target_value_i)
return_0 = portfolio_value_0 / initial_capital - 1
```

For later dates:

```text
pre_event_value_t = sum(shares_(t-1,i) * price_(t,i))
net_external_flow_t = contribution_t - withdrawal_t
end_value_t = value after scheduled trades and transaction costs
investment_return_t = (end_value_t - net_external_flow_t) / portfolio_value_(t-1) - 1
```

External contributions and withdrawals affect account value and trades, but they
are excluded from investment performance returns. Transaction costs reduce
`end_value_t` and therefore remain performance drag.

## Time-Weighted Return And Wealth Index

The portfolio return series is the engine's time-weighted simple return series.
The wealth index uses:

```text
wealth_t = product(1 + return_t)
```

Risk drawdowns include an internal initial baseline of `1.0` before the first
return observation.

## CAGR

CAGR is calculated from the final time-weighted wealth index value and calendar
elapsed years:

```text
elapsed_years = (end_date - start_date).days / 365.25
cagr = final_wealth ** (1 / elapsed_years) - 1
```

If there are fewer than two observations, elapsed years are non-positive, or
final wealth is non-positive, documented edge-case guards apply.

External contributions and withdrawals are excluded because the input is the
time-weighted return series.

## Annualized Volatility

Volatility uses sample standard deviation of the time-weighted return series:

```text
annualized_volatility = std(returns, ddof=1) * sqrt(annualization_periods)
```

The default annualization period count is 252.

## Sharpe Ratio

The annual risk-free rate is converted to a per-period rate:

```text
periodic_rf = (1 + risk_free_rate) ** (1 / annualization_periods) - 1
annualized_excess = mean(returns - periodic_rf) * annualization_periods
sharpe = annualized_excess / annualized_volatility
```

If annualized volatility is zero, the ratio returns `0.0`.

## Sortino Ratio

Sortino uses downside returns after subtracting periodic risk-free rate:

```text
downside = min(returns - periodic_rf, 0)
downside_deviation = sqrt(mean(downside ** 2)) * sqrt(annualization_periods)
sortino = annualized_excess / downside_deviation
```

If downside deviation is zero, the ratio returns `0.0`.

## Maximum Drawdown

Drawdown uses the time-weighted wealth index and an initial baseline:

```text
wealth_with_baseline = [1.0] + wealth
drawdown_t = wealth_t / running_peak_t - 1
max_drawdown = min(drawdown)
```

Drawdown is negative or zero.

## Drawdown Recovery

A drawdown period starts at the prior peak, reaches a trough, and recovers on
the first later observation whose wealth index reaches or exceeds the prior
peak.

Version 1.7 exposes:

- decline duration: peak to trough;
- recovery duration: trough to recovery;
- total underwater duration: peak to recovery, or peak to final observation if
  unrecovered;
- calendar-day and observation-count forms;
- `ongoing=true` when recovery has not occurred.

## Calmar Ratio

Calmar uses:

```text
calmar = cagr / abs(max_drawdown)
```

If max drawdown is zero, Calmar returns `0.0`.

## Annual Returns

Annual returns compound time-weighted returns by calendar year:

```text
annual_return_y = product(1 + returns in year y) - 1
```

## Rebalancing

Scheduled rebalance dates are the first available price dates after the initial
monthly, quarterly, or yearly period. Strategy schedules also trade only on
dates present in the price index.

On a rebalance date, the engine applies the net external flow conceptually and
then trades once toward target weights. Fractional shares are allowed.

Transaction cost per trade is:

```text
abs(trade_value) * transaction_cost_rate
```

## Benchmark

Benchmark values are simulated as a separate 100 percent allocation to the
selected benchmark asset using the same initial capital, cash-flow assumptions,
and transaction-cost rate. They are normalized as account values, not as an
independent benchmark index.

## Inflation And Real Outputs

Version 1.8 supports `none` and `fixed_assumption` inflation modes only. Fixed
inflation uses:

```text
inflation_index_t = (1 + annual_rate) ** (days_since_effective_start / 365.25)
```

The inflation index is exactly `1.0` on the effective analysis start. Nominal
outputs are unchanged when inflation is enabled.

The real performance wealth index is:

```text
real_performance_wealth_index_t = nominal_performance_wealth_index_t / inflation_index_t
```

The real account value is:

```text
real_account_value_t = nominal_account_value_t / inflation_index_t
```

Real CAGR is calculated from the real performance wealth index, not from account
value containing external cash flows. Version 1.8 does not add real volatility,
real Sharpe, real Sortino, real Calmar, or real drawdown.
