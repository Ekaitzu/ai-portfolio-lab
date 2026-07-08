import { describe, expect, it } from "vitest";

import {
  formatActualSource,
  formatDataSourceRange,
  formatDataSourceSummary,
  formatEffectiveDataSourceRange,
  formatRequestedMode,
} from "./data-source";
import type { DataSourceMetadata } from "./types";

const baseDataSource: DataSourceMetadata = {
  requested_mode: "live",
  actual_source: "cache",
  provider: "yfinance",
  cache_hit: true,
  retrieved_at: "2026-06-21T12:00:00Z",
  requested_symbols: ["SPY", "QQQ"],
  returned_symbols: ["SPY", "QQQ"],
  requested_instrument_ids: [],
  returned_instrument_ids: [],
  instrument_mappings: [],
  reporting_currency: "EUR",
  native_currencies: { SPY: "USD", QQQ: "USD" },
  fx_conversions: [],
  currency_policy_version: "1.0",
  inflation: {
    inflation_mode: "none",
    fixed_annual_inflation_rate: null,
    inflation_policy_version: "1.0",
    purchasing_power_reference_date: null,
  },
  requested_start_date: "2020-01-01",
  requested_end_date: "2024-12-31",
  actual_start_date: "2020-01-02",
  actual_end_date: "2024-12-30",
  effective_start_date: "2020-01-02",
  effective_end_date: "2024-12-30",
  price_series_semantics: "portfolio_aligned_adjusted_close",
  price_policy_version: "1.0",
  price_field: "Adj Close",
  adjustment_basis: "provider_adjusted_close",
  distributions_adjusted: true,
  splits_adjusted: true,
  series_kind: "provider_adjusted_market_price",
  financial_engine_version: "1.0.0",
  formula_spec_version: "1.0",
  validation_policy: "real_market_data_v1",
  alignment_policy: "forward_fill_after_first_real_observation_on_union_dates",
  warnings: [],
};

describe("data-source helpers", () => {
  it("formats request modes and actual sources", () => {
    expect(formatRequestedMode("auto")).toBe("Auto real market data");
    expect(formatRequestedMode("live")).toBe("Live market data");
    expect(formatRequestedMode("cache_only")).toBe("Saved market data only");
    expect(formatActualSource("cache")).toBe("Cached");
  });

  it("formats provenance summaries for each source", () => {
    expect(formatDataSourceSummary({ ...baseDataSource, actual_source: "live" }))
      .toContain("third-party provider");
    expect(formatDataSourceSummary(baseDataSource)).toContain("local application cache");
  });

  it("handles missing actual date ranges safely", () => {
    expect(
      formatDataSourceRange({
        ...baseDataSource,
        actual_start_date: null,
        actual_end_date: null,
      }),
    ).toBe("Unavailable");
  });

  it("formats effective market ranges separately", () => {
    expect(formatEffectiveDataSourceRange(baseDataSource)).toBe(
      "2020-01-02 to 2024-12-30",
    );
    expect(
      formatEffectiveDataSourceRange({
        ...baseDataSource,
        effective_start_date: null,
        effective_end_date: null,
      }),
    ).toBe("Unavailable");
  });
});
