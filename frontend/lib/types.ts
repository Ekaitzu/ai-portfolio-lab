export type RebalanceFrequency = "none" | "monthly" | "quarterly" | "yearly";
export type DataMode = "auto" | "live" | "cache_only";
export type ActualDataSource = "live" | "cache";
export type ReportingCurrency = "EUR" | "USD" | "GBP";
export type InflationMode = "none" | "fixed_assumption";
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
  | "UNSUPPORTED_CURRENCY_CONVERSION"
  | "FX_RATE_UNAVAILABLE"
  | "FX_COVERAGE_INSUFFICIENT"
  | "FX_CURRENCY_MISMATCH"
  | "INCOMPLETE_QUESTIONNAIRE"
  | "INVALID_ANSWER_COMBINATION"
  | "NO_ELIGIBLE_INSTRUMENT_FOR_EXPOSURE"
  | "INVALID_GENERATED_ALLOCATION"
  | "INCOMPATIBLE_CATALOG_VERSION"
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
  reporting_currency?: ReportingCurrency | null;
  inflation_mode: InflationMode;
  fixed_annual_inflation_rate?: number | null;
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
  reporting_currency: ReportingCurrency;
  native_currencies: Record<string, string>;
  fx_conversions: FxConversionMetadata[];
  currency_policy_version: string;
  inflation: InflationProvenance;
  requested_start_date: string;
  requested_end_date: string;
  actual_start_date: string | null;
  actual_end_date: string | null;
  effective_start_date: string | null;
  effective_end_date: string | null;
  price_series_semantics: string;
  price_policy_version: string;
  price_field: string;
  adjustment_basis: string;
  distributions_adjusted: boolean;
  splits_adjusted: boolean;
  series_kind: string;
  financial_engine_version: string;
  formula_spec_version: string;
  validation_policy: string;
  alignment_policy: string | null;
  warnings: string[];
};

export type FxConversionMetadata = {
  source_currency: string;
  reporting_currency: string;
  provider: string | null;
  provider_symbol: string | null;
  numerator_currency: string | null;
  denominator_currency: string | null;
  quote_convention: string | null;
  conversion_method: string;
  inversion_applied: boolean;
  effective_start_date: string | null;
  effective_end_date: string | null;
  max_staleness_calendar_days: number;
  currency_policy_version: string;
};

export type InflationProvenance = {
  inflation_mode: InflationMode;
  fixed_annual_inflation_rate: number | null;
  inflation_policy_version: string;
  purchasing_power_reference_date: string | null;
};

export type InstrumentMapping = {
  instrument_id: string;
  listing_id: string | null;
  provider: string;
  provider_symbol: string;
  currency: string | null;
  series_type: string;
  price_series_semantics: string | null;
  price_policy_version: string | null;
  price_field: string | null;
  adjustment_basis: string | null;
  distributions_adjusted: boolean | null;
  splits_adjusted: boolean | null;
  series_kind: string | null;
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
  real_returns: RealReturnResponse | null;
};

export type RealReturnResponse = {
  real_final_account_value: number;
  nominal_final_account_value: number;
  nominal_cagr: number;
  real_cagr: number;
  purchasing_power_reference_date: string;
  fixed_annual_inflation_rate: number | null;
  inflation_index: TimeSeriesPoint[];
  nominal_performance_wealth_index: TimeSeriesPoint[];
  real_performance_wealth_index: TimeSeriesPoint[];
  real_account_values: TimeSeriesPoint[];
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
  record_type:
    | "instrument_price"
    | "benchmark_price"
    | "defensive_price"
    | "fx_rate";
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
  source_currency: string | null;
  reporting_currency: string | null;
  fx_pair_identity: string | null;
  quote_convention: string | null;
  conversion_method: string | null;
  inversion_applied: boolean | null;
  max_staleness_calendar_days: number | null;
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
  decline_duration_days: number;
  decline_duration_observations: number;
  recovery_duration_days: number | null;
  recovery_duration_observations: number | null;
  total_underwater_days: number;
  total_underwater_observations: number;
  ongoing: boolean;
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

export type BuilderGoal =
  | "long_term_wealth"
  | "retirement"
  | "home_purchase"
  | "capital_preservation"
  | "future_income"
  | "learning";

export type BuilderTimeHorizon =
  | "under_2"
  | "2_to_5"
  | "5_to_10"
  | "10_to_20"
  | "over_20";

export type BuilderLiquidityTiming = "under_2" | "2_to_5" | "over_5" | "unlikely";
export type BuilderEmergencyReserve = "none" | "partial" | "adequate" | "strong";
export type BuilderIncomeStability =
  | "uncertain"
  | "moderately_stable"
  | "stable"
  | "highly_stable_with_buffer";
export type BuilderKnownExpense = "required_soon" | "possible" | "not_expected";
export type BuilderLossCapacity =
  | "major_harm"
  | "difficult_manageable"
  | "uncomfortable"
  | "manageable";
export type BuilderLossReaction =
  | "sell_most"
  | "reduce_risk"
  | "wait"
  | "continue_contributions"
  | "consider_adding";
export type BuilderExperience =
  | "none"
  | "basic_index_funds"
  | "diversified_portfolios"
  | "bonds_factors_strategies"
  | "advanced";
export type BuilderContributionPattern =
  | "one_time"
  | "monthly"
  | "irregular"
  | "combination";
export type BuilderProductPreference =
  | "index_mutual_funds_only"
  | "ucits_etfs_only"
  | "either"
  | "no_preference";
export type BuilderCryptoPreference =
  | "no_crypto"
  | "bitcoin_only"
  | "bitcoin_and_ethereum";

export type PortfolioBuilderRequest = {
  goal: BuilderGoal;
  time_horizon: BuilderTimeHorizon;
  liquidity_timing: BuilderLiquidityTiming;
  emergency_reserve: BuilderEmergencyReserve;
  income_stability: BuilderIncomeStability;
  known_expense: BuilderKnownExpense;
  loss_capacity: BuilderLossCapacity;
  loss_reaction: BuilderLossReaction;
  experience: BuilderExperience;
  contribution_pattern: BuilderContributionPattern;
  product_preference: BuilderProductPreference;
  broad_diversified_only: boolean;
  exclude_thematic_sector: boolean;
  crypto_preference: BuilderCryptoPreference;
};

export type BuilderDimensionAssessment = {
  name: string;
  level: string;
  description: string;
  rule_ids: string[];
};

export type BuilderRuleReason = {
  rule_id: string;
  title: string;
  explanation: string;
};

export type BuilderConstraint = BuilderRuleReason & {
  max_equity_bps: number | null;
  min_defensive_bps: number | null;
  crypto_allowed: boolean;
};

export type BuilderAllocationRange = {
  bucket: string;
  minimum_bps: number;
  maximum_bps: number;
};

export type BuilderAllocationEntry = {
  bucket: string;
  weight_bps: number;
};

export type BuilderInstrumentCandidate = {
  instrument_id: string;
  exposure_bucket: string;
  exposure_id: string;
  legal_name: string;
  short_name: string;
  isin: string | null;
  vehicle_type: string;
  ongoing_cost_percent: number | null;
  available_for_simulation: boolean;
  exact_history: boolean;
  preference_match: boolean;
  reason: string;
};

export type PortfolioBuilderResponse = {
  normalized_answers: PortfolioBuilderRequest;
  dimension_assessments: BuilderDimensionAssessment[];
  triggered_blockers: BuilderConstraint[];
  triggered_caps: BuilderConstraint[];
  warnings: BuilderRuleReason[];
  profile_label: string;
  archetype_id: string | null;
  allocation_ranges: BuilderAllocationRange[];
  selected_allocation_bps: BuilderAllocationEntry[] | null;
  proposed_instruments: BuilderInstrumentCandidate[];
  alternative_instruments: BuilderInstrumentCandidate[];
  reasons: BuilderRuleReason[];
  can_apply: boolean;
  builder_version: string;
  rule_set_version: string;
  catalog_version: string;
  catalog_verified_at: string;
};
