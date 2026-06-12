# Financial Assumptions

AI Portfolio Lab is educational software. It is not a trading bot, broker
integration, or regulated financial advisory product.

Version 0.2 calculates simple returns from adjusted price data but does not
calculate portfolio metrics or advice. Mixed ETF and crypto calendars are
aligned by forward-filling over the union of observed dates, which can affect
later daily return, correlation, and volatility analysis.

Version 0.3 adds a simplified close-price backtesting model with fractional
shares. It excludes external contributions and withdrawals from time-weighted
returns, includes transaction costs as performance drag, and does not model
taxes, slippage, bid/ask spreads, cash interest, or real broker execution.

Version 0.4 displays those assumptions in Streamlit. Its drawdown chart is built
from time-weighted backtest returns, not raw account values, so contributions
and withdrawals do not distort the visualization.

Version 0.5 extends risk views using time-weighted returns for drawdowns, worst
periods, and rolling portfolio risk. Stress scenarios are deterministic shocks,
not forecasts. Exposure metadata is approximate and educational.

Version 0.6 adds simple strategy comparisons. Strategy signals use only prior
observed data before the trade date, but they are educational rules rather than
predictions, recommendations, or trading instructions.

Version 0.7 changes presentation only. It improves navigation, copy, and
dashboard layout while preserving existing data, backtesting, risk, strategy,
and metric assumptions.

Future financial features must document assumptions clearly and include tests
for calculation behavior.
