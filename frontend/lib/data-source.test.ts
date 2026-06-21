import { describe, expect, it } from "vitest";

import {
  formatActualSource,
  formatDataSourceRange,
  formatDataSourceSummary,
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
  requested_start_date: "2020-01-01",
  requested_end_date: "2024-12-31",
  actual_start_date: "2020-01-02",
  actual_end_date: "2024-12-30",
  warnings: [],
};

describe("data-source helpers", () => {
  it("formats request modes and actual sources", () => {
    expect(formatRequestedMode("demo")).toBe("Demo data");
    expect(formatRequestedMode("live")).toBe("Live market data");
    expect(formatRequestedMode("cache")).toBe("Saved market data only");
    expect(formatActualSource("cache")).toBe("Cached");
  });

  it("formats provenance summaries for each source", () => {
    expect(formatDataSourceSummary({ ...baseDataSource, actual_source: "demo" }))
      .toContain("Artificial");
    expect(formatDataSourceSummary({ ...baseDataSource, actual_source: "live" }))
      .toContain("external provider");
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
});
