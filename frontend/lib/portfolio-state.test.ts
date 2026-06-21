import { describe, expect, it } from "vitest";

import {
  buildBacktestRequest,
  createConfigFingerprint,
  createDefaultPortfolioConfig,
  createEqualWeights,
  createPersistedPortfolioConfig,
  parsePersistedPortfolioConfig,
  PORTFOLIO_SCHEMA_VERSION,
  repairPortfolioConfig,
  resultIsCurrent,
} from "./portfolio-state";

const supportedSymbols = ["SPY", "QQQ", "GLD", "TLT", "SHY", "BTC-USD", "ETH-USD"];

describe("portfolio-state", () => {
  it("parses valid persisted state", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedSymbols: ["SPY", "QQQ"],
      weights: { SPY: 60, QQQ: 40 },
      benchmarkSymbol: "GLD",
    };
    const result = parsePersistedPortfolioConfig(
      JSON.stringify(createPersistedPortfolioConfig(config)),
      supportedSymbols,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.selectedSymbols).toEqual(["SPY", "QQQ"]);
    expect(result.config.weights).toEqual({ SPY: 60, QQQ: 40 });
    expect(result.config.benchmarkSymbol).toBe("GLD");
  });

  it("preserves cache-only data mode in persisted state", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      dataMode: "cache" as const,
    };
    const result = parsePersistedPortfolioConfig(
      JSON.stringify(createPersistedPortfolioConfig(config)),
      supportedSymbols,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.dataMode).toBe("cache");
    expect(buildBacktestRequest(result.config).request?.data_mode).toBe("cache");
  });

  it("preserves a valid persisted monthly contribution through parse and repair", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      monthlyContribution: 375,
      monthlyWithdrawal: 25,
      transactionCostPercent: 0.15,
      initialCapital: 25000,
    };
    const result = parsePersistedPortfolioConfig(
      JSON.stringify(createPersistedPortfolioConfig(config)),
      supportedSymbols,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.monthlyContribution).toBe(375);
    expect(result.config.monthlyWithdrawal).toBe(25);
    expect(result.config.transactionCostPercent).toBe(0.15);
    expect(result.config.initialCapital).toBe(25000);
  });

  it("does not reset valid numeric fields during repair", () => {
    const result = repairPortfolioConfig(
      {
        selectedSymbols: ["SPY", "QQQ"],
        weights: { SPY: 60, QQQ: 40 },
        startDate: "2021-01-01",
        endDate: "2024-12-31",
        initialCapital: 50000,
        monthlyContribution: 900,
        monthlyWithdrawal: 100,
        transactionCostPercent: 0.2,
        rebalanceFrequency: "monthly",
        benchmarkSymbol: "GLD",
        dataMode: "demo",
      },
      supportedSymbols,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.initialCapital).toBe(50000);
    expect(result.config.monthlyContribution).toBe(900);
    expect(result.config.monthlyWithdrawal).toBe(100);
    expect(result.config.transactionCostPercent).toBe(0.2);
  });

  it("keeps the persisted schema version stable", () => {
    const persisted = createPersistedPortfolioConfig(createDefaultPortfolioConfig());

    expect(PORTFOLIO_SCHEMA_VERSION).toBe(1);
    expect(persisted.schemaVersion).toBe(PORTFOLIO_SCHEMA_VERSION);
  });

  it("does not mark missing storage as a repaired persisted value", () => {
    const result = parsePersistedPortfolioConfig(null, supportedSymbols);

    expect(result.repaired).toBe(false);
    expect(result.config).toEqual(createDefaultPortfolioConfig());
  });

  it("falls back safely for invalid JSON", () => {
    const result = parsePersistedPortfolioConfig("{not json", supportedSymbols);

    expect(result.repaired).toBe(true);
    expect(result.config).toEqual(createDefaultPortfolioConfig());
  });

  it("falls back safely for unsupported schema versions", () => {
    const result = parsePersistedPortfolioConfig(
      JSON.stringify({ schemaVersion: 999 }),
      supportedSymbols,
    );

    expect(result.repaired).toBe(true);
    expect(result.config).toEqual(createDefaultPortfolioConfig());
  });

  it("repairs invalid field values", () => {
    const result = repairPortfolioConfig(
      {
        selectedSymbols: ["SPY", "QQQ"],
        weights: { SPY: 50, QQQ: 50 },
        startDate: "bad-date",
        endDate: "2024-12-31",
        initialCapital: -100,
        monthlyContribution: -1,
        monthlyWithdrawal: -1,
        transactionCostPercent: -1,
        rebalanceFrequency: "weekly",
        benchmarkSymbol: "SPY",
        dataMode: "paper",
      },
      supportedSymbols,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.startDate).toBe("2020-01-01");
    expect(result.config.initialCapital).toBe(10000);
    expect(result.config.monthlyContribution).toBe(0);
    expect(result.config.monthlyWithdrawal).toBe(0);
    expect(result.config.transactionCostPercent).toBe(0);
    expect(result.config.rebalanceFrequency).toBe("none");
    expect(result.config.dataMode).toBe("demo");
  });

  it("removes unknown assets and repairs weights to equal weight", () => {
    const result = repairPortfolioConfig(
      {
        selectedSymbols: ["SPY", "MYSTERY", "QQQ"],
        weights: { SPY: 60, MYSTERY: 20, QQQ: 20 },
        benchmarkSymbol: "SPY",
      },
      supportedSymbols,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.selectedSymbols).toEqual(["SPY", "QQQ"]);
    expect(result.config.weights).toEqual(createEqualWeights(["SPY", "QQQ"]));
  });

  it("keeps a supported comparison asset outside the portfolio", () => {
    const result = repairPortfolioConfig(
      {
        selectedSymbols: ["SPY", "QQQ"],
        weights: { SPY: 60, QQQ: 40 },
        benchmarkSymbol: "GLD",
      },
      supportedSymbols,
    );

    expect(result.config.benchmarkSymbol).toBe("GLD");
    const request = buildBacktestRequest(result.config).request;
    expect(request?.symbols).toEqual(["SPY", "QQQ"]);
    expect(request?.benchmark_symbol).toBe("GLD");
  });

  it("falls back when comparison asset is unknown", () => {
    const result = repairPortfolioConfig(
      {
        selectedSymbols: ["SPY", "QQQ"],
        weights: { SPY: 60, QQQ: 40 },
        benchmarkSymbol: "NOT-A-SYMBOL",
      },
      supportedSymbols,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.benchmarkSymbol).toBe("None");
  });

  it("creates stable fingerprints and detects stale results", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      weights: { QQQ: 25, SPY: 25, GLD: 25, TLT: 25 },
    };
    const sameConfig = {
      ...config,
      weights: { TLT: 25, GLD: 25, SPY: 25, QQQ: 25 },
    };
    const changedConfig = { ...config, monthlyContribution: 100 };

    const fingerprint = createConfigFingerprint(config);
    expect(createConfigFingerprint(sameConfig)).toBe(fingerprint);
    expect(createConfigFingerprint(changedConfig)).not.toBe(fingerprint);
    expect(resultIsCurrent({ fingerprint, value: "ok" }, fingerprint)).toBe(true);
    expect(resultIsCurrent({ fingerprint, value: "ok" }, "new")).toBe(false);
  });
});
