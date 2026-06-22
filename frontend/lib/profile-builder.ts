import type { PortfolioConfig } from "@/lib/portfolio-state";
import type {
  BuilderInstrumentCandidate,
  PortfolioBuilderRequest,
  PortfolioBuilderResponse,
} from "@/lib/types";

export const PROFILE_BUILDER_DRAFT_KEY =
  "ai-portfolio-lab:profile-builder-draft";
export const PROFILE_BUILDER_DRAFT_SCHEMA_VERSION = 1;
export const TOTAL_BPS = 10000;

export type PersistedProfileBuilderDraft = {
  schemaVersion: typeof PROFILE_BUILDER_DRAFT_SCHEMA_VERSION;
  answers: PortfolioBuilderRequest;
};

export type EditableBuilderRow = {
  exposureBucket: string;
  instrumentId: string;
  weightBps: number;
  edited: boolean;
};

export function createDefaultProfileAnswers(): PortfolioBuilderRequest {
  return {
    goal: "long_term_wealth",
    time_horizon: "10_to_20",
    liquidity_timing: "over_5",
    emergency_reserve: "adequate",
    income_stability: "stable",
    known_expense: "not_expected",
    loss_capacity: "uncomfortable",
    loss_reaction: "wait",
    experience: "basic_index_funds",
    contribution_pattern: "monthly",
    product_preference: "either",
    broad_diversified_only: true,
    exclude_thematic_sector: true,
    crypto_preference: "no_crypto",
  };
}

export function createProfileBuilderDraft(
  answers: PortfolioBuilderRequest,
): PersistedProfileBuilderDraft {
  return {
    schemaVersion: PROFILE_BUILDER_DRAFT_SCHEMA_VERSION,
    answers,
  };
}

export function parseProfileBuilderDraft(rawValue: string | null): {
  answers: PortfolioBuilderRequest;
  restored: boolean;
} {
  if (rawValue === null) {
    return { answers: createDefaultProfileAnswers(), restored: false };
  }
  try {
    const parsed = JSON.parse(rawValue) as unknown;
    if (!isRecord(parsed) || parsed.schemaVersion !== PROFILE_BUILDER_DRAFT_SCHEMA_VERSION) {
      return { answers: createDefaultProfileAnswers(), restored: false };
    }
    const answers = readAnswers(parsed.answers);
    return {
      answers: answers ?? createDefaultProfileAnswers(),
      restored: answers !== null,
    };
  } catch {
    return { answers: createDefaultProfileAnswers(), restored: false };
  }
}

export function createEditableRows(
  response: PortfolioBuilderResponse,
): EditableBuilderRow[] {
  if (response.selected_allocation_bps === null) {
    return [];
  }
  const byBucket = new Map(
    response.proposed_instruments.map((candidate) => [
      candidate.exposure_bucket,
      candidate,
    ]),
  );
  return response.selected_allocation_bps.flatMap((entry) => {
    const candidate = byBucket.get(entry.bucket);
    if (!candidate) {
      return [];
    }
    return [
      {
        exposureBucket: entry.bucket,
        instrumentId: candidate.instrument_id,
        weightBps: entry.weight_bps,
        edited: false,
      },
    ];
  });
}

export function updateEditableRowWeight(
  rows: EditableBuilderRow[],
  instrumentId: string,
  weightBps: number,
): EditableBuilderRow[] {
  return rows.map((row) =>
    row.instrumentId === instrumentId
      ? { ...row, weightBps: sanitizeBps(weightBps), edited: true }
      : row,
  );
}

export function updateEditableRowInstrument(
  rows: EditableBuilderRow[],
  exposureBucket: string,
  instrumentId: string,
): EditableBuilderRow[] {
  return rows.map((row) =>
    row.exposureBucket === exposureBucket
      ? { ...row, instrumentId, edited: true }
      : row,
  );
}

export function validateEditableRows(
  rows: EditableBuilderRow[],
  candidates: BuilderInstrumentCandidate[],
  cryptoCapBps: number,
): string[] {
  const issues: string[] = [];
  const candidateMap = new Map(
    candidates.map((candidate) => [candidate.instrument_id, candidate]),
  );
  if (sumEditableBps(rows) !== TOTAL_BPS) {
    issues.push("Weights must sum to exactly 100%.");
  }
  const instrumentIds = rows.map((row) => row.instrumentId);
  if (new Set(instrumentIds).size !== instrumentIds.length) {
    issues.push("Each instrument can appear only once.");
  }
  const exposureIds = new Set<string>();
  for (const row of rows) {
    const candidate = candidateMap.get(row.instrumentId);
    if (!candidate) {
      issues.push(`Unknown instrument: ${row.instrumentId}.`);
      continue;
    }
    if (!candidate.available_for_simulation || !candidate.exact_history) {
      issues.push("Only exact-history simulation-compatible instruments can be used.");
    }
    if (exposureIds.has(candidate.exposure_id)) {
      issues.push("Avoid duplicate exposure selections.");
    }
    exposureIds.add(candidate.exposure_id);
  }
  const cryptoBps = rows
    .filter((row) => row.exposureBucket === "bitcoin" || row.exposureBucket === "ethereum")
    .reduce((total, row) => total + row.weightBps, 0);
  if (cryptoBps > cryptoCapBps) {
    issues.push("Crypto allocation exceeds the permitted cap.");
  }
  return Array.from(new Set(issues));
}

export function applyBuilderRowsToConfig(
  config: PortfolioConfig,
  rows: EditableBuilderRow[],
): PortfolioConfig {
  const selectedInstrumentIds = rows.map((row) => row.instrumentId);
  return {
    ...config,
    selectedInstrumentIds,
    weights: Object.fromEntries(
      rows.map((row) => [row.instrumentId, row.weightBps / 100]),
    ),
  };
}

export function sumEditableBps(rows: EditableBuilderRow[]): number {
  return rows.reduce((total, row) => total + row.weightBps, 0);
}

export function bpsToPercent(bps: number): string {
  return `${(bps / 100).toFixed(2)}%`;
}

export function inferCryptoCapBps(response: PortfolioBuilderResponse): number {
  const cryptoRanges = response.allocation_ranges.filter(
    (range) => range.bucket === "bitcoin" || range.bucket === "ethereum",
  );
  return Math.max(0, ...cryptoRanges.map((range) => range.maximum_bps));
}

function sanitizeBps(value: number): number {
  if (!Number.isFinite(value)) {
    return 0;
  }
  return Math.max(0, Math.round(value));
}

function readAnswers(value: unknown): PortfolioBuilderRequest | null {
  if (!isRecord(value)) {
    return null;
  }
  const defaults = createDefaultProfileAnswers();
  const candidate: PortfolioBuilderRequest = {
    goal: readOption(value.goal, [
      "long_term_wealth",
      "retirement",
      "home_purchase",
      "capital_preservation",
      "future_income",
      "learning",
    ], defaults.goal),
    time_horizon: readOption(value.time_horizon, [
      "under_2",
      "2_to_5",
      "5_to_10",
      "10_to_20",
      "over_20",
    ], defaults.time_horizon),
    liquidity_timing: readOption(value.liquidity_timing, [
      "under_2",
      "2_to_5",
      "over_5",
      "unlikely",
    ], defaults.liquidity_timing),
    emergency_reserve: readOption(value.emergency_reserve, [
      "none",
      "partial",
      "adequate",
      "strong",
    ], defaults.emergency_reserve),
    income_stability: readOption(value.income_stability, [
      "uncertain",
      "moderately_stable",
      "stable",
      "highly_stable_with_buffer",
    ], defaults.income_stability),
    known_expense: readOption(value.known_expense, [
      "required_soon",
      "possible",
      "not_expected",
    ], defaults.known_expense),
    loss_capacity: readOption(value.loss_capacity, [
      "major_harm",
      "difficult_manageable",
      "uncomfortable",
      "manageable",
    ], defaults.loss_capacity),
    loss_reaction: readOption(value.loss_reaction, [
      "sell_most",
      "reduce_risk",
      "wait",
      "continue_contributions",
      "consider_adding",
    ], defaults.loss_reaction),
    experience: readOption(value.experience, [
      "none",
      "basic_index_funds",
      "diversified_portfolios",
      "bonds_factors_strategies",
      "advanced",
    ], defaults.experience),
    contribution_pattern: readOption(value.contribution_pattern, [
      "one_time",
      "monthly",
      "irregular",
      "combination",
    ], defaults.contribution_pattern),
    product_preference: readOption(value.product_preference, [
      "index_mutual_funds_only",
      "ucits_etfs_only",
      "either",
      "no_preference",
    ], defaults.product_preference),
    broad_diversified_only: readBoolean(
      value.broad_diversified_only,
      defaults.broad_diversified_only,
    ),
    exclude_thematic_sector: readBoolean(
      value.exclude_thematic_sector,
      defaults.exclude_thematic_sector,
    ),
    crypto_preference: readOption(value.crypto_preference, [
      "no_crypto",
      "bitcoin_only",
      "bitcoin_and_ethereum",
    ], defaults.crypto_preference),
  };
  return candidate;
}

function readOption<T extends string>(
  value: unknown,
  options: readonly T[],
  fallback: T,
): T {
  return typeof value === "string" && options.includes(value as T)
    ? (value as T)
    : fallback;
}

function readBoolean(value: unknown, fallback: boolean): boolean {
  return typeof value === "boolean" ? value : fallback;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
