import { describe, expect, it } from "vitest";

import {
  ALL_FILTER_VALUE,
  buildAllocationByAssetClass,
  buildInstrumentCategories,
  createDefaultBuilderFilters,
  filterBuilderInstruments,
  getInstrumentCategoryId,
  getSimulationReadinessIssues,
} from "./portfolio-builder";
import { createDefaultPortfolioConfig } from "./portfolio-state";
import type { InstrumentInfo } from "./types";

const coreEquity = makeInstrument({
  id: "etf.ishares.core_sp500.acc",
  shortName: "iShares Core S&P 500",
  isin: "IE00B5BMR087",
  ticker: "SXR8",
  assetClass: "equity",
  subcategory: "core global equity",
  region: "United States",
  vehicleType: "ucits_etf",
  currency: "EUR",
  exchange: "Xetra",
  incomePolicy: "accumulating",
  available: true,
});

const bond = makeInstrument({
  id: "etf.ishares.euro_govt_1_3yr.dist",
  shortName: "iShares EUR Govt Bond 1-3yr",
  isin: "IE00B14X4Q57",
  ticker: "IBGS",
  assetClass: "fixed_income",
  subcategory: "government bonds",
  region: "Eurozone",
  vehicleType: "ucits_etf",
  currency: "EUR",
  exchange: "Borsa Italiana",
  incomePolicy: "distributing",
  available: true,
});

const referenceOnly = makeInstrument({
  id: "fund.reference.only",
  shortName: "Reference Fund",
  isin: "IE00BYX5MX67",
  ticker: "",
  assetClass: "equity",
  subcategory: "sector equity",
  region: "Europe",
  vehicleType: "index_mutual_fund",
  currency: "EUR",
  exchange: "",
  incomePolicy: "accumulating",
  available: false,
});

describe("portfolio builder helpers", () => {
  it("derives instrument categories from catalog metadata", () => {
    expect(getInstrumentCategoryId(coreEquity)).toBe("core-equity");
    expect(getInstrumentCategoryId(bond)).toBe("bonds");
    expect(getInstrumentCategoryId(referenceOnly)).toBe("specialist-equity");

    expect(buildInstrumentCategories([coreEquity, bond])).toEqual([
      expect.objectContaining({ id: "core-equity", count: 1 }),
      expect.objectContaining({ id: "bonds", count: 1 }),
    ]);
  });

  it("filters by search, category, metadata, and history availability", () => {
    const instruments = [coreEquity, bond, referenceOnly];
    const defaults = createDefaultBuilderFilters();

    expect(
      filterBuilderInstruments(instruments, { ...defaults, query: "SXR8" }),
    ).toEqual([coreEquity]);
    expect(
      filterBuilderInstruments(instruments, {
        ...defaults,
        category: "bonds",
      }),
    ).toEqual([bond]);
    expect(
      filterBuilderInstruments(instruments, {
        ...defaults,
        catalogScope: "all",
        vehicleType: "index_mutual_fund",
      }),
    ).toEqual([]);
    expect(
      filterBuilderInstruments(instruments, {
        ...defaults,
        assetClass: "equity",
        currency: "EUR",
        exchange: "Xetra",
        incomePolicy: "accumulating",
        region: "United States",
        historyAvailability: "simulation",
      }),
    ).toEqual([coreEquity]);
    expect(
      filterBuilderInstruments(instruments, {
        ...defaults,
        catalogScope: "all",
        assetClass: ALL_FILTER_VALUE,
      }),
    ).toHaveLength(2);
  });

  it("defaults to a concise core simulation set", () => {
    const defaults = createDefaultBuilderFilters();

    expect(
      filterBuilderInstruments([coreEquity, referenceOnly], defaults),
    ).toEqual([coreEquity]);
  });

  it("builds allocation summaries from selected weights", () => {
    expect(
      buildAllocationByAssetClass(
        [coreEquity.id, bond.id],
        { [coreEquity.id]: 70, [bond.id]: 30 },
        [coreEquity, bond],
      ),
    ).toEqual([
      { group: "Equity", weight: 70 },
      { group: "Fixed income", weight: 30 },
    ]);
  });

  it("reports simulation readiness issues without changing config", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: [coreEquity.id, referenceOnly.id],
      weights: { [coreEquity.id]: 50, [referenceOnly.id]: 40 },
    };

    const issues = getSimulationReadinessIssues(config, [
      coreEquity,
      referenceOnly,
    ]);

    expect(issues).toContain("Remove instruments that are reference-only before running.");
    expect(issues.join(" ")).toContain("90.00%");
  });
});

function makeInstrument({
  id,
  shortName,
  isin,
  ticker,
  assetClass,
  subcategory,
  region,
  vehicleType,
  currency,
  exchange,
  incomePolicy,
  available,
}: {
  id: string;
  shortName: string;
  isin: string;
  ticker: string;
  assetClass: string;
  subcategory: string;
  region: string;
  vehicleType: string;
  currency: string;
  exchange: string;
  incomePolicy: string;
  available: boolean;
}): InstrumentInfo {
  return {
    id,
    exposure_id: "test.exposure",
    legal_name: `${shortName} Legal Name`,
    short_name: shortName,
    isin,
    vehicle_type: vehicleType,
    provider_name: "Provider",
    domicile: "Ireland",
    ucits: true,
    base_currency: currency,
    share_class_currency: currency,
    income_policy: incomePolicy,
    replication_method: "physical",
    currency_hedged: false,
    ongoing_cost_percent: null,
    inception_date: null,
    official_product_url: "https://example.com",
    metadata_verified_at: "2026-06-21",
    verification_status: "verified",
    is_core_instrument: true,
    core_classification: "core_diversified",
    available_for_portfolio: available,
    available_as_benchmark: available,
    available_as_defensive_asset: false,
    exposure: {
      id: "test.exposure",
      display_name: shortName,
      short_description: `${shortName} exposure.`,
      asset_class: assetClass,
      subcategory,
      geographic_scope: region,
      index_name: null,
      is_core_exposure: true,
    },
    listings: ticker
      ? [
          {
            id: `${id}.listing`,
            exchange_name: exchange,
            exchange_code: "XETR",
            ticker,
            trading_currency: currency,
            data_provider: "yfinance",
            data_provider_symbol: `${ticker}.DE`,
            is_preferred_data_listing: true,
            listing_verified_at: "2026-06-21",
            verification_status: "verified",
            source_note: "Test fixture",
          },
        ]
      : [],
    historical_series: {
      series_type: available ? "exact_market_price" : "reference_only",
      data_provider: available ? "yfinance" : null,
      provider_symbol: available && ticker ? `${ticker}.DE` : null,
      exact_instrument_history: available,
      proxy_explanation: null,
      available_for_simulation: available,
      price_basis: available ? "Adjusted close" : null,
      verified_at: available ? "2026-06-21" : null,
      verification_status: available ? "verified" : "partial",
      verification_method: available ? "Test fixture" : "Reference only",
    },
  };
}
