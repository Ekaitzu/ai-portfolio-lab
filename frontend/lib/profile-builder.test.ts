import { describe, expect, it } from "vitest";

import { createDefaultPortfolioConfig } from "./portfolio-state";
import {
  applyBuilderRowsToConfig,
  createDefaultProfileAnswers,
  createEditableRows,
  createProfileBuilderDraft,
  inferCryptoCapBps,
  parseProfileBuilderDraft,
  sumEditableBps,
  updateEditableRowWeight,
  validateEditableRows,
} from "./profile-builder";
import type { PortfolioBuilderResponse } from "./types";

const response: PortfolioBuilderResponse = {
  normalized_answers: createDefaultProfileAnswers(),
  dimension_assessments: [],
  triggered_blockers: [],
  triggered_caps: [],
  warnings: [],
  profile_label: "Balanced",
  archetype_id: "balanced",
  allocation_ranges: [
    { bucket: "global_equity", minimum_bps: 4500, maximum_bps: 6000 },
    { bucket: "global_bonds", minimum_bps: 2500, maximum_bps: 4000 },
    { bucket: "short_defensive_bonds", minimum_bps: 500, maximum_bps: 2000 },
    { bucket: "bitcoin", minimum_bps: 0, maximum_bps: 200 },
  ],
  selected_allocation_bps: [
    { bucket: "global_equity", weight_bps: 5500 },
    { bucket: "global_bonds", weight_bps: 3500 },
    { bucket: "short_defensive_bonds", weight_bps: 1000 },
  ],
  proposed_instruments: [
    {
      instrument_id: "etf.vanguard.ftse_all_world.acc",
      exposure_bucket: "global_equity",
      exposure_id: "equity.global_all_country",
      legal_name: "Vanguard FTSE All-World UCITS ETF",
      short_name: "Vanguard FTSE All-World",
      isin: "IE00BK5BQT80",
      vehicle_type: "ucits_etf",
      ongoing_cost_percent: 0.22,
      available_for_simulation: true,
      exact_history: true,
      preference_match: true,
      reason: "Exact simulation-compatible instrument.",
    },
    {
      instrument_id: "etf.ishares.global_aggregate_bond_eur_hedged.acc",
      exposure_bucket: "global_bonds",
      exposure_id: "bond.global_aggregate_eur_hedged",
      legal_name: "iShares Core Global Aggregate Bond UCITS ETF",
      short_name: "iShares Global Aggregate Bond",
      isin: "IE00BDBRDM35",
      vehicle_type: "ucits_etf",
      ongoing_cost_percent: 0.1,
      available_for_simulation: true,
      exact_history: true,
      preference_match: true,
      reason: "Exact simulation-compatible instrument.",
    },
    {
      instrument_id: "etf.ishares.euro_govt_1_3yr.dist",
      exposure_bucket: "short_defensive_bonds",
      exposure_id: "bond.euro_government_short",
      legal_name: "iShares Euro Government Bond 1-3yr UCITS ETF",
      short_name: "iShares EUR Govt 1-3yr",
      isin: "IE00B14X4Q57",
      vehicle_type: "ucits_etf",
      ongoing_cost_percent: 0.2,
      available_for_simulation: true,
      exact_history: true,
      preference_match: true,
      reason: "Exact simulation-compatible instrument.",
    },
  ],
  alternative_instruments: [],
  reasons: [],
  can_apply: true,
  builder_version: "1.6.0",
  rule_set_version: "1.0",
  catalog_version: "2026-06-21",
  catalog_verified_at: "2026-06-21",
};

describe("profile-builder helpers", () => {
  it("restores valid session draft answers", () => {
    const answers = {
      ...createDefaultProfileAnswers(),
      goal: "learning" as const,
      crypto_preference: "bitcoin_only" as const,
    };

    const parsed = parseProfileBuilderDraft(
      JSON.stringify(createProfileBuilderDraft(answers)),
    );

    expect(parsed.restored).toBe(true);
    expect(parsed.answers.goal).toBe("learning");
    expect(parsed.answers.crypto_preference).toBe("bitcoin_only");
  });

  it("falls back for invalid or unsupported session drafts", () => {
    expect(parseProfileBuilderDraft("{not json").restored).toBe(false);
    expect(
      parseProfileBuilderDraft(JSON.stringify({ schemaVersion: 999, answers: {} }))
        .restored,
    ).toBe(false);
  });

  it("creates editable rows with exact basis-point total", () => {
    const rows = createEditableRows(response);

    expect(sumEditableBps(rows)).toBe(10000);
    expect(rows.map((row) => row.instrumentId)).toEqual([
      "etf.vanguard.ftse_all_world.acc",
      "etf.ishares.global_aggregate_bond_eur_hedged.acc",
      "etf.ishares.euro_govt_1_3yr.dist",
    ]);
  });

  it("validates edited totals and simulation compatibility", () => {
    const rows = createEditableRows(response);
    const edited = updateEditableRowWeight(rows, rows[0].instrumentId, 5400);

    expect(validateEditableRows(rows, response.proposed_instruments, 0)).toEqual([]);
    expect(validateEditableRows(edited, response.proposed_instruments, 0)).toContain(
      "Weights must sum to exactly 100%.",
    );
  });

  it("applies only instruments and weights while preserving benchmark and settings", () => {
    const config = {
      ...createDefaultPortfolioConfig(),
      benchmarkInstrumentId: "etf.ishares.core_sp500.acc",
      defensiveInstrumentId: "etf.ishares.euro_govt_1_3yr.dist",
      monthlyContribution: 250,
      dataMode: "cache_only" as const,
    };

    const next = applyBuilderRowsToConfig(config, createEditableRows(response));

    expect(next.selectedInstrumentIds).toEqual([
      "etf.vanguard.ftse_all_world.acc",
      "etf.ishares.global_aggregate_bond_eur_hedged.acc",
      "etf.ishares.euro_govt_1_3yr.dist",
    ]);
    expect(next.weights["etf.vanguard.ftse_all_world.acc"]).toBe(55);
    expect(next.benchmarkInstrumentId).toBe("etf.ishares.core_sp500.acc");
    expect(next.defensiveInstrumentId).toBe(
      "etf.ishares.euro_govt_1_3yr.dist",
    );
    expect(next.monthlyContribution).toBe(250);
    expect(next.dataMode).toBe("cache_only");
  });

  it("infers crypto cap from allocation ranges", () => {
    expect(inferCryptoCapBps(response)).toBe(200);
  });
});
