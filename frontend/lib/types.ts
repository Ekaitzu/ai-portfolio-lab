export type RebalanceFrequency = "none" | "monthly" | "quarterly" | "yearly";
export type DataMode = "auto" | "live" | "cache_only";
export type ActualDataSource = "live" | "cache";
export type ApiErrorCode =
  | "BAD_REQUEST"
  | "CACHE_MISS"
  | "CACHE_CORRUPT"
  | "PROVIDER_UNAVAILABLE"
  | "PROVIDER_DATA_UNUSABLE"
  | "HISTORICAL_COVERAGE_UNAVAILABLE"
  | "START_COVERAGE_UNAVAILABLE"
  | "END_COVERAGE_UNAVAILABLE"
  | "NO_COMMON_EFFECTIVE_RANGE"
  | "INSUFFICIENT_OBSERVATIONS"
  | "PROVIDER_TIMEOUT"
  | "PROVIDER_RATE_LIMIT"
  | "PROVIDER_TEMPORARY_FAILURE"
  | "INVALID_EXACT_SERIES"
  | "CACHE_METADATA_MISMATCH"
  | "UNSUPPORTED_CALENDAR_MAPPING"
  | "UNKNOWN_INSTRUMENT"
  | "INSTRUMENT_HISTORY_UNAVAILABLE"
  | "MIXED_IDENTIFIER_MODES"
  | "INVALID_INSTRUMENT_WEIGHTS"
  | "INVALID_AUXILIARY_INSTRUMENT"
  | "VALIDATION_ERROR"
  | "UNKNOWN_ERROR";

export type ApiErrorResponse = {
  detail?:
    | string
    | {
        code?: string;
        message?: string;
        retryable?: boolean;
        recovery_action?: string;
      }
    | Array<{ msg?: string } | Record<string, unknown>>;
};

export type AssetsResponse = {
  assets: string[];
  asset_details?: AssetInfo[];
  asset_details_by_instrument?: InstrumentInfo[];
};

export type AssetInfo = {
  symbol: string;
  friendly_name: string;
  asset_class: string;
  region: string;
  style: string;
  purpose: string;
  description: string;
  risk_label: string;
};

export type InstrumentInfo = {
  id: string;
  exposure_id: string;
  legal_name: string;
  short_name: string;
  isin: string | null;
  vehicle_type: string;
  provider_name: string;
  domicile: string | null;
  ucits: boolean | null;
  base_currency: string | null;
  share_class_currency: string | null;
  income_policy: string | null;
  replication_method: string | null;
  currency_hedged: boolean | null;
  ongoing_cost_percent: number | null;
  inception_date: string | null;
  official_product_url: string | null;
  metadata_verified_at: string | null;
  verification_status: string;
  is_core_instrument: boolean;
  core_classification: string;
  available_for_portfolio: boolean;
  available_as_benchmark: boolean;
  available_as_defensive_asset: boolean;
  exposure: {
    id: string;
    display_name: string;
    short_description: string;
    asset_class: string;
    subcategory: string;
    geographic_scope: string;
    index_name: string | null;
    is_core_exposure: boolean;
  };
  listings: InstrumentListing[];
  historical_series: HistoricalSeriesInfo;
};

export type InstrumentListing = {
  id: string;
  exchange_name: string;
  exchange_code: string | null;
  ticker: string;
  trading_currency: string;
  data_provider: string;
  data_provider_symbol: string;
  is_preferred_data_listing: boolean;
  listing_verified_at: string | null;
  verification_status: string;
  source_note: string | null;
};

export type HistoricalSeriesInfo = {
  series_type: string;
  data_provider: string | null;
  provider_symbol: string | null;
  exact_instrument_history: boolean;
  proxy_explanation: string | null;
  available_for_simulation: boolean;
  price_basis: string | null;
  verified_at: string | null;
  verification_status: string;
  verification_method: string | null;
};

export type InstrumentsResponse = {
  instruments: InstrumentInfo[];
};

export type BacktestRequest = {
  symbols?: string[];
  instrument_ids?: string[];
  start_date: string;
  end_date: string;
  weights: Record<string, number>;
  initial_capital: number;
  monthly_contribution: number;
  monthly_withdrawal: number;
  rebalance_frequency: RebalanceFrequency;
  transaction_cost_rate: number;
  benchmark_symbol?: string | null;
  benchmark_instrument_id?: string | null;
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

export type DataSourceMetadata = {
  requested_mode: DataMode;
  actual_source: ActualDataSource;
  provider: string | null;
  cache_hit: boolean;
  retrieved_at: string;
  requested_symbols: string[];
  returned_symbols: string[];
  requested_instrument_ids: string[];
  returned_instrument_ids: string[];
  instrument_mappings: InstrumentMapping[];
  requested_start_date: string;
  requested_end_date: string;
  actual_start_date: string | null;
  actual_end_date: string | null;
  effective_start_date: string | null;
  effective_end_date: string | null;
  price_series_semantics: string;
  adjustment_basis: string;
  validation_policy: string;
  alignment_policy: string | null;
  warnings: string[];
};

export type InstrumentMapping = {
  instrument_id: string;
  listing_id: string | null;
  provider: string;
  provider_symbol: string;
  currency: string | null;
  series_type: string;
  price_series_semantics: string | null;
  adjustment_basis: string | null;
};

export type BacktestResponse = {
  data_mode: DataMode;
  used_demo_data: boolean;
  data_source: DataSourceMetadata;
  portfolio_values: TimeSeriesPoint[];
  returns: TimeSeriesPoint[];
  weights: WeightPoint[];
  transactions: TransactionPoint[];
  metrics: BacktestMetrics;
  annual_returns: AnnualReturnPoint[];
  benchmark_values: TimeSeriesPoint[] | null;
};

export type DataReadinessStatus =
  | "ready_cached"
  | "ready_fetched"
  | "fetch_required"
  | "provider_unavailable"
  | "insufficient_coverage"
  | "invalid_series"
  | "unsupported_instrument"
  | "cache_only_miss"
  | "cache_rejected";

export type DataReadinessRequest = BacktestRequest & {
  fetch_policy: "check_only" | "fetch_if_needed";
  defensive_instrument_id?: string | null;
};

export type DataReadinessRecord = {
  instrument_id: string;
  display_name: string;
  provider: string | null;
  provider_symbol: string | null;
  listing_id: string | null;
  cache_status: string;
  cache_freshness: string;
  requested_start_date: string;
  requested_end_date: string;
  available_start_date: string | null;
  available_end_date: string | null;
  effective_start_date: string | null;
  effective_end_date: string | null;
  earliest_observation: string | null;
  latest_observation: string | null;
  observation_count: number;
  currency: string | null;
  series_type: string | null;
  adjustment_basis: string;
  readiness_status: DataReadinessStatus;
  validation_message: string;
  retryable: boolean;
  recovery_action: string | null;
};

export type DataReadinessResponse = {
  ready: boolean;
  status: string;
  requested_start_date: string;
  requested_end_date: string;
  effective_start_date: string | null;
  effective_end_date: string | null;
  limiting_instrument_id: string | null;
  records: DataReadinessRecord[];
  warnings: string[];
};

export type RiskRequest = BacktestRequest & {
  rolling_window: number;
  top_n_periods: number;
};

export type DrawdownPeriodResponse = {
  start: string;
  trough: string;
  recovery: string | null;
  depth: number;
  duration_days: number;
  recovered: boolean;
};

export type PeriodReturnResponse = {
  period: string;
  value: number;
};

export type StressTestResponse = {
  scenario: string;
  description: string;
  portfolio_impact: number;
};

export type ExposureResponse = {
  group: string;
  weight: number;
};

export type ConcentrationResponse = {
  asset: string;
  weight: number;
  cumulative_weight: number;
};

export type RiskResponse = {
  data_mode: DataMode;
  used_demo_data: boolean;
  data_source: DataSourceMetadata;
  drawdown: TimeSeriesPoint[];
  max_drawdown_period: DrawdownPeriodResponse;
  top_drawdown_periods: DrawdownPeriodResponse[];
  worst_months: PeriodReturnResponse[];
  worst_years: PeriodReturnResponse[];
  rolling_volatility: TimeSeriesPoint[];
  rolling_correlation: TimeSeriesPoint[] | null;
  stress_tests: StressTestResponse[];
  exposure_by_asset_class: ExposureResponse[];
  exposure_by_region: ExposureResponse[];
  exposure_by_style: ExposureResponse[];
  concentration: ConcentrationResponse[];
};

export type StrategyType =
  | "buy-and-hold"
  | "periodic-rebalance"
  | "momentum-12m"
  | "trend-following"
  | "volatility-targeting"
  | "inverse-volatility";

export type StrategyParametersRequest = {
  strategy_type: StrategyType;
  rebalance_frequency: RebalanceFrequency;
  lookback_periods: number;
  top_n: number;
  trend_window: number;
  volatility_window: number;
  target_volatility: number;
  cash_like_asset?: string | null;
  defensive_instrument_id?: string | null;
};

export type StrategyComparisonRequest = BacktestRequest & {
  strategies: StrategyParametersRequest[];
};

export type StrategyComparisonRow = {
  strategy: string;
  final_value: number;
  total_return: number;
  cagr: number;
  annualized_volatility: number;
  max_drawdown: number;
  sharpe_ratio: number;
  sortino_ratio: number;
  calmar_ratio: number;
  transaction_costs: number;
};

export type StrategyRunResponse = {
  strategy_type: StrategyType;
  name: string;
  portfolio_values: TimeSeriesPoint[];
  drawdown: TimeSeriesPoint[];
  metrics: BacktestMetrics;
  transactions: TransactionPoint[];
};

export type StrategyComparisonResponse = {
  data_mode: DataMode;
  used_demo_data: boolean;
  data_source: DataSourceMetadata;
  comparison: StrategyComparisonRow[];
  runs: StrategyRunResponse[];
};
