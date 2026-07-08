# Financial Engine Audit

Version: 1.8.0 compatibility note

Financial engine version: 1.1.0

Formula spec version: 1.1

Price policy version: 1.0

Currency policy version: 1.0

Inflation policy version: 1.0

## Market-Data Inputs

The live provider boundary is isolated in `src/ai_portfolio_lab/data/loaders.py`.
The current provider is yfinance, treated as a third-party market-data
interface rather than an official issuer or exchange source.

The loader calls:

```text
yf.download(
    tickers=list(symbols),
    start=start,
    end=end,
    interval="1d",
    auto_adjust=False,
    progress=False,
    group_by="column",
    threads=True,
)
```

Version 1.7 requires explicit `Adj Close` extraction under the
`provider_adjusted_close` policy. Raw `Close` fallback is no longer accepted.
If `Adj Close` is missing, the loader raises an adjusted-price data error and
the API does not run analytics with raw closing prices.

The engine consumes a wide price frame:

- index: timezone-naive `DatetimeIndex` named `date`;
- columns: selected provider symbols or stable instrument IDs after resolution;
- values: positive floats from provider-adjusted close observations or aligned
  portfolio inputs derived from those observations.

Provider-adjusted prices are not described as legally guaranteed total-return
indexes. They are provider-adjusted market-price series intended to reflect
splits and cash distributions in the historical price path. The engine does not
add cash dividends separately, which prevents double-counting when adjusted
prices already include distribution effects.

Crypto series use the same required provider field in the current yfinance
path. The catalog and provenance still distinguish cryptoasset series from
exchange-listed instruments for coverage and gap checks.

## Cache And Provenance

Cache CSV files have sidecar JSON metadata. Version 1.7 cache metadata includes:

- cache format version;
- provider and interval;
- normalized requested provider symbols;
- requested and actual date ranges;
- original provider retrieval timestamp;
- price-series semantics;
- price policy version;
- selected price field;
- adjustment basis;
- distribution-adjusted flag;
- split-adjusted flag;
- series kind;
- validation and alignment policy;
- per-series instrument/listing/provider/currency identity and observation
  counts.

Cache entries missing this metadata or created under an incompatible price
policy are unverifiable. In `auto` or `live` mode they are bypassed and the
provider is contacted. In `cache_only` mode they fail with a typed cache or
price-basis error. Cache freshness semantics from Version 1.3 to 1.5 are
unchanged.

## Portfolio Accounting

The backtest engine uses fractional shares and close-price execution on the
dates present in the already validated price frame.

Actual event order in the current implementation:

1. On the first date, allocate initial capital to the target weights at that
   date's close.
2. Record first end-of-day portfolio value, realized weights, transactions, and
   initial period return.
3. For each later date, value existing shares at current close before cash
   flows or trades.
4. Determine scheduled monthly contribution and withdrawal for first available
   dates of later calendar months.
5. Determine whether the date is a scheduled rebalance or strategy schedule
   date.
6. If a rebalance or schedule trade is due, apply net external flow
   conceptually and make one trade set toward the target weights.
7. If no rebalance is due, invest contributions by current target weights and
   process withdrawals pro rata.
8. Transaction costs are deducted inside trade sizing and logged per
   transaction.
9. Update shares from end-of-day asset values and current prices.
10. Record closing account value, realized weights, transactions, and
    time-weighted period return.

The return formula excludes external contributions and withdrawals:

```text
investment_return_t = (end_value_t - net_external_flow_t) / previous_value - 1
```

Transaction costs remain inside `end_value_t`, so they are performance drag,
not external cash flow.

## Return And Risk Audit

Asset returns use simple percentage returns from cleaned price frames:

```text
P_t / P_(t-1) - 1
```

Monthly asset returns resample prices to month end with the last available
observation and compound simple returns.

Portfolio metrics use the `BacktestResult.returns` time-weighted return series,
not raw account value. External cash flows therefore do not inflate CAGR or
reset drawdowns. Transaction costs remain included as investment drag.

Drawdown views use the time-weighted return wealth index with an initial
baseline of 1.0. This prevents a first negative return from being treated as a
new peak. Version 1.7 corrected portfolio-level max drawdown to use the same
initial baseline convention.

The risk dashboard drawdown series, max drawdown period, and top drawdown
periods are built from time-weighted returns. They are not based on raw account
values that include deposits or withdrawals.

## Numerical Integrity Findings

Found and corrected:

- Portfolio metric max drawdown did not include the initial baseline, so a first
  negative return could be reported as zero drawdown. Version 1.7 corrects this
  to match the risk drawdown calculation.
- The loader previously allowed raw `Close` fallback when `Adj Close` was
  unavailable. Version 1.7 rejects that fallback under the explicit adjusted
  price policy.

Preserved:

- Backtest cash-flow treatment;
- transaction-cost accounting;
- rebalancing and strategy schedules;
- CAGR, volatility, Sharpe, Sortino, Calmar, and annual-return formulas except
  where they depend on the corrected max-drawdown input;
- data-readiness coverage policy;
- cache freshness policy.

## Version 1.8 Compatibility Note

Same-currency nominal backtests, risk analytics, and strategies preserve the
Version 1.7 financial formulas and accounting behavior. Foreign-currency
backtests, risk analytics, and strategy signals may intentionally differ because
native prices are converted into the selected reporting currency before returns,
signals, valuations, benchmark comparisons, and defensive-asset behavior.

Inflation-enabled views never change nominal outputs. Real account value and
real performance wealth index are separate purchasing-power outputs built from
the nominal account value and nominal time-weighted performance wealth index.
