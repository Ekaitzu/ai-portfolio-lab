import type {
  AssetInfo,
  BacktestRequest,
  DataMode,
  InflationMode,
  ReportingCurrency,
  RebalanceFrequency,
} from "@/lib/types";

export const PORTFOLIO_STORAGE_KEY = "ai-portfolio-lab:portfolio-config";
export const PORTFOLIO_SCHEMA_VERSION = 3;

export const LEGACY_SYMBOL_TO_INSTRUMENT_ID: Record<string, string> = {
  SPY: "legacy.us_sp500.spy",
  QQQ: "legacy.us_nasdaq100.qqq",
  GLD: "legacy.gold.gld",
  TLT: "legacy.us_treasury_long.tlt",
  SHY: "legacy.us_treasury_short.shy",
  "BTC-USD": "crypto.bitcoin",
  "ETH-USD": "crypto.ethereum",
};

export const DEFAULT_INSTRUMENT_IDS = [
  "etf.vanguard.ftse_all_world.acc",
  "etf.ishares.core_msci_world.acc",
  "etf.ishares.core_sp500.acc",
  "etf.ishares.global_aggregate_bond_eur_hedged.acc",
];

export type PortfolioConfig = {
  selectedInstrumentIds: string[];
  weights: Record<string, number>;
  startDate: string;
  endDate: string;
  initialCapital: number;
  monthlyContribution: number;
  monthlyWithdrawal: number;
  transactionCostPercent: number;
  rebalanceFrequency: RebalanceFrequency;
  benchmarkInstrumentId: string;
  dataMode: DataMode;
  defensiveInstrumentId: string;
  reportingCurrency: ReportingCurrency;
  inflationMode: InflationMode;
  fixedAnnualInflationRate: number;
};

export type PersistedPortfolioConfig = PortfolioConfig & {
  schemaVersion: typeof PORTFOLIO_SCHEMA_VERSION;
};

export type PortfolioParseResult = {
  config: PortfolioConfig;
  repaired: boolean;
  notice: string | null;
};

export type BuildRequestResult = {
  request: BacktestRequest | null;
  error: string | null;
};

export type ConfiguredResult<T> = {
  fingerprint: string;
  value: T;
};

export const FALLBACK_ASSET_DETAILS: AssetInfo[] = [
  {
    symbol: "etf.vanguard.ftse_all_world.acc",
    friendly_name: "Vanguard FTSE All-World UCITS ETF",
    asset_class: "equity",
    region: "global",
    style: "core global equity",
    purpose: "global equity exposure",
    description: "Broad developed and emerging-market equity ETF.",
    risk_label: "Approximate risk: global stock-market swings",
  },
  {
    symbol: "etf.ishares.core_msci_world.acc",
    friendly_name: "iShares Core MSCI World UCITS ETF",
    asset_class: "equity",
    region: "developed markets",
    style: "core global equity",
    purpose: "developed-market equity exposure",
    description: "Broad developed-market equity ETF.",
    risk_label: "Approximate risk: global stock-market swings",
  },
  {
    symbol: "etf.ishares.core_sp500.acc",
    friendly_name: "iShares Core S&P 500 UCITS ETF",
    asset_class: "equity",
    region: "US",
    style: "US large cap",
    purpose: "US equity exposure",
    description: "S&P 500 UCITS ETF share class.",
    risk_label: "Approximate risk: US stock-market swings",
  },
  {
    symbol: "etf.ishares.global_aggregate_bond_eur_hedged.acc",
    friendly_name: "iShares Core Global Aggregate Bond EUR Hedged",
    asset_class: "bonds",
    region: "global",
    style: "EUR-hedged aggregate bonds",
    purpose: "bond diversification",
    description: "Global aggregate bond ETF hedged to EUR.",
    risk_label: "Approximate risk: interest-rate and credit risk",
  },
  {
    symbol: "etf.ishares.euro_govt_1_3yr.dist",
    friendly_name: "iShares EUR Govt Bond 1-3yr UCITS ETF",
    asset_class: "bonds",
    region: "Eurozone",
    style: "short duration",
    purpose: "defensive bond exposure",
    description: "Short-duration Eurozone government bond ETF.",
    risk_label: "Approximate risk: lower bond price swings",
  },
  {
    symbol: "etc.ishares.physical_gold",
    friendly_name: "iShares Physical Gold ETC",
    asset_class: "real asset",
    region: "global",
    style: "gold",
    purpose: "precious metal exposure",
    description: "Exchange-traded commodity backed by physical gold.",
    risk_label: "Approximate risk: gold and currency price swings",
  },
  {
    symbol: "crypto.bitcoin",
    friendly_name: "Bitcoin",
    asset_class: "crypto",
    region: "global",
    style: "bitcoin",
    purpose: "crypto exposure",
    description: "Bitcoin reference series in US dollars.",
    risk_label: "Approximate risk: very high price swings",
  },
  {
    symbol: "crypto.ethereum",
    friendly_name: "Ethereum",
    asset_class: "crypto",
    region: "global",
    style: "ethereum",
    purpose: "crypto exposure",
    description: "Ethereum reference series in US dollars.",
    risk_label: "Approximate risk: very high price swings",
  },
];

export function createDefaultPortfolioConfig(): PortfolioConfig {
  return {
    selectedInstrumentIds: [...DEFAULT_INSTRUMENT_IDS],
    weights: createEqualWeights(DEFAULT_INSTRUMENT_IDS),
    startDate: "2020-01-01",
    endDate: "2024-12-31",
    initialCapital: 10000,
    monthlyContribution: 0,
    monthlyWithdrawal: 0,
    transactionCostPercent: 0,
    rebalanceFrequency: "none",
    benchmarkInstrumentId: "None",
    dataMode: "auto",
    defensiveInstrumentId: "None",
    reportingCurrency: "EUR",
    inflationMode: "none",
    fixedAnnualInflationRate: 0.02,
  };
}

export function createPersistedPortfolioConfig(
  config: PortfolioConfig,
): PersistedPortfolioConfig {
  return {
    schemaVersion: PORTFOLIO_SCHEMA_VERSION,
    ...config,
  };
}

export function parsePersistedPortfolioConfig(
  rawValue: string | null,
  supportedInstrumentIds = fallbackSupportedInstrumentIds(),
): PortfolioParseResult {
  if (rawValue === null) {
    return { config: createDefaultPortfolioConfig(), repaired: false, notice: null };
  }

  try {
    const value = JSON.parse(rawValue) as unknown;
    if (!isRecord(value)) {
      return repairedDefaults();
    }
    if (value.schemaVersion === 1) {
      return repairPortfolioConfig(
        migrateV2ToV3(migrateV1ToV2(value)),
        supportedInstrumentIds,
        "Saved portfolio settings were migrated to the instrument catalog.",
      );
    }
    if (value.schemaVersion === 2) {
      return repairPortfolioConfig(
        migrateV2ToV3(value),
        supportedInstrumentIds,
        "Saved portfolio settings were updated with reporting-currency defaults.",
      );
    }
    if (value.schemaVersion !== PORTFOLIO_SCHEMA_VERSION) {
      return repairedDefaults();
    }
    return repairPortfolioConfig(value, supportedInstrumentIds);
  } catch {
    return repairedDefaults();
  }
}

export function repairPortfolioConfig(
  value: unknown,
  supportedInstrumentIds = fallbackSupportedInstrumentIds(),
  noticeOverride: string | null = null,
): PortfolioParseResult {
  const defaults = createDefaultPortfolioConfig();
  const source = isRecord(value) ? value : {};
  const supported = new Set(supportedInstrumentIds);
  let repaired = false;

  const selectedInstrumentIds = readStringArray(source.selectedInstrumentIds).filter(
    (instrumentId) => supported.has(instrumentId),
  );
  if (
    selectedInstrumentIds.length !==
    readStringArray(source.selectedInstrumentIds).length
  ) {
    repaired = true;
  }

  const finalInstrumentIds =
    selectedInstrumentIds.length > 0
      ? selectedInstrumentIds
      : defaults.selectedInstrumentIds;
  if (selectedInstrumentIds.length === 0) {
    repaired = true;
  }

  const weightsInputInvalid = !isRecord(source.weights);
  const weights = readWeights(source.weights, finalInstrumentIds);
  const weightTotal = calculateWeightTotal(finalInstrumentIds, weights);
  const weightsNeedRepair =
    finalInstrumentIds.some((instrumentId) => (weights[instrumentId] ?? -1) < 0) ||
    Math.abs(weightTotal - 100) > 0.0001;
  const finalWeights = weightsNeedRepair
    ? createEqualWeights(finalInstrumentIds)
    : Object.fromEntries(
        finalInstrumentIds.map((instrumentId) => [
          instrumentId,
          weights[instrumentId] ?? 0,
        ]),
      );
  repaired = repaired || weightsNeedRepair || weightsInputInvalid;

  const benchmarkInstrumentId = readString(
    source.benchmarkInstrumentId,
    defaults.benchmarkInstrumentId,
  );
  const finalBenchmark =
    benchmarkInstrumentId === "None" || supported.has(benchmarkInstrumentId)
      ? benchmarkInstrumentId
      : "None";
  if (finalBenchmark !== benchmarkInstrumentId) {
    repaired = true;
  }

  const defensiveInstrumentId = readString(
    source.defensiveInstrumentId,
    defaults.defensiveInstrumentId,
  );
  const finalDefensive =
    defensiveInstrumentId === "None" ||
    finalInstrumentIds.includes(defensiveInstrumentId)
      ? defensiveInstrumentId
      : "None";
  if (finalDefensive !== defensiveInstrumentId) {
    repaired = true;
  }

  const config: PortfolioConfig = {
    selectedInstrumentIds: finalInstrumentIds,
    weights: finalWeights,
    startDate: readIsoDate(source.startDate, defaults.startDate),
    endDate: readIsoDate(source.endDate, defaults.endDate),
    initialCapital: readPositiveNumber(source.initialCapital, defaults.initialCapital),
    monthlyContribution: readNonNegativeNumber(
      source.monthlyContribution,
      defaults.monthlyContribution,
    ),
    monthlyWithdrawal: readNonNegativeNumber(
      source.monthlyWithdrawal,
      defaults.monthlyWithdrawal,
    ),
    transactionCostPercent: readNonNegativeNumber(
      source.transactionCostPercent,
      defaults.transactionCostPercent,
    ),
    rebalanceFrequency: readRebalanceFrequency(
      source.rebalanceFrequency,
      defaults.rebalanceFrequency,
    ),
    benchmarkInstrumentId: finalBenchmark,
    dataMode: readDataMode(source.dataMode, defaults.dataMode),
    defensiveInstrumentId: finalDefensive,
    reportingCurrency: readReportingCurrency(
      source.reportingCurrency,
      defaults.reportingCurrency,
    ),
    inflationMode: readInflationMode(source.inflationMode, defaults.inflationMode),
    fixedAnnualInflationRate: readFixedInflationRate(
      source.fixedAnnualInflationRate,
      defaults.fixedAnnualInflationRate,
    ),
  };

  repaired =
    repaired ||
    config.startDate !== source.startDate ||
    config.endDate !== source.endDate ||
    config.initialCapital !== source.initialCapital ||
    config.monthlyContribution !== source.monthlyContribution ||
    config.monthlyWithdrawal !== source.monthlyWithdrawal ||
    config.transactionCostPercent !== source.transactionCostPercent ||
    config.rebalanceFrequency !== source.rebalanceFrequency ||
    config.dataMode !== source.dataMode ||
    config.reportingCurrency !== source.reportingCurrency ||
    config.inflationMode !== source.inflationMode ||
    config.fixedAnnualInflationRate !== source.fixedAnnualInflationRate;

  return {
    config,
    repaired: repaired || noticeOverride !== null,
    notice:
      noticeOverride ??
      (repaired
        ? "Some saved portfolio settings were reset because they were no longer valid."
        : null),
  };
}

export function migrateV1ToV2(value: Record<string, unknown>): Record<string, unknown> {
  const selectedSymbols = readStringArray(value.selectedSymbols);
  const selectedInstrumentIds = selectedSymbols
    .map((symbol) => LEGACY_SYMBOL_TO_INSTRUMENT_ID[symbol])
    .filter((instrumentId): instrumentId is string => typeof instrumentId === "string");
  const sourceWeights = isRecord(value.weights) ? value.weights : {};
  const weights = Object.fromEntries(
    selectedSymbols
      .map((symbol) => [LEGACY_SYMBOL_TO_INSTRUMENT_ID[symbol], sourceWeights[symbol]])
      .filter(
        (entry): entry is [string, unknown] =>
          typeof entry[0] === "string" && typeof entry[1] === "number",
      ),
  );
  const benchmarkSymbol = readString(value.benchmarkSymbol, "None");
  const benchmarkInstrumentId =
    benchmarkSymbol === "None"
      ? "None"
      : (LEGACY_SYMBOL_TO_INSTRUMENT_ID[benchmarkSymbol] ?? "None");
  const defensiveSymbol =
    readString(value.defensiveInstrumentId, "None") !== "None"
      ? readString(value.defensiveInstrumentId, "None")
      : readString(value.cashLikeAsset, "None");
  const defensiveInstrumentId =
    defensiveSymbol === "None"
      ? "None"
      : (LEGACY_SYMBOL_TO_INSTRUMENT_ID[defensiveSymbol] ?? "None");

  return {
    ...value,
    schemaVersion: PORTFOLIO_SCHEMA_VERSION,
    selectedInstrumentIds,
    weights,
    benchmarkInstrumentId,
    defensiveInstrumentId,
  };
}

export function migrateV2ToV3(value: Record<string, unknown>): Record<string, unknown> {
  return {
    ...value,
    schemaVersion: PORTFOLIO_SCHEMA_VERSION,
    reportingCurrency: readReportingCurrency(value.reportingCurrency, "EUR"),
    inflationMode: readInflationMode(value.inflationMode, "none"),
    fixedAnnualInflationRate: readFixedInflationRate(
      value.fixedAnnualInflationRate,
      0.02,
    ),
  };
}

export function createEqualWeights(symbols: string[]): Record<string, number> {
  const weight = symbols.length > 0 ? 100 / symbols.length : 0;
  return Object.fromEntries(symbols.map((symbol) => [symbol, weight]));
}

export function calculateWeightTotal(
  selectedInstrumentIds: string[],
  weights: Record<string, number>,
): number {
  return selectedInstrumentIds.reduce(
    (total, instrumentId) => total + (weights[instrumentId] ?? 0),
    0,
  );
}

export function weightsAreValid(
  selectedInstrumentIds: string[],
  weights: Record<string, number>,
): boolean {
  if (selectedInstrumentIds.length === 0) {
    return false;
  }
  if (selectedInstrumentIds.some((instrumentId) => (weights[instrumentId] ?? -1) < 0)) {
    return false;
  }
  return Math.abs(calculateWeightTotal(selectedInstrumentIds, weights) - 100) <= 0.0001;
}

export function addInstrumentToConfig(
  config: PortfolioConfig,
  instrumentId: string,
): PortfolioConfig {
  if (config.selectedInstrumentIds.includes(instrumentId)) {
    return config;
  }
  const selectedInstrumentIds = [...config.selectedInstrumentIds, instrumentId];
  return {
    ...config,
    selectedInstrumentIds,
    weights: {
      ...pickSelectedWeights(config.selectedInstrumentIds, config.weights),
      [instrumentId]: 0,
    },
  };
}

export function removeInstrumentFromConfig(
  config: PortfolioConfig,
  instrumentId: string,
): PortfolioConfig {
  const selectedInstrumentIds = config.selectedInstrumentIds.filter(
    (selected) => selected !== instrumentId,
  );
  return {
    ...config,
    selectedInstrumentIds,
    weights: pickSelectedWeights(selectedInstrumentIds, config.weights),
    defensiveInstrumentId:
      config.defensiveInstrumentId === instrumentId
        ? "None"
        : config.defensiveInstrumentId,
  };
}

export function setEqualWeightsForConfig(config: PortfolioConfig): PortfolioConfig {
  return {
    ...config,
    weights: createEqualWeights(config.selectedInstrumentIds),
  };
}

export function normalizeWeightsForConfig(config: PortfolioConfig): PortfolioConfig {
  const selectedInstrumentIds = config.selectedInstrumentIds;
  const positiveWeights = selectedInstrumentIds.map((instrumentId) =>
    Math.max(0, config.weights[instrumentId] ?? 0),
  );
  const total = positiveWeights.reduce((sum, weight) => sum + weight, 0);
  if (total <= 0) {
    return config;
  }

  return {
    ...config,
    weights: Object.fromEntries(
      selectedInstrumentIds.map((instrumentId, index) => [
        instrumentId,
        (positiveWeights[index] / total) * 100,
      ]),
    ),
  };
}

export function clearWeightsForConfig(config: PortfolioConfig): PortfolioConfig {
  return {
    ...config,
    weights: Object.fromEntries(
      config.selectedInstrumentIds.map((instrumentId) => [instrumentId, 0]),
    ),
  };
}

export function setInstrumentWeightForConfig(
  config: PortfolioConfig,
  instrumentId: string,
  weight: number,
): PortfolioConfig {
  if (!config.selectedInstrumentIds.includes(instrumentId)) {
    return config;
  }
  return {
    ...config,
    weights: {
      ...pickSelectedWeights(config.selectedInstrumentIds, config.weights),
      [instrumentId]: Number.isFinite(weight) ? Math.max(0, weight) : 0,
    },
  };
}

export function buildBacktestRequest(config: PortfolioConfig): BuildRequestResult {
  if (config.selectedInstrumentIds.length === 0) {
    return { request: null, error: "Choose at least one asset." };
  }
  if (!weightsAreValid(config.selectedInstrumentIds, config.weights)) {
    return {
      request: null,
      error: "Weights must total 100% before running a simulation.",
    };
  }
  if (config.startDate >= config.endDate) {
    return { request: null, error: "Start date must be before end date." };
  }
  if (config.initialCapital <= 0) {
    return { request: null, error: "Initial amount must be greater than zero." };
  }

  return {
    request: {
      instrument_ids: config.selectedInstrumentIds,
      start_date: config.startDate,
      end_date: config.endDate,
      weights: Object.fromEntries(
        config.selectedInstrumentIds.map((instrumentId) => [
          instrumentId,
          (config.weights[instrumentId] ?? 0) / 100,
        ]),
      ),
      initial_capital: config.initialCapital,
      monthly_contribution: config.monthlyContribution,
      monthly_withdrawal: config.monthlyWithdrawal,
      rebalance_frequency: config.rebalanceFrequency,
      transaction_cost_rate: config.transactionCostPercent / 100,
      benchmark_instrument_id:
        config.benchmarkInstrumentId === "None" ? null : config.benchmarkInstrumentId,
      data_mode: config.dataMode,
      reporting_currency: config.reportingCurrency,
      inflation_mode: config.inflationMode,
      fixed_annual_inflation_rate:
        config.inflationMode === "fixed_assumption"
          ? config.fixedAnnualInflationRate
          : null,
    },
    error: null,
  };
}

export function createConfigFingerprint(config: PortfolioConfig): string {
  const normalized = {
    selectedInstrumentIds: [...config.selectedInstrumentIds].sort(),
    weights: Object.fromEntries(
      Object.entries(config.weights)
        .sort(([left], [right]) => left.localeCompare(right))
        .map(([symbol, weight]) => [symbol, roundForFingerprint(weight)]),
    ),
    startDate: config.startDate,
    endDate: config.endDate,
    initialCapital: roundForFingerprint(config.initialCapital),
    monthlyContribution: roundForFingerprint(config.monthlyContribution),
    monthlyWithdrawal: roundForFingerprint(config.monthlyWithdrawal),
    transactionCostPercent: roundForFingerprint(config.transactionCostPercent),
    rebalanceFrequency: config.rebalanceFrequency,
    benchmarkInstrumentId: config.benchmarkInstrumentId,
    dataMode: config.dataMode,
    defensiveInstrumentId: config.defensiveInstrumentId,
    reportingCurrency: config.reportingCurrency,
    inflationMode: config.inflationMode,
    fixedAnnualInflationRate: roundForFingerprint(config.fixedAnnualInflationRate),
  };
  return JSON.stringify(normalized);
}

export function resultIsCurrent<T>(
  result: ConfiguredResult<T> | null,
  currentFingerprint: string,
): boolean {
  return result !== null && result.fingerprint === currentFingerprint;
}

export function assetLabel(asset: AssetInfo | undefined, symbol: string): string {
  return asset ? asset.friendly_name : symbol;
}

function repairedDefaults(): PortfolioParseResult {
  return {
    config: createDefaultPortfolioConfig(),
    repaired: true,
    notice: "Saved portfolio settings could not be used, so safe defaults were restored.",
  };
}

function fallbackSupportedInstrumentIds(): string[] {
  return FALLBACK_ASSET_DETAILS.map((asset) => asset.symbol);
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function readStringArray(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }
  return value.filter((item): item is string => typeof item === "string" && item !== "");
}

function readWeights(
  value: unknown,
  selectedInstrumentIds: string[],
): Record<string, number> {
  if (!isRecord(value)) {
    return createEqualWeights(selectedInstrumentIds);
  }
  return Object.fromEntries(
    selectedInstrumentIds.map((instrumentId) => {
      const weight = value[instrumentId];
      return [
        instrumentId,
        typeof weight === "number" && Number.isFinite(weight) ? weight : 0,
      ];
    }),
  );
}

function pickSelectedWeights(
  selectedInstrumentIds: string[],
  weights: Record<string, number>,
): Record<string, number> {
  return Object.fromEntries(
    selectedInstrumentIds.map((instrumentId) => [
      instrumentId,
      Number.isFinite(weights[instrumentId]) ? Math.max(0, weights[instrumentId]) : 0,
    ]),
  );
}

function readString(value: unknown, fallback: string): string {
  return typeof value === "string" && value !== "" ? value : fallback;
}

function readIsoDate(value: unknown, fallback: string): string {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    return fallback;
  }
  const timestamp = Date.parse(`${value}T00:00:00Z`);
  return Number.isNaN(timestamp) ? fallback : value;
}

function readPositiveNumber(value: unknown, fallback: number): number {
  return typeof value === "number" && Number.isFinite(value) && value > 0
    ? value
    : fallback;
}

function readNonNegativeNumber(value: unknown, fallback: number): number {
  return typeof value === "number" && Number.isFinite(value) && value >= 0
    ? value
    : fallback;
}

function readRebalanceFrequency(
  value: unknown,
  fallback: RebalanceFrequency,
): RebalanceFrequency {
  return value === "none" ||
    value === "monthly" ||
    value === "quarterly" ||
    value === "yearly"
    ? value
    : fallback;
}

function readDataMode(value: unknown, fallback: DataMode): DataMode {
  if (value === "cache") {
    return "cache_only";
  }
  if (value === "demo") {
    return "auto";
  }
  return value === "auto" || value === "live" || value === "cache_only"
    ? value
    : fallback;
}

function readReportingCurrency(
  value: unknown,
  fallback: ReportingCurrency,
): ReportingCurrency {
  return value === "EUR" || value === "USD" || value === "GBP" ? value : fallback;
}

function readInflationMode(value: unknown, fallback: InflationMode): InflationMode {
  return value === "none" || value === "fixed_assumption" ? value : fallback;
}

function readFixedInflationRate(value: unknown, fallback: number): number {
  return typeof value === "number" &&
    Number.isFinite(value) &&
    value > -1 &&
    value <= 0.5
    ? value
    : fallback;
}

function roundForFingerprint(value: number): number {
  return Math.round(value * 1_000_000) / 1_000_000;
}
