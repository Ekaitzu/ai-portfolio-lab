"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { StatusBanner } from "@/components/feedback/status-banner";
import { SectionCard } from "@/components/layout/section-card";
import { usePortfolioContext } from "@/components/providers/portfolio-provider";
import { Button } from "@/components/ui/button";
import { buildEducationalPortfolio } from "@/lib/api";
import {
  applyBuilderRowsToConfig,
  bpsToPercent,
  createDefaultProfileAnswers,
  createEditableRows,
  createProfileBuilderDraft,
  inferCryptoCapBps,
  parseProfileBuilderDraft,
  PROFILE_BUILDER_DRAFT_KEY,
  sumEditableBps,
  updateEditableRowInstrument,
  updateEditableRowWeight,
  validateEditableRows,
  type EditableBuilderRow,
} from "@/lib/profile-builder";
import type {
  BuilderInstrumentCandidate,
  PortfolioBuilderRequest,
  PortfolioBuilderResponse,
} from "@/lib/types";

type StepId =
  | "goal"
  | "time"
  | "resilience"
  | "loss"
  | "experience"
  | "review"
  | "result"
  | "apply";

type Option<T extends string> = {
  value: T;
  label: string;
  description: string;
};

const STEPS: Array<{ id: StepId; label: string }> = [
  { id: "goal", label: "Goal" },
  { id: "time", label: "Time and liquidity" },
  { id: "resilience", label: "Financial resilience" },
  { id: "loss", label: "Market declines" },
  { id: "experience", label: "Preferences" },
  { id: "review", label: "Review" },
  { id: "result", label: "Result" },
  { id: "apply", label: "Edit and apply" },
];

const DISCLOSURE =
  "This is an educational model generated from your answers. It is not personal financial advice or a regulated suitability assessment.";

export function ProfileBuilderFlow() {
  const router = useRouter();
  const portfolio = usePortfolioContext();
  const [answers, setAnswers] = useState<PortfolioBuilderRequest>(
    createDefaultProfileAnswers,
  );
  const [stepIndex, setStepIndex] = useState(0);
  const [hydrated, setHydrated] = useState(false);
  const [result, setResult] = useState<PortfolioBuilderResponse | null>(null);
  const [editableRows, setEditableRows] = useState<EditableBuilderRow[]>([]);
  const [wasEdited, setWasEdited] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const allCandidates = useMemo(
    () => [
      ...(result?.proposed_instruments ?? []),
      ...(result?.alternative_instruments ?? []),
    ],
    [result],
  );
  const cryptoCapBps = result ? inferCryptoCapBps(result) : 0;
  const editIssues = result
    ? validateEditableRows(editableRows, allCandidates, cryptoCapBps)
    : [];
  const currentStep = STEPS[stepIndex];

  useEffect(() => {
    const parsed = parseProfileBuilderDraft(
      window.sessionStorage.getItem(PROFILE_BUILDER_DRAFT_KEY),
    );
    setAnswers(parsed.answers);
    setHydrated(true);
  }, []);

  useEffect(() => {
    if (!hydrated) {
      return;
    }
    window.sessionStorage.setItem(
      PROFILE_BUILDER_DRAFT_KEY,
      JSON.stringify(createProfileBuilderDraft(answers)),
    );
  }, [answers, hydrated]);

  function updateAnswer<K extends keyof PortfolioBuilderRequest>(
    key: K,
    value: PortfolioBuilderRequest[K],
  ): void {
    setAnswers((current) => ({ ...current, [key]: value }));
    setResult(null);
    setEditableRows([]);
    setWasEdited(false);
  }

  async function submitBuild(): Promise<void> {
    setIsLoading(true);
    setError(null);
    try {
      const response = await buildEducationalPortfolio(answers);
      setResult(response);
      setEditableRows(createEditableRows(response));
      setWasEdited(false);
      setStepIndex(stepIdToIndex("result"));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Builder request failed.");
    } finally {
      setIsLoading(false);
    }
  }

  function clearAnswers(): void {
    const defaults = createDefaultProfileAnswers();
    window.sessionStorage.removeItem(PROFILE_BUILDER_DRAFT_KEY);
    setAnswers(defaults);
    setResult(null);
    setEditableRows([]);
    setWasEdited(false);
    setStepIndex(0);
  }

  function applyPortfolio(): void {
    if (!result || editIssues.length > 0) {
      return;
    }
    portfolio.updateConfig((current) => applyBuilderRowsToConfig(current, editableRows));
    window.sessionStorage.removeItem(PROFILE_BUILDER_DRAFT_KEY);
    router.push("/backtest");
  }

  function changeWeight(row: EditableBuilderRow, value: string): void {
    setEditableRows((current) =>
      updateEditableRowWeight(current, row.instrumentId, Number(value) * 100),
    );
    setWasEdited(true);
  }

  function changeInstrument(row: EditableBuilderRow, value: string): void {
    setEditableRows((current) =>
      updateEditableRowInstrument(current, row.exposureBucket, value),
    );
    setWasEdited(true);
  }

  return (
    <div className="space-y-6">
      <StatusBanner title="Educational builder" description={DISCLOSURE} />
      <Progress currentIndex={stepIndex} />
      {error ? (
        <StatusBanner title="Builder could not complete" description={error} tone="error" />
      ) : null}
      {currentStep.id === "goal" ? (
        <StepCard
          title="1. Goal"
          description="Choose the main reason for this educational model."
        >
          <RadioGroup
            legend="What is the main purpose?"
            name="goal"
            value={answers.goal}
            options={goalOptions}
            onChange={(value) => updateAnswer("goal", value)}
          />
        </StepCard>
      ) : null}
      {currentStep.id === "time" ? (
        <StepCard
          title="2. Time and liquidity"
          description="Money needed soon may not belong in volatile long-term assets."
        >
          <RadioGroup
            legend="Investment horizon"
            name="time_horizon"
            value={answers.time_horizon}
            options={horizonOptions}
            onChange={(value) => updateAnswer("time_horizon", value)}
          />
          <RadioGroup
            legend="When might you need a meaningful withdrawal?"
            name="liquidity_timing"
            value={answers.liquidity_timing}
            options={liquidityOptions}
            onChange={(value) => updateAnswer("liquidity_timing", value)}
          />
        </StepCard>
      ) : null}
      {currentStep.id === "resilience" ? (
        <StepCard
          title="3. Financial resilience"
          description="These answers affect practical risk capacity, not personal advice."
        >
          <RadioGroup
            legend="Separate emergency reserve"
            name="emergency_reserve"
            value={answers.emergency_reserve}
            options={reserveOptions}
            onChange={(value) => updateAnswer("emergency_reserve", value)}
          />
          <RadioGroup
            legend="Income stability"
            name="income_stability"
            value={answers.income_stability}
            options={incomeOptions}
            onChange={(value) => updateAnswer("income_stability", value)}
          />
          <RadioGroup
            legend="Known major expense"
            name="known_expense"
            value={answers.known_expense}
            options={expenseOptions}
            onChange={(value) => updateAnswer("known_expense", value)}
          />
        </StepCard>
      ) : null}
      {currentStep.id === "loss" ? (
        <StepCard
          title="4. Reaction to losses"
          description="The example is fixed and illustrative, not a forecast."
        >
          <RadioGroup
            legend="If an illustrative 10,000 portfolio temporarily fell to 7,000..."
            name="loss_reaction"
            value={answers.loss_reaction}
            options={lossReactionOptions}
            onChange={(value) => updateAnswer("loss_reaction", value)}
          />
          <RadioGroup
            legend="What would a major temporary decline mean financially?"
            name="loss_capacity"
            value={answers.loss_capacity}
            options={lossCapacityOptions}
            onChange={(value) => updateAnswer("loss_capacity", value)}
          />
        </StepCard>
      ) : null}
      {currentStep.id === "experience" ? (
        <StepCard
          title="5. Experience and preferences"
          description="Experience changes explanation depth, not financial capacity."
        >
          <RadioGroup
            legend="Investing experience"
            name="experience"
            value={answers.experience}
            options={experienceOptions}
            onChange={(value) => updateAnswer("experience", value)}
          />
          <RadioGroup
            legend="Contribution pattern"
            name="contribution_pattern"
            value={answers.contribution_pattern}
            options={contributionOptions}
            onChange={(value) => updateAnswer("contribution_pattern", value)}
          />
          <RadioGroup
            legend="Product preference"
            name="product_preference"
            value={answers.product_preference}
            options={productOptions}
            onChange={(value) => updateAnswer("product_preference", value)}
          />
          <RadioGroup
            legend="Crypto preference"
            name="crypto_preference"
            value={answers.crypto_preference}
            options={cryptoOptions}
            onChange={(value) => updateAnswer("crypto_preference", value)}
          />
          <fieldset className="space-y-3 rounded-lg border border-slate-200 p-4">
            <legend className="px-1 text-sm font-semibold text-slate-900">
              Optional exclusions
            </legend>
            <Checkbox
              label="Prefer only broad diversified instruments"
              checked={answers.broad_diversified_only}
              onChange={(checked) => updateAnswer("broad_diversified_only", checked)}
            />
            <Checkbox
              label="Exclude thematic and sector instruments"
              checked={answers.exclude_thematic_sector}
              onChange={(checked) => updateAnswer("exclude_thematic_sector", checked)}
            />
          </fieldset>
        </StepCard>
      ) : null}
      {currentStep.id === "review" ? (
        <ReviewStep answers={answers} onSubmit={() => void submitBuild()} loading={isLoading} />
      ) : null}
      {currentStep.id === "result" && result ? (
        <ResultStep
          result={result}
          onEditApply={() => setStepIndex(stepIdToIndex("apply"))}
        />
      ) : null}
      {currentStep.id === "apply" && result ? (
        <ApplyStep
          result={result}
          rows={editableRows}
          candidates={allCandidates}
          issues={editIssues}
          wasEdited={wasEdited}
          onWeightChange={changeWeight}
          onInstrumentChange={changeInstrument}
          onApply={applyPortfolio}
          onCancel={() => setStepIndex(stepIdToIndex("result"))}
        />
      ) : null}
      <div className="flex flex-wrap justify-between gap-3">
        <Button
          type="button"
          className="bg-white text-slate-900 ring-1 ring-slate-200 hover:bg-slate-50"
          onClick={clearAnswers}
        >
          Clear profile answers
        </Button>
        <div className="flex gap-3">
          <Button
            type="button"
            className="bg-white text-slate-900 ring-1 ring-slate-200 hover:bg-slate-50"
            disabled={stepIndex === 0}
            onClick={() => setStepIndex((current) => Math.max(0, current - 1))}
          >
            Back
          </Button>
          {stepIndex < stepIdToIndex("review") ? (
            <Button
              type="button"
              onClick={() =>
                setStepIndex((current) => Math.min(stepIdToIndex("review"), current + 1))
              }
            >
              Next
            </Button>
          ) : null}
        </div>
      </div>
    </div>
  );
}

function Progress({ currentIndex }: { currentIndex: number }) {
  return (
    <nav aria-label="Builder progress" className="grid gap-2 md:grid-cols-4">
      {STEPS.map((step, index) => (
        <div
          key={step.id}
          className={[
            "rounded-md border px-3 py-2 text-sm",
            index === currentIndex
              ? "border-teal-700 bg-teal-50 text-teal-950"
              : "border-slate-200 bg-white text-slate-600",
          ].join(" ")}
          aria-current={index === currentIndex ? "step" : undefined}
        >
          {index + 1}. {step.label}
        </div>
      ))}
    </nav>
  );
}

function StepCard({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <SectionCard title={title} description={description}>
      <div className="space-y-5">{children}</div>
    </SectionCard>
  );
}

function RadioGroup<T extends string>({
  legend,
  name,
  value,
  options,
  onChange,
}: {
  legend: string;
  name: string;
  value: T;
  options: Array<Option<T>>;
  onChange: (value: T) => void;
}) {
  return (
    <fieldset className="space-y-3 rounded-lg border border-slate-200 p-4">
      <legend className="px-1 text-sm font-semibold text-slate-900">{legend}</legend>
      <div className="grid gap-3 md:grid-cols-2">
        {options.map((option) => (
          <label
            key={option.value}
            className="flex cursor-pointer gap-3 rounded-md border border-slate-200 bg-white p-3 text-sm focus-within:ring-2 focus-within:ring-teal-700"
          >
            <input
              type="radio"
              name={name}
              value={option.value}
              checked={value === option.value}
              onChange={() => onChange(option.value)}
              className="mt-1"
            />
            <span>
              <span className="block font-medium text-slate-950">{option.label}</span>
              <span className="block leading-6 text-slate-500">
                {option.description}
              </span>
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

function Checkbox({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}) {
  return (
    <label className="flex items-center gap-3 text-sm text-slate-700">
      <input
        type="checkbox"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
      />
      {label}
    </label>
  );
}

function ReviewStep({
  answers,
  onSubmit,
  loading,
}: {
  answers: PortfolioBuilderRequest;
  onSubmit: () => void;
  loading: boolean;
}) {
  return (
    <SectionCard
      title="6. Review answers"
      description="Confirm the questionnaire before generating the educational model."
      action={
        <Button type="button" onClick={onSubmit} disabled={loading}>
          {loading ? "Building..." : "Build educational model"}
        </Button>
      }
    >
      <dl className="grid gap-3 sm:grid-cols-2">
        {Object.entries(answers).map(([key, value]) => (
          <div key={key} className="rounded-md border border-slate-200 p-3">
            <dt className="text-xs font-semibold uppercase text-slate-500">
              {formatLabel(key)}
            </dt>
            <dd className="mt-1 text-sm text-slate-900">{formatValue(value)}</dd>
          </div>
        ))}
      </dl>
    </SectionCard>
  );
}

function ResultStep({
  result,
  onEditApply,
}: {
  result: PortfolioBuilderResponse;
  onEditApply: () => void;
}) {
  return (
    <div className="space-y-4">
      <SectionCard title="7. Educational result" description={DISCLOSURE}>
        <div className="grid gap-3 md:grid-cols-4">
          {result.dimension_assessments.map((dimension) => (
            <div key={dimension.name} className="rounded-md bg-slate-50 p-3">
              <div className="text-xs font-semibold uppercase text-slate-500">
                {formatLabel(dimension.name)}
              </div>
              <div className="mt-1 font-semibold text-slate-950">
                {formatLabel(dimension.level)}
              </div>
              <p className="mt-2 text-sm leading-6 text-slate-600">
                {dimension.description}
              </p>
            </div>
          ))}
        </div>
      </SectionCard>
      {result.triggered_blockers.length > 0 ? (
        <StatusBanner
          tone="warning"
          title="No long-term market portfolio generated"
          description="The triggered constraints suggest focusing on liquidity, reserves, and capital-loss risk before creating a market portfolio model."
        />
      ) : null}
      <SectionCard
        title={result.profile_label}
        description="Allocation ranges and exact example weights are educational, not advice."
        action={
          result.can_apply ? (
            <Button type="button" onClick={onEditApply}>
              Review and use this illustrative portfolio
            </Button>
          ) : undefined
        }
      >
        <div className="grid gap-4 lg:grid-cols-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-950">
              Exact example allocation
            </h3>
            <RowsTable rows={result.selected_allocation_bps ?? []} />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-slate-950">
              Real instruments
            </h3>
            <CandidateList candidates={result.proposed_instruments} />
          </div>
        </div>
      </SectionCard>
      <SectionCard title="Why this model was produced">
        <ul className="space-y-2 text-sm leading-6 text-slate-600">
          {result.reasons.map((reason) => (
            <li key={reason.rule_id}>
              <span className="font-semibold text-slate-900">{reason.rule_id}:</span>{" "}
              {reason.explanation}
            </li>
          ))}
        </ul>
      </SectionCard>
      {result.alternative_instruments.length > 0 ? (
        <SectionCard title="Alternative catalog entries">
          <CandidateList candidates={result.alternative_instruments} />
        </SectionCard>
      ) : null}
    </div>
  );
}

function ApplyStep({
  result,
  rows,
  candidates,
  issues,
  wasEdited,
  onWeightChange,
  onInstrumentChange,
  onApply,
  onCancel,
}: {
  result: PortfolioBuilderResponse;
  rows: EditableBuilderRow[];
  candidates: BuilderInstrumentCandidate[];
  issues: string[];
  wasEdited: boolean;
  onWeightChange: (row: EditableBuilderRow, value: string) => void;
  onInstrumentChange: (row: EditableBuilderRow, value: string) => void;
  onApply: () => void;
  onCancel: () => void;
}) {
  const candidatesByBucket = new Map<string, BuilderInstrumentCandidate[]>();
  for (const candidate of candidates) {
    const existing = candidatesByBucket.get(candidate.exposure_bucket) ?? [];
    candidatesByBucket.set(candidate.exposure_bucket, [...existing, candidate]);
  }
  return (
    <SectionCard
      title={wasEdited ? "User-edited illustrative portfolio" : "8. Edit and apply"}
      description={`Originally generated from: ${result.profile_label}. Historical readiness still needs to be checked before simulation.`}
    >
      <div className="space-y-4">
        {issues.length > 0 ? (
          <StatusBanner
            tone="warning"
            title="Review needed"
            description={issues.join(" ")}
          />
        ) : null}
        <div className="overflow-x-auto rounded-lg border border-slate-200">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500">
              <tr>
                <th className="px-3 py-2">Exposure</th>
                <th className="px-3 py-2">Instrument</th>
                <th className="px-3 py-2">Weight</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {rows.map((row) => (
                <tr key={row.exposureBucket}>
                  <td className="px-3 py-2">{formatLabel(row.exposureBucket)}</td>
                  <td className="px-3 py-2">
                    <select
                      className="w-full rounded-md border border-slate-300 px-2 py-1"
                      value={row.instrumentId}
                      onChange={(event) => onInstrumentChange(row, event.target.value)}
                    >
                      {(candidatesByBucket.get(row.exposureBucket) ?? []).map(
                        (candidate) => (
                          <option
                            key={candidate.instrument_id}
                            value={candidate.instrument_id}
                            disabled={!candidate.available_for_simulation}
                          >
                            {candidate.short_name} ({candidate.isin ?? candidate.instrument_id})
                          </option>
                        ),
                      )}
                    </select>
                  </td>
                  <td className="px-3 py-2">
                    <input
                      className="w-28 rounded-md border border-slate-300 px-2 py-1 text-right"
                      type="number"
                      min="0"
                      step="0.01"
                      value={(row.weightBps / 100).toFixed(2)}
                      onChange={(event) => onWeightChange(row, event.target.value)}
                    />
                  </td>
                </tr>
              ))}
            </tbody>
            <tfoot>
              <tr>
                <td className="px-3 py-2 font-semibold" colSpan={2}>
                  Total
                </td>
                <td className="px-3 py-2 font-semibold">
                  {bpsToPercent(sumEditableBps(rows))}
                </td>
              </tr>
            </tfoot>
          </table>
        </div>
        <div className="flex flex-wrap gap-3">
          <Button type="button" disabled={issues.length > 0} onClick={onApply}>
            Confirm and open Build & Simulate
          </Button>
          <Button
            type="button"
            className="bg-white text-slate-900 ring-1 ring-slate-200 hover:bg-slate-50"
            onClick={onCancel}
          >
            Cancel
          </Button>
        </div>
      </div>
    </SectionCard>
  );
}

function RowsTable({ rows }: { rows: Array<{ bucket: string; weight_bps: number }> }) {
  if (rows.length === 0) {
    return <p className="text-sm text-slate-500">No applicable allocation.</p>;
  }
  return (
    <ul className="mt-3 space-y-2 text-sm text-slate-700">
      {rows.map((row) => (
        <li key={row.bucket} className="flex justify-between gap-4">
          <span>{formatLabel(row.bucket)}</span>
          <span className="font-medium text-slate-950">{bpsToPercent(row.weight_bps)}</span>
        </li>
      ))}
    </ul>
  );
}

function CandidateList({ candidates }: { candidates: BuilderInstrumentCandidate[] }) {
  if (candidates.length === 0) {
    return (
      <p className="mt-3 text-sm text-slate-500">
        No simulation-applicable instrument candidates are attached to this result.
      </p>
    );
  }
  return (
    <div className="mt-3 grid gap-3">
      {candidates.map((candidate) => (
        <article
          key={`${candidate.exposure_bucket}-${candidate.instrument_id}`}
          className="rounded-md border border-slate-200 p-3 text-sm"
        >
          <div className="font-semibold text-slate-950">{candidate.short_name}</div>
          <div className="mt-1 text-slate-600">{candidate.legal_name}</div>
          <div className="mt-2 text-xs text-slate-500">
            {candidate.instrument_id} · ISIN {candidate.isin ?? "not available"} ·{" "}
            {candidate.available_for_simulation ? "Exact history" : "Reference only"}
          </div>
          <p className="mt-2 leading-6 text-slate-600">{candidate.reason}</p>
        </article>
      ))}
    </div>
  );
}

function stepIdToIndex(stepId: StepId): number {
  return STEPS.findIndex((step) => step.id === stepId);
}

function formatLabel(value: string): string {
  return value.replaceAll("_", " ").replaceAll("-", " ");
}

function formatValue(value: unknown): string {
  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }
  return String(value).replaceAll("_", " ");
}

const goalOptions: Array<Option<PortfolioBuilderRequest["goal"]>> = [
  { value: "long_term_wealth", label: "Long-term wealth", description: "A broad, long-horizon educational model." },
  { value: "retirement", label: "Retirement", description: "Planning around a future retirement objective." },
  { value: "home_purchase", label: "Future home purchase", description: "Highlights liquidity and capital-loss limits." },
  { value: "capital_preservation", label: "Preserve capital", description: "Emphasizes practical loss capacity." },
  { value: "future_income", label: "Future income", description: "A model for later income needs, not current payouts." },
  { value: "learning", label: "Learning", description: "Explore portfolio trade-offs without advice wording." },
];

const horizonOptions: Array<Option<PortfolioBuilderRequest["time_horizon"]>> = [
  { value: "under_2", label: "Less than 2 years", description: "Usually too short for volatile long-term assets." },
  { value: "2_to_5", label: "2 to 5 years", description: "Shorter horizon with stronger allocation caps." },
  { value: "5_to_10", label: "5 to 10 years", description: "Medium horizon with meaningful uncertainty." },
  { value: "10_to_20", label: "10 to 20 years", description: "Long horizon where volatility may be more tolerable." },
  { value: "over_20", label: "More than 20 years", description: "Very long horizon, still with market risk." },
];

const liquidityOptions: Array<Option<PortfolioBuilderRequest["liquidity_timing"]>> = [
  { value: "under_2", label: "Within 2 years", description: "Blocks a long-term market model." },
  { value: "2_to_5", label: "2 to 5 years", description: "Caps risk exposure." },
  { value: "over_5", label: "After 5 years", description: "Moderate liquidity need." },
  { value: "unlikely", label: "Unlikely", description: "Lower liquidity need for this model." },
];

const reserveOptions: Array<Option<PortfolioBuilderRequest["emergency_reserve"]>> = [
  { value: "none", label: "No separate reserve", description: "Can block a model with uncertain income." },
  { value: "partial", label: "Partial reserve", description: "May cap market exposure." },
  { value: "adequate", label: "Adequate reserve", description: "Supports practical resilience." },
  { value: "strong", label: "Strong reserve", description: "More buffer for unexpected needs." },
];

const incomeOptions: Array<Option<PortfolioBuilderRequest["income_stability"]>> = [
  { value: "uncertain", label: "Unstable or uncertain", description: "Raises liquidity and reserve concerns." },
  { value: "moderately_stable", label: "Moderately stable", description: "Some variability remains." },
  { value: "stable", label: "Stable", description: "A steadier income profile." },
  { value: "highly_stable_with_buffer", label: "Highly stable with buffer", description: "A stronger resilience input." },
];

const expenseOptions: Array<Option<PortfolioBuilderRequest["known_expense"]>> = [
  { value: "required_soon", label: "Required soon", description: "Blocks the long-term market model." },
  { value: "possible", label: "Possible", description: "Adds a cautionary warning." },
  { value: "not_expected", label: "Not expected", description: "No near-term expense constraint." },
];

const lossReactionOptions: Array<Option<PortfolioBuilderRequest["loss_reaction"]>> = [
  { value: "sell_most", label: "Sell most investments", description: "Very low emotional tolerance." },
  { value: "reduce_risk", label: "Reduce risk", description: "Lower tolerance for declines." },
  { value: "wait", label: "Wait without changing", description: "Moderate tolerance." },
  { value: "continue_contributions", label: "Continue planned contributions", description: "Higher tolerance." },
  { value: "consider_adding", label: "Consider adding more", description: "Very high tolerance, not a recommendation." },
];

const lossCapacityOptions: Array<Option<PortfolioBuilderRequest["loss_capacity"]>> = [
  { value: "major_harm", label: "Major financial harm", description: "Strongly limits practical risk capacity." },
  { value: "difficult_manageable", label: "Difficult but manageable", description: "Lower capacity." },
  { value: "uncomfortable", label: "Uncomfortable", description: "Moderate capacity." },
  { value: "manageable", label: "Manageable", description: "Higher capacity." },
];

const experienceOptions: Array<Option<PortfolioBuilderRequest["experience"]>> = [
  { value: "none", label: "No prior investing", description: "Uses more explanation." },
  { value: "basic_index_funds", label: "Basic index funds", description: "Some familiarity with pooled funds." },
  { value: "diversified_portfolios", label: "Diversified portfolios", description: "Comfort with multi-asset examples." },
  { value: "bonds_factors_strategies", label: "Bonds, factors or strategies", description: "More advanced concepts are familiar." },
  { value: "advanced", label: "Advanced market experience", description: "Does not increase risk capacity." },
];

const contributionOptions: Array<Option<PortfolioBuilderRequest["contribution_pattern"]>> = [
  { value: "one_time", label: "One-time", description: "Single starting amount." },
  { value: "monthly", label: "Monthly", description: "Regular planned contributions." },
  { value: "irregular", label: "Irregular", description: "Flexible contribution timing." },
  { value: "combination", label: "Combination", description: "Initial plus later contributions." },
];

const productOptions: Array<Option<PortfolioBuilderRequest["product_preference"]>> = [
  { value: "index_mutual_funds_only", label: "Index mutual funds only", description: "Reference-only today if exact histories are unavailable." },
  { value: "ucits_etfs_only", label: "UCITS ETFs only", description: "Use simulation-compatible exchange-traded products." },
  { value: "either", label: "Either", description: "Allow the catalog to use eligible exact-history instruments." },
  { value: "no_preference", label: "No preference", description: "Use the default catalog ranking." },
];

const cryptoOptions: Array<Option<PortfolioBuilderRequest["crypto_preference"]>> = [
  { value: "no_crypto", label: "No crypto", description: "Default behavior." },
  { value: "bitcoin_only", label: "Bitcoin only", description: "Optional capped high-volatility sleeve." },
  { value: "bitcoin_and_ethereum", label: "Bitcoin and Ethereum", description: "Uses a fixed educational split when permitted." },
];
