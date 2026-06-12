export type RebalanceFrequency = "none" | "monthly" | "quarterly" | "yearly";
export type DataMode = "demo" | "live";

export type AssetsResponse = {
  assets: string[];
};

export type BacktestRequest = {
  symbols: string[];
  start_date: string;
  end_date: string;
  weights: Record<string, number>;
  initial_capital: number;
  monthly_contribution: number;
  monthly_withdrawal: number;
  rebalance_frequency: RebalanceFrequency;
  transaction_cost_rate: number;
  benchmark_symbol: string | null;
  data_mode: DataMode;
};

export type TimeSeriesPoint = {
  date: string;
  value: number;
};

export type WeightPoint = {
  date: string;
  weights: Record<string, number>;
};

export type AnnualReturnPoint = {
  year: number;
  value: number;
};

export type TransactionPoint = {
  date: string;
  asset: string;
  trade_value: number;
  shares_delta: number;
  price: number;
  cost: number;
  reason: string;
};

export type BacktestMetrics = {
  cagr: number;
  annualized_volatility: number;
  max_drawdown: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
};

export type BacktestResponse = {
  data_mode: DataMode;
  used_demo_data: boolean;
  portfolio_values: TimeSeriesPoint[];
  returns: TimeSeriesPoint[];
  weights: WeightPoint[];
  transactions: TransactionPoint[];
  metrics: BacktestMetrics;
  annual_returns: AnnualReturnPoint[];
  benchmark_values: TimeSeriesPoint[] | null;
};
