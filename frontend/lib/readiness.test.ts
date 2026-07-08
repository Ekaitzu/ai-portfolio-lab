import { describe, expect, it } from "vitest";

import {
  formatReadinessStatus,
  readinessSummary,
  readinessTone,
  recordRange,
} from "./readiness";
import type { DataReadinessResponse } from "./types";

const response: DataReadinessResponse = {
  ready: true,
  status: "ready_cached",
  requested_start_date: "2024-01-01",
  requested_end_date: "2024-12-31",
  effective_start_date: "2024-01-02",
  effective_end_date: "2024-12-30",
  limiting_instrument_id: null,
  warnings: [],
  records: [
    {
      record_type: "instrument_price",
      instrument_id: "etf.test",
      display_name: "Test ETF",
      provider: "yfinance",
      provider_symbol: "TEST.DE",
      listing_id: "listing.test",
      cache_status: "processed_cache_hit",
      cache_freshness: "fresh",
      requested_start_date: "2024-01-01",
      requested_end_date: "2024-12-31",
      available_start_date: "2024-01-02",
      available_end_date: "2024-12-30",
      effective_start_date: "2024-01-02",
      effective_end_date: "2024-12-30",
      earliest_observation: "2024-01-02",
      latest_observation: "2024-12-30",
      observation_count: 250,
      currency: "EUR",
      series_type: "exact_market_price",
      adjustment_basis: "provider_adjusted_close",
      source_currency: null,
      reporting_currency: null,
      fx_pair_identity: null,
      quote_convention: null,
      conversion_method: null,
      inversion_applied: null,
      max_staleness_calendar_days: null,
      readiness_status: "ready_cached",
      validation_message: "Ready.",
      retryable: false,
      recovery_action: null,
    },
  ],
};

describe("readiness helpers", () => {
  it("formats ready states and effective ranges", () => {
    expect(formatReadinessStatus("ready_cached")).toContain("verified saved");
    expect(readinessTone("ready_cached")).toBe("success");
    expect(readinessSummary(response)).toContain("2024-01-02 to 2024-12-30");
    expect(recordRange(response.records[0])).toBe("2024-01-02 to 2024-12-30");
  });

  it("formats blocked states without message matching", () => {
    expect(formatReadinessStatus("cache_only_miss")).toContain("Saved data");
    expect(readinessTone("cache_only_miss")).toBe("warning");
  });
});
