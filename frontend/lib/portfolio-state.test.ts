import { describe, expect, it } from "vitest";

import {
  addInstrumentToConfig,
  buildBacktestRequest,
  clearWeightsForConfig,
  createConfigFingerprint,
  createDefaultPortfolioConfig,
  createEqualWeights,
  createPersistedPortfolioConfig,
  LEGACY_SYMBOL_TO_INSTRUMENT_ID,
  migrateV1ToV2,
  migrateV2ToV3,
  normalizeWeightsForConfig,
  parsePersistedPortfolioConfig,
  PORTFOLIO_SCHEMA_VERSION,
  repairPortfolioConfig,
  removeInstrumentFromConfig,
  resultIsCurrent,
  setEqualWeightsForConfig,
  setInstrumentWeightForConfig,
} from "./portfolio-state";

const supportedInstrumentIds = [
  "legacy.us_sp500.spy",
  "legacy.us_nasdaq100.qqq",
  "legacy.gold.gld",
  "legacy.us_treasury_long.tlt",
  "legacy.us_treasury_short.shy",
  "crypto.bitcoin",
  "crypto.ethereum",
  "etf.vanguard.ftse_all_world.acc",
  "etf.ishares.core_msci_world.acc",
  "etf.ishares.core_sp500.acc",
  "etf.ishares.global_aggregate_bond_eur_hedged.acc",
];

describe("portfolio-state", () => {
  it("parses valid persisted v3 state", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: [
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
      ],
      weights: {
        "etf.ishares.core_sp500.acc": 60,
        "etf.ishares.core_msci_world.acc": 40,
      },
      benchmarkInstrumentId: "etf.vanguard.ftse_all_world.acc",
    };
    const result = parsePersistedPortfolioConfig(
      JSON.stringify(createPersistedPortfolioConfig(config)),
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.selectedInstrumentIds).toEqual(config.selectedInstrumentIds);
    expect(result.config.weights).toEqual(config.weights);
    expect(result.config.benchmarkInstrumentId).toBe(
      "etf.vanguard.ftse_all_world.acc",
    );
  });

  it("migrates v1 legacy symbols to stable legacy instrument IDs", () => {
    const result = parsePersistedPortfolioConfig(
      JSON.stringify({
        schemaVersion: 1,
        selectedSymbols: ["SPY", "QQQ"],
        weights: { SPY: 60, QQQ: 40 },
        benchmarkSymbol: "GLD",
        startDate: "2021-01-01",
        endDate: "2024-12-31",
        initialCapital: 25000,
        monthlyContribution: 375,
        monthlyWithdrawal: 25,
        transactionCostPercent: 0.15,
        rebalanceFrequency: "monthly",
        dataMode: "cache",
      }),
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(true);
    expect(result.notice).toContain("migrated");
    expect(result.config.selectedInstrumentIds).toEqual([
      LEGACY_SYMBOL_TO_INSTRUMENT_ID.SPY,
      LEGACY_SYMBOL_TO_INSTRUMENT_ID.QQQ,
    ]);
    expect(result.config.weights).toEqual({
      "legacy.us_sp500.spy": 60,
      "legacy.us_nasdaq100.qqq": 40,
    });
    expect(result.config.benchmarkInstrumentId).toBe("legacy.gold.gld");
    expect(result.config.initialCapital).toBe(25000);
    expect(result.config.monthlyContribution).toBe(375);
    expect(result.config.monthlyWithdrawal).toBe(25);
    expect(result.config.transactionCostPercent).toBe(0.15);
    expect(result.config.rebalanceFrequency).toBe("monthly");
    expect(result.config.dataMode).toBe("cache_only");
  });

  it("does not migrate SPY into a UCITS product", () => {
    const migrated = migrateV1ToV2({
      schemaVersion: 1,
      selectedSymbols: ["SPY"],
      weights: { SPY: 100 },
      benchmarkSymbol: "SPY",
    });

    expect(migrated.selectedInstrumentIds).toEqual(["legacy.us_sp500.spy"]);
    expect(migrated.benchmarkInstrumentId).toBe("legacy.us_sp500.spy");
  });

  it("migrates v2 directly to v3 currency defaults", () => {
    const migrated = migrateV2ToV3({
      schemaVersion: 2,
      selectedInstrumentIds: ["etf.ishares.core_sp500.acc"],
      weights: { "etf.ishares.core_sp500.acc": 100 },
    });

    expect(migrated.schemaVersion).toBe(3);
    expect(migrated.reportingCurrency).toBe("EUR");
    expect(migrated.inflationMode).toBe("none");
  });

  it("migrates legacy demo data mode to auto real-data mode", () => {
    const result = parsePersistedPortfolioConfig(
      JSON.stringify({
        schemaVersion: 1,
        selectedSymbols: ["SPY"],
        weights: { SPY: 100 },
        dataMode: "demo",
      }),
      supportedInstrumentIds,
    );

    expect(result.config.dataMode).toBe("auto");
  });

  it("preserves cache-only data mode in persisted state", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      dataMode: "cache_only" as const,
    };
    const result = parsePersistedPortfolioConfig(
      JSON.stringify(createPersistedPortfolioConfig(config)),
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.dataMode).toBe("cache_only");
    expect(buildBacktestRequest(result.config).request?.data_mode).toBe("cache_only");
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
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(false);
    expect(result.config.monthlyContribution).toBe(375);
    expect(result.config.monthlyWithdrawal).toBe(25);
    expect(result.config.transactionCostPercent).toBe(0.15);
    expect(result.config.initialCapital).toBe(25000);
  });

  it("migrates v2 state to reporting-currency schema without resetting fields", () => {
    const result = parsePersistedPortfolioConfig(
      JSON.stringify({
        schemaVersion: 2,
        selectedInstrumentIds: ["etf.ishares.core_sp500.acc"],
        weights: { "etf.ishares.core_sp500.acc": 100 },
        startDate: "2021-01-01",
        endDate: "2024-12-31",
        initialCapital: 25000,
        monthlyContribution: 375,
        monthlyWithdrawal: 25,
        transactionCostPercent: 0.15,
        rebalanceFrequency: "monthly",
        dataMode: "cache_only",
      }),
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.reportingCurrency).toBe("EUR");
    expect(result.config.inflationMode).toBe("none");
    expect(result.config.fixedAnnualInflationRate).toBe(0.02);
    expect(result.config.initialCapital).toBe(25000);
    expect(result.config.monthlyContribution).toBe(375);
    expect(result.config.dataMode).toBe("cache_only");
  });

  it("keeps the persisted schema version stable at v3", () => {
    const persisted = createPersistedPortfolioConfig(createDefaultPortfolioConfig());

    expect(PORTFOLIO_SCHEMA_VERSION).toBe(3);
    expect(persisted.schemaVersion).toBe(PORTFOLIO_SCHEMA_VERSION);
  });

  it("does not mark missing storage as a repaired persisted value", () => {
    const result = parsePersistedPortfolioConfig(null, supportedInstrumentIds);

    expect(result.repaired).toBe(false);
    expect(result.config).toEqual(createDefaultPortfolioConfig());
  });

  it("falls back safely for invalid JSON and unsupported schema versions", () => {
    expect(parsePersistedPortfolioConfig("{not json", supportedInstrumentIds).repaired).toBe(true);
    expect(
      parsePersistedPortfolioConfig(
        JSON.stringify({ schemaVersion: 999 }),
        supportedInstrumentIds,
      ).repaired,
    ).toBe(true);
  });

  it("repairs invalid field values", () => {
    const result = repairPortfolioConfig(
      {
        selectedInstrumentIds: [
          "etf.ishares.core_sp500.acc",
          "etf.ishares.core_msci_world.acc",
        ],
        weights: {
          "etf.ishares.core_sp500.acc": 50,
          "etf.ishares.core_msci_world.acc": 50,
        },
        startDate: "bad-date",
        endDate: "2024-12-31",
        initialCapital: -100,
        monthlyContribution: -1,
        monthlyWithdrawal: -1,
        transactionCostPercent: -1,
        rebalanceFrequency: "weekly",
        benchmarkInstrumentId: "etf.ishares.core_sp500.acc",
        dataMode: "paper",
        reportingCurrency: "CAD",
        inflationMode: "historical",
        fixedAnnualInflationRate: 2,
      },
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.startDate).toBe("2020-01-01");
    expect(result.config.initialCapital).toBe(10000);
    expect(result.config.monthlyContribution).toBe(0);
    expect(result.config.monthlyWithdrawal).toBe(0);
    expect(result.config.transactionCostPercent).toBe(0);
    expect(result.config.rebalanceFrequency).toBe("none");
    expect(result.config.dataMode).toBe("auto");
    expect(result.config.reportingCurrency).toBe("EUR");
    expect(result.config.inflationMode).toBe("none");
    expect(result.config.fixedAnnualInflationRate).toBe(0.02);
  });

  it("removes unknown instruments and repairs weights to equal weight", () => {
    const result = repairPortfolioConfig(
      {
        selectedInstrumentIds: [
          "etf.ishares.core_sp500.acc",
          "not.real",
          "etf.ishares.core_msci_world.acc",
        ],
        weights: {
          "etf.ishares.core_sp500.acc": 60,
          "not.real": 20,
          "etf.ishares.core_msci_world.acc": 20,
        },
        benchmarkInstrumentId: "etf.ishares.core_sp500.acc",
      },
      supportedInstrumentIds,
    );

    expect(result.repaired).toBe(true);
    expect(result.config.selectedInstrumentIds).toEqual([
      "etf.ishares.core_sp500.acc",
      "etf.ishares.core_msci_world.acc",
    ]);
    expect(result.config.weights).toEqual(
      createEqualWeights([
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
      ]),
    );
  });

  it("keeps a supported comparison instrument outside the portfolio", () => {
    const result = repairPortfolioConfig(
      {
        selectedInstrumentIds: [
          "etf.ishares.core_sp500.acc",
          "etf.ishares.core_msci_world.acc",
        ],
        weights: {
          "etf.ishares.core_sp500.acc": 60,
          "etf.ishares.core_msci_world.acc": 40,
        },
        benchmarkInstrumentId: "etf.vanguard.ftse_all_world.acc",
      },
      supportedInstrumentIds,
    );

    expect(result.config.benchmarkInstrumentId).toBe(
      "etf.vanguard.ftse_all_world.acc",
    );
    const request = buildBacktestRequest(result.config).request;
    expect(request?.instrument_ids).toEqual([
      "etf.ishares.core_sp500.acc",
      "etf.ishares.core_msci_world.acc",
    ]);
    expect(request?.benchmark_instrument_id).toBe(
      "etf.vanguard.ftse_all_world.acc",
    );
    expect(request?.reporting_currency).toBe("EUR");
    expect(request?.inflation_mode).toBe("none");
    expect(request?.fixed_annual_inflation_rate).toBeNull();
  });

  it("builds fixed-inflation requests from persisted state", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      reportingCurrency: "GBP" as const,
      inflationMode: "fixed_assumption" as const,
      fixedAnnualInflationRate: 0.03,
    };
    const request = buildBacktestRequest(config).request;

    expect(request?.reporting_currency).toBe("GBP");
    expect(request?.inflation_mode).toBe("fixed_assumption");
    expect(request?.fixed_annual_inflation_rate).toBe(0.03);
  });

  it("creates stable fingerprints and detects stale results", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      weights: {
        "etf.ishares.core_sp500.acc": 25,
        "etf.ishares.core_msci_world.acc": 25,
        "etf.ishares.global_aggregate_bond_eur_hedged.acc": 25,
        "etf.vanguard.ftse_all_world.acc": 25,
      },
    };
    const sameConfig = {
      ...config,
      weights: {
        "etf.vanguard.ftse_all_world.acc": 25,
        "etf.ishares.global_aggregate_bond_eur_hedged.acc": 25,
        "etf.ishares.core_msci_world.acc": 25,
        "etf.ishares.core_sp500.acc": 25,
      },
    };
    const changedConfig = { ...config, monthlyContribution: 100 };
    const changedCurrencyConfig = { ...config, reportingCurrency: "USD" as const };

    const fingerprint = createConfigFingerprint(config);
    expect(createConfigFingerprint(sameConfig)).toBe(fingerprint);
    expect(createConfigFingerprint(changedConfig)).not.toBe(fingerprint);
    expect(createConfigFingerprint(changedCurrencyConfig)).not.toBe(fingerprint);
    expect(resultIsCurrent({ fingerprint, value: "ok" }, fingerprint)).toBe(true);
    expect(resultIsCurrent({ fingerprint, value: "ok" }, "new")).toBe(false);
  });

  it("adds an instrument without rewriting existing user weights", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: [
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
      ],
      weights: {
        "etf.ishares.core_sp500.acc": 70,
        "etf.ishares.core_msci_world.acc": 30,
      },
    };

    const updated = addInstrumentToConfig(
      config,
      "etf.vanguard.ftse_all_world.acc",
    );

    expect(updated.selectedInstrumentIds).toEqual([
      "etf.ishares.core_sp500.acc",
      "etf.ishares.core_msci_world.acc",
      "etf.vanguard.ftse_all_world.acc",
    ]);
    expect(updated.weights).toEqual({
      "etf.ishares.core_sp500.acc": 70,
      "etf.ishares.core_msci_world.acc": 30,
      "etf.vanguard.ftse_all_world.acc": 0,
    });
  });

  it("removes an instrument without normalizing the remaining weights", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: [
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
        "etf.vanguard.ftse_all_world.acc",
      ],
      weights: {
        "etf.ishares.core_sp500.acc": 40,
        "etf.ishares.core_msci_world.acc": 40,
        "etf.vanguard.ftse_all_world.acc": 20,
      },
      benchmarkInstrumentId: "etf.vanguard.ftse_all_world.acc",
      defensiveInstrumentId: "etf.vanguard.ftse_all_world.acc",
    };

    const updated = removeInstrumentFromConfig(
      config,
      "etf.vanguard.ftse_all_world.acc",
    );

    expect(updated.selectedInstrumentIds).toEqual([
      "etf.ishares.core_sp500.acc",
      "etf.ishares.core_msci_world.acc",
    ]);
    expect(updated.weights).toEqual({
      "etf.ishares.core_sp500.acc": 40,
      "etf.ishares.core_msci_world.acc": 40,
    });
    expect(updated.benchmarkInstrumentId).toBe("etf.vanguard.ftse_all_world.acc");
    expect(updated.defensiveInstrumentId).toBe("None");
  });

  it("rewrites weights only through explicit weight actions", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: [
        "etf.ishares.core_sp500.acc",
        "etf.ishares.core_msci_world.acc",
      ],
      weights: {
        "etf.ishares.core_sp500.acc": 25,
        "etf.ishares.core_msci_world.acc": 75,
      },
    };

    expect(setEqualWeightsForConfig(config).weights).toEqual({
      "etf.ishares.core_sp500.acc": 50,
      "etf.ishares.core_msci_world.acc": 50,
    });
    expect(normalizeWeightsForConfig({ ...config, weights: {
      "etf.ishares.core_sp500.acc": 1,
      "etf.ishares.core_msci_world.acc": 3,
    } }).weights).toEqual({
      "etf.ishares.core_sp500.acc": 25,
      "etf.ishares.core_msci_world.acc": 75,
    });
    expect(clearWeightsForConfig(config).weights).toEqual({
      "etf.ishares.core_sp500.acc": 0,
      "etf.ishares.core_msci_world.acc": 0,
    });
  });

  it("prevents negative per-instrument weight edits", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      selectedInstrumentIds: ["etf.ishares.core_sp500.acc"],
      weights: { "etf.ishares.core_sp500.acc": 100 },
    };

    const updated = setInstrumentWeightForConfig(
      config,
      "etf.ishares.core_sp500.acc",
      -20,
    );

    expect(updated.weights["etf.ishares.core_sp500.acc"]).toBe(0);
  });
});
