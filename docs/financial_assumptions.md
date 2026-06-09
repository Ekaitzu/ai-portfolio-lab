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

Future financial features must document assumptions clearly and include tests
for calculation behavior.
