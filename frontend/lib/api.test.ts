import { afterEach, describe, expect, it, vi } from "vitest";

import {
  ApiClientError,
  isRecoverableDataSourceError,
  runBacktest,
} from "./api";
import type { BacktestRequest } from "./types";

const request: BacktestRequest = {
  symbols: ["SPY"],
  start_date: "2024-01-01",
  end_date: "2024-01-31",
  weights: { SPY: 1 },
  initial_capital: 10000,
  monthly_contribution: 0,
  monthly_withdrawal: 0,
  rebalance_frequency: "none",
  transaction_cost_rate: 0,
  benchmark_symbol: "SPY",
  data_mode: "cache_only",
  reporting_currency: "USD",
  inflation_mode: "none",
  fixed_annual_inflation_rate: null,
};

describe("API client errors", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("preserves typed backend error codes", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => {
        return new Response(
          JSON.stringify({
            detail: {
              code: "CACHE_MISS",
              message: "No saved market data is available.",
            },
          }),
          { status: 404, headers: { "Content-Type": "application/json" } },
        );
      }),
    );

    await expect(runBacktest(request)).rejects.toMatchObject({
      status: 404,
      code: "CACHE_MISS",
      message: "No saved market data is available.",
    });
  });

  it("identifies recoverable data-source errors by code", () => {
    const cacheError = new ApiClientError({
      status: 404,
      code: "CACHE_MISS",
      message: "No saved market data is available.",
    });
    const validationError = new ApiClientError({
      status: 422,
      code: "VALIDATION_ERROR",
      message: "Validation error",
    });
    const coverageError = new ApiClientError({
      status: 422,
      code: "START_COVERAGE_UNAVAILABLE",
      message: "Historical coverage unavailable.",
    });

    expect(isRecoverableDataSourceError(cacheError)).toBe(true);
    expect(isRecoverableDataSourceError(coverageError)).toBe(true);
    expect(isRecoverableDataSourceError(validationError)).toBe(false);
  });
});
