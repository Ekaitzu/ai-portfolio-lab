import type {
  AssetInfo,
  BacktestRequest,
  DataMode,
  RebalanceFrequency,
} from "@/lib/types";

export const PORTFOLIO_STORAGE_KEY = "ai-portfolio-lab:portfolio-config";
export const PORTFOLIO_SCHEMA_VERSION = 1;

export const DEFAULT_SYMBOLS = ["SPY", "QQQ", "GLD", "TLT"];

export type PortfolioConfig = {
  selectedSymbols: string[];
  weights: Record<string, number>;
  startDate: string;
  endDate: string;
  initialCapital: number;
  monthlyContribution: number;
  monthlyWithdrawal: number;
  transactionCostPercent: number;
  rebalanceFrequency: RebalanceFrequency;
  benchmarkSymbol: string;
  dataMode: DataMode;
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
    symbol: "SPY",
    friendly_name: "Large US companies",
    asset_class: "equity",
    region: "US",
    style: "broad market",
    purpose: "US equities",
    description: "Tracks a broad group of large American companies.",
    risk_label: "Approximate risk: market-like stock swings",
  },
  {
    symbol: "QQQ",
    friendly_name: "US technology and growth companies",
    asset_class: "equity",
    region: "US",
    style: "technology",
    purpose: "growth equities",
    description: "Tracks many large technology-oriented US companies.",
    risk_label: "Approximate risk: higher stock swings",
  },
  {
    symbol: "GLD",
    friendly_name: "Gold",
    asset_class: "gold",
    region: "global",
    style: "commodity",
    purpose: "precious metal exposure",
    description: "Tracks gold prices through an exchange-traded fund.",
    risk_label: "Approximate risk: commodity price swings",
  },
  {
    symbol: "TLT",
    friendly_name: "Long-term US government bonds",
    asset_class: "bonds",
    region: "US",
    style: "long duration",
    purpose: "longer-term bond exposure",
    description: "Tracks long-maturity US Treasury bonds.",
    risk_label: "Approximate risk: sensitive to interest-rate changes",
  },
  {
    symbol: "SHY",
    friendly_name: "Short-term US government bonds",
    asset_class: "bonds",
    region: "US",
    style: "short duration",
    purpose: "defensive bond exposure",
    description: "Tracks short-maturity US Treasury bonds.",
    risk_label: "Approximate risk: lower bond price swings",
  },
  {
    symbol: "BTC-USD",
    friendly_name: "Bitcoin",
    asset_class: "crypto",
    region: "global",
    style: "bitcoin",
    purpose: "crypto exposure",
    description: "Tracks the US dollar price of Bitcoin.",
    risk_label: "Approximate risk: very high price swings",
  },
  {
    symbol: "ETH-USD",
    friendly_name: "Ethereum",
    asset_class: "crypto",
    region: "global",
    style: "ethereum",
    purpose: "crypto exposure",
    description: "Tracks the US dollar price of Ethereum.",
    risk_label: "Approximate risk: very high price swings",
  },
];

export function createDefaultPortfolioConfig(): PortfolioConfig {
  return {
    selectedSymbols: [...DEFAULT_SYMBOLS],
    weights: createEqualWeights(DEFAULT_SYMBOLS),
    startDate: "2020-01-01",
    endDate: "2024-12-31",
    initialCapital: 10000,
    monthlyContribution: 0,
    monthlyWithdrawal: 0,
    transactionCostPercent: 0,
    rebalanceFrequency: "none",
    benchmarkSymbol: "None",
    dataMode: "demo",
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
  supportedSymbols = fallbackSupportedSymbols(),
): PortfolioParseResult {
  if (rawValue === null) {
    return { config: createDefaultPortfolioConfig(), repaired: false, notice: null };
  }

  try {
    const value = JSON.parse(rawValue) as unknown;
    if (!isRecord(value) || value.schemaVersion !== PORTFOLIO_SCHEMA_VERSION) {
      return repairedDefaults();
    }
    return repairPortfolioConfig(value, supportedSymbols);
  } catch {
    return repairedDefaults();
  }
}

export function repairPortfolioConfig(
  value: unknown,
  supportedSymbols = fallbackSupportedSymbols(),
): PortfolioParseResult {
  const defaults = createDefaultPortfolioConfig();
  const source = isRecord(value) ? value : {};
  const supported = new Set(supportedSymbols);
  let repaired = false;

  const selectedSymbols = readStringArray(source.selectedSymbols).filter((symbol) =>
    supported.has(symbol),
  );
  if (selectedSymbols.length !== readStringArray(source.selectedSymbols).length) {
    repaired = true;
  }

  const finalSymbols = selectedSymbols.length > 0 ? selectedSymbols : defaults.selectedSymbols;
  if (selectedSymbols.length === 0) {
    repaired = true;
  }

  const weightsInputInvalid = !isRecord(source.weights);
  const weights = readWeights(source.weights, finalSymbols);
  const weightTotal = calculateWeightTotal(finalSymbols, weights);
  const weightsNeedRepair =
    finalSymbols.some((symbol) => (weights[symbol] ?? -1) < 0) ||
    Math.abs(weightTotal - 100) > 0.0001;
  const finalWeights = weightsNeedRepair
    ? createEqualWeights(finalSymbols)
    : Object.fromEntries(finalSymbols.map((symbol) => [symbol, weights[symbol] ?? 0]));
  repaired = repaired || weightsNeedRepair || weightsInputInvalid;

  const benchmarkSymbol = readString(source.benchmarkSymbol, defaults.benchmarkSymbol);
  const finalBenchmark =
    benchmarkSymbol === "None" || supported.has(benchmarkSymbol)
      ? benchmarkSymbol
      : "None";
  if (finalBenchmark !== benchmarkSymbol) {
    repaired = true;
  }

  const config: PortfolioConfig = {
    selectedSymbols: finalSymbols,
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
    benchmarkSymbol: finalBenchmark,
    dataMode: readDataMode(source.dataMode, defaults.dataMode),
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
    config.dataMode !== source.dataMode;

  return {
    config,
    repaired,
    notice: repaired ? "Some saved portfolio settings were reset because they were no longer valid." : null,
  };
}

export function createEqualWeights(symbols: string[]): Record<string, number> {
  const weight = symbols.length > 0 ? 100 / symbols.length : 0;
  return Object.fromEntries(symbols.map((symbol) => [symbol, weight]));
}

export function calculateWeightTotal(
  selectedSymbols: string[],
  weights: Record<string, number>,
): number {
  return selectedSymbols.reduce((total, symbol) => total + (weights[symbol] ?? 0), 0);
}

export function weightsAreValid(
  selectedSymbols: string[],
  weights: Record<string, number>,
): boolean {
  if (selectedSymbols.length === 0) {
    return false;
  }
  if (selectedSymbols.some((symbol) => (weights[symbol] ?? -1) < 0)) {
    return false;
  }
  return Math.abs(calculateWeightTotal(selectedSymbols, weights) - 100) <= 0.0001;
}

export function buildBacktestRequest(config: PortfolioConfig): BuildRequestResult {
  if (config.selectedSymbols.length === 0) {
    return { request: null, error: "Choose at least one asset." };
  }
  if (!weightsAreValid(config.selectedSymbols, config.weights)) {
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
      symbols: config.selectedSymbols,
      start_date: config.startDate,
      end_date: config.endDate,
      weights: Object.fromEntries(
        config.selectedSymbols.map((symbol) => [
          symbol,
          (config.weights[symbol] ?? 0) / 100,
        ]),
      ),
      initial_capital: config.initialCapital,
      monthly_contribution: config.monthlyContribution,
      monthly_withdrawal: config.monthlyWithdrawal,
      rebalance_frequency: config.rebalanceFrequency,
      transaction_cost_rate: config.transactionCostPercent / 100,
      benchmark_symbol:
        config.benchmarkSymbol === "None" ? null : config.benchmarkSymbol,
      data_mode: config.dataMode,
    },
    error: null,
  };
}

export function createConfigFingerprint(config: PortfolioConfig): string {
  const normalized = {
    selectedSymbols: [...config.selectedSymbols].sort(),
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
    benchmarkSymbol: config.benchmarkSymbol,
    dataMode: config.dataMode,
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

function fallbackSupportedSymbols(): string[] {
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
  selectedSymbols: string[],
): Record<string, number> {
  if (!isRecord(value)) {
    return createEqualWeights(selectedSymbols);
  }
  return Object.fromEntries(
    selectedSymbols.map((symbol) => {
      const weight = value[symbol];
      return [symbol, typeof weight === "number" && Number.isFinite(weight) ? weight : 0];
    }),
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
  return value === "demo" || value === "live" || value === "cache"
    ? value
    : fallback;
}

function roundForFingerprint(value: number): number {
  return Math.round(value * 1_000_000) / 1_000_000;
}
