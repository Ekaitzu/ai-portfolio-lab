import {
  calculateWeightTotal,
  weightsAreValid,
  type PortfolioConfig,
} from "./portfolio-state";
import type { InstrumentInfo } from "./types";

export const ALL_FILTER_VALUE = "all";

export type HistoryAvailabilityFilter = "simulation";
export type CatalogScopeFilter = "core" | "all";

export type PortfolioBuilderFilters = {
  query: string;
  catalogScope: CatalogScopeFilter;
  category: string;
  assetClass: string;
  vehicleType: string;
  region: string;
  currency: string;
  exchange: string;
  incomePolicy: string;
  historyAvailability: HistoryAvailabilityFilter;
};

export type InstrumentCategory = {
  id: string;
  label: string;
  description: string;
  count: number;
};

export type AllocationBreakdownRow = {
  group: string;
  weight: number;
};

const CATEGORY_COPY: Record<string, Omit<InstrumentCategory, "count">> = {
  "core-equity": {
    id: "core-equity",
    label: "Core equity",
    description: "Broad stock-market building blocks.",
  },
  "regional-equity": {
    id: "regional-equity",
    label: "Regional equity",
    description: "Single-region or market-specific equity exposure.",
  },
  "specialist-equity": {
    id: "specialist-equity",
    label: "Specialist equity",
    description: "Sector, factor, growth, or thematic equity exposure.",
  },
  bonds: {
    id: "bonds",
    label: "Bonds",
    description: "Government, aggregate, corporate, and duration exposure.",
  },
  "defensive-cash-like": {
    id: "defensive-cash-like",
    label: "Cash-like / defensive",
    description: "Short-duration holdings used as defensive sleeves.",
  },
  "real-assets": {
    id: "real-assets",
    label: "Real assets",
    description: "Gold, commodities, and listed real-estate exposure.",
  },
  crypto: {
    id: "crypto",
    label: "Cryptoassets",
    description: "High-variation digital asset reference series.",
  },
  other: {
    id: "other",
    label: "Other",
    description: "Catalog entries that do not fit the main groups.",
  },
};

const CATEGORY_ORDER: Array<keyof typeof CATEGORY_COPY> = [
  "core-equity",
  "regional-equity",
  "specialist-equity",
  "bonds",
  "defensive-cash-like",
  "real-assets",
  "crypto",
  "other",
];

export function createDefaultBuilderFilters(): PortfolioBuilderFilters {
  return {
    query: "",
    catalogScope: "core",
    category: ALL_FILTER_VALUE,
    assetClass: ALL_FILTER_VALUE,
    vehicleType: ALL_FILTER_VALUE,
    region: ALL_FILTER_VALUE,
    currency: ALL_FILTER_VALUE,
    exchange: ALL_FILTER_VALUE,
    incomePolicy: ALL_FILTER_VALUE,
    historyAvailability: "simulation",
  };
}

export function getInstrumentCategoryId(instrument: InstrumentInfo): string {
  const assetClass = instrument.exposure.asset_class;
  const subcategory = instrument.exposure.subcategory.toLowerCase();
  if (assetClass === "cryptoasset") {
    return "crypto";
  }
  if (assetClass === "real_asset") {
    return "real-assets";
  }
  if (assetClass === "cash_like") {
    return "defensive-cash-like";
  }
  if (assetClass === "fixed_income") {
    return "bonds";
  }
  if (assetClass === "equity") {
    if (subcategory.includes("core global")) {
      return "core-equity";
    }
    if (subcategory.includes("sector") || subcategory.includes("factor") || subcategory.includes("thematic") || subcategory.includes("growth")) {
      return "specialist-equity";
    }
    return "regional-equity";
  }
  return "other";
}

export function buildInstrumentCategories(
  instruments: InstrumentInfo[],
): InstrumentCategory[] {
  const counts = new Map<string, number>();
  for (const instrument of instruments) {
    const categoryId = getInstrumentCategoryId(instrument);
    counts.set(categoryId, (counts.get(categoryId) ?? 0) + 1);
  }
  return CATEGORY_ORDER.map((categoryId) => ({
    ...CATEGORY_COPY[categoryId],
    count: counts.get(categoryId) ?? 0,
  })).filter((category) => category.count > 0);
}

export function filterBuilderInstruments(
  instruments: InstrumentInfo[],
  filters: PortfolioBuilderFilters,
): InstrumentInfo[] {
  const query = filters.query.trim().toLowerCase();
  return instruments.filter((instrument) => {
    const preferredListing = getPreferredListing(instrument);
    return (
      instrument.available_for_portfolio &&
      (query === "" || instrumentBuilderSearchText(instrument).includes(query)) &&
      (filters.catalogScope === "all" ||
        (instrument.is_core_instrument && instrument.available_for_portfolio)) &&
      (filters.category === ALL_FILTER_VALUE ||
        getInstrumentCategoryId(instrument) === filters.category) &&
      (filters.assetClass === ALL_FILTER_VALUE ||
        instrument.exposure.asset_class === filters.assetClass) &&
      (filters.vehicleType === ALL_FILTER_VALUE ||
        instrument.vehicle_type === filters.vehicleType) &&
      (filters.region === ALL_FILTER_VALUE ||
        instrument.exposure.geographic_scope === filters.region) &&
      (filters.currency === ALL_FILTER_VALUE ||
        preferredListing?.trading_currency === filters.currency ||
        instrument.share_class_currency === filters.currency) &&
      (filters.exchange === ALL_FILTER_VALUE ||
        preferredListing?.exchange_name === filters.exchange) &&
      (filters.incomePolicy === ALL_FILTER_VALUE ||
        instrument.income_policy === filters.incomePolicy) &&
      filters.historyAvailability === "simulation"
    );
  });
}

export function getPreferredListing(
  instrument: InstrumentInfo,
): InstrumentInfo["listings"][number] | undefined {
  return (
    instrument.listings.find((listing) => listing.is_preferred_data_listing) ??
    instrument.listings[0]
  );
}

export function listUniqueFilterValues(
  instruments: InstrumentInfo[],
  selector: (instrument: InstrumentInfo) => string | null | undefined,
): string[] {
  return Array.from(
    new Set(
      instruments
        .map(selector)
        .filter((value): value is string => typeof value === "string" && value !== ""),
    ),
  ).sort((left, right) => left.localeCompare(right));
}

export function buildAllocationByAssetClass(
  selectedInstrumentIds: string[],
  weights: Record<string, number>,
  instruments: InstrumentInfo[],
): AllocationBreakdownRow[] {
  const instrumentMap = new Map(instruments.map((instrument) => [instrument.id, instrument]));
  const totals = new Map<string, number>();
  for (const instrumentId of selectedInstrumentIds) {
    const instrument = instrumentMap.get(instrumentId);
    const group = instrument
      ? formatAssetClass(instrument.exposure.asset_class)
      : "Unknown";
    totals.set(group, (totals.get(group) ?? 0) + (weights[instrumentId] ?? 0));
  }
  return Array.from(totals.entries())
    .map(([group, weight]) => ({ group, weight }))
    .sort((left, right) => right.weight - left.weight);
}

export function getSimulationReadinessIssues(
  config: PortfolioConfig,
  instruments: InstrumentInfo[],
): string[] {
  const issues: string[] = [];
  const instrumentMap = new Map(instruments.map((instrument) => [instrument.id, instrument]));
  if (config.selectedInstrumentIds.length === 0) {
    issues.push("Choose at least one simulation-compatible instrument.");
  }
  const unavailable = config.selectedInstrumentIds.filter((instrumentId) => {
    const instrument = instrumentMap.get(instrumentId);
    return instrument !== undefined && !instrument.available_for_portfolio;
  });
  if (unavailable.length > 0) {
    issues.push("Remove instruments that are reference-only before running.");
  }
  if (!weightsAreValid(config.selectedInstrumentIds, config.weights)) {
    const total = calculateWeightTotal(config.selectedInstrumentIds, config.weights);
    issues.push(`Weights must total 100%; current total is ${total.toFixed(2)}%.`);
  }
  if (config.startDate >= config.endDate) {
    issues.push("Start date must be before end date.");
  }
  if (config.initialCapital <= 0) {
    issues.push("Initial amount must be greater than zero.");
  }
  return issues;
}

export function formatAssetClass(value: string): string {
  const labels: Record<string, string> = {
    cash_like: "Cash-like",
    cryptoasset: "Cryptoasset",
    equity: "Equity",
    fixed_income: "Fixed income",
    real_asset: "Real asset",
  };
  return labels[value] ?? formatToken(value);
}

export function formatToken(value: string | null | undefined): string {
  if (!value) {
    return "Not specified";
  }
  return value.replaceAll("_", " ");
}

function instrumentBuilderSearchText(instrument: InstrumentInfo): string {
  return [
    instrument.id,
    instrument.legal_name,
    instrument.short_name,
    instrument.isin ?? "",
    instrument.provider_name,
    instrument.vehicle_type,
    instrument.exposure.display_name,
    instrument.exposure.asset_class,
    instrument.exposure.subcategory,
    instrument.exposure.geographic_scope,
    ...instrument.listings.map((listing) => listing.ticker),
    ...instrument.listings.map((listing) => listing.data_provider_symbol),
    ...instrument.listings.map((listing) => listing.exchange_name),
  ]
    .join(" ")
    .toLowerCase();
}
