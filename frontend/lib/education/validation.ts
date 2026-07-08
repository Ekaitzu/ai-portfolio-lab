import type { StrategyType } from "../types";

export const DISPLAYED_METRIC_IDS = [
  "final_value",
  "cagr",
  "annualized_volatility",
  "max_drawdown",
  "sharpe_ratio",
  "sortino_ratio",
  "calmar_ratio",
  "annual_returns",
  "drawdown_recovery",
  "rolling_volatility",
  "rolling_correlation",
  "concentration",
  "stress_test_impact",
  "transaction_count",
  "real_return",
  "total_contributions",
  "total_withdrawals",
  "financial_engine_version",
] as const;

export const SUPPORTED_STRATEGY_TYPES: StrategyType[] = [
  "buy-and-hold",
  "periodic-rebalance",
  "momentum-12m",
  "trend-following",
  "volatility-targeting",
  "inverse-volatility",
];

export const DISPLAYED_PARAMETER_IDS = [
  "momentum_lookback",
  "momentum_top_n",
  "trend_window",
  "volatility_window",
  "volatility_target",
  "defensive_holding",
  "strategy_frequency",
  "risk_lookback_window",
  "difficult_period_count",
  "data_mode",
  "transaction_cost_rate",
  "monthly_withdrawal",
  "comparison_asset",
] as const;

export const PROHIBITED_EDUCATION_PHRASES = [
  "best strategy",
  "optimal strategy",
  "guaranteed",
  "safe investment",
  "recommended strategy",
  "superior returns",
  "will outperform",
  "buy this",
  "sell this",
] as const;
