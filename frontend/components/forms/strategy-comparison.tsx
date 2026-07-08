"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";
import { DataSourcePanel } from "@/components/data/data-source-panel";
import { MetricInfo } from "@/components/education/metric-info";
import { ParameterInfo } from "@/components/education/parameter-info";
import { StrategyEducationCard } from "@/components/education/strategy-education-card";
import { EmptyState } from "@/components/feedback/empty-state";
import { LoadingState } from "@/components/feedback/loading-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { SectionCard } from "@/components/layout/section-card";
import { PortfolioSummary } from "@/components/portfolio/portfolio-summary";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { compareStrategies, isRecoverableDataSourceError } from "@/lib/api";
import { getStrategyEducation } from "@/lib/education/lookups";
import { SUPPORTED_STRATEGY_TYPES } from "@/lib/education/validation";
import { formatCurrency, formatPercent } from "@/lib/format";
import type { ConfiguredResult } from "@/lib/portfolio-state";
import type {
  RebalanceFrequency,
  StrategyComparisonResponse,
  StrategyComparisonRow,
  StrategyParametersRequest,
  StrategyType,
  TransactionPoint,
} from "@/lib/types";

const cashRequired = new Set<StrategyType>([
  "trend-following",
  "volatility-targeting",
]);

export function StrategyComparison() {
  const settings = usePortfolioSettings();
  const [selectedStrategies, setSelectedStrategies] = useState<StrategyType[]>([
    "buy-and-hold",
    "periodic-rebalance",
    "momentum-12m",
  ]);
  const [strategyFrequency, setStrategyFrequency] =
    useState<RebalanceFrequency>("monthly");
  const [lookbackPeriods, setLookbackPeriods] = useState(252);
  const [topN, setTopN] = useState(1);
  const [trendWindow, setTrendWindow] = useState(200);
  const [volatilityWindow, setVolatilityWindow] = useState(63);
  const [targetVolatilityPercent, setTargetVolatilityPercent] = useState(10);
  const [cashLikeAsset, setCashLikeAsset] = useState("None");
  const [result, setResult] =
    useState<ConfiguredResult<StrategyComparisonResponse> | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const strategyFingerprint = [
    settings.fingerprint,
    selectedStrategies.join(","),
    strategyFrequency,
    lookbackPeriods,
    topN,
    trendWindow,
    volatilityWindow,
    targetVolatilityPercent,
    cashLikeAsset,
  ].join("|");
  const resultIsStale =
    result !== null && result.fingerprint !== strategyFingerprint;

  const includesMomentum = selectedStrategies.includes("momentum-12m");
  const includesTrend = selectedStrategies.includes("trend-following");
  const includesVolatilityTargeting =
    selectedStrategies.includes("volatility-targeting");
  const includesInverseVolatility =
    selectedStrategies.includes("inverse-volatility");
  const needsFrequency = selectedStrategies.some(
    (strategy) => strategy !== "buy-and-hold",
  );
  const needsDefensiveHolding = selectedStrategies.some((strategyType) =>
    cashRequired.has(strategyType),
  );
  const defensiveOptions = settings.selectedInstrumentIds.filter(
    (instrumentId) =>
      settings.getInstrumentInfo(instrumentId)?.available_as_defensive_asset,
  );

  function toggleStrategy(strategyType: StrategyType): void {
    setSelectedStrategies((current) =>
      current.includes(strategyType)
        ? current.filter((item) => item !== strategyType)
        : [...current, strategyType],
    );
  }

  async function handleSubmit(): Promise<void> {
    setError(null);
    setResult(null);
    if (selectedStrategies.length === 0) {
      setError(new Error("Choose at least one educational approach."));
      return;
    }
    if (needsDefensiveHolding && cashLikeAsset === "None") {
      setError(new Error("Trend and volatility rules need a defensive holding."));
      return;
    }
    if (
      cashLikeAsset !== "None" &&
      !defensiveOptions.includes(cashLikeAsset)
    ) {
      setError(
        new Error("The defensive holding must be part of the saved portfolio."),
      );
      return;
    }

    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(new Error(requestError ?? "Portfolio settings are incomplete."));
      return;
    }

    setIsLoading(true);
    try {
      setResult({
        fingerprint: strategyFingerprint,
        value: await compareStrategies({
          ...request,
          strategies: selectedStrategies.map(buildStrategyParameters),
        }),
      });
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught
          : new Error("Approach comparison failed."),
      );
    } finally {
      setIsLoading(false);
    }
  }

  function handleUseSavedDataOnly(): void {
    settings.setDataMode("cache_only");
    setError(null);
    setResult(null);
  }

  function buildStrategyParameters(
    strategyType: StrategyType,
  ): StrategyParametersRequest {
    return {
      strategy_type: strategyType,
      rebalance_frequency: strategyFrequency,
      lookback_periods: lookbackPeriods,
      top_n: topN,
      trend_window: trendWindow,
      volatility_window: volatilityWindow,
      target_volatility: targetVolatilityPercent / 100,
      defensive_instrument_id: cashLikeAsset === "None" ? null : cashLikeAsset,
    };
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSummary title="Portfolio used for approach comparison" />
        <Card>
          <CardHeader>
            <CardTitle>Approaches to compare</CardTitle>
            <p className="text-sm leading-6 text-slate-500">
              These are educational rules, not recommendations or forecasts.
            </p>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-2">
              {SUPPORTED_STRATEGY_TYPES.map((strategyType) => {
                const education = getStrategyEducation(strategyType);
                return (
                  <div
                    key={strategyType}
                    className="rounded-md border border-slate-200 bg-white p-3 text-sm"
                  >
                    <label className="flex items-center gap-2 font-medium text-slate-950">
                      <input
                        type="checkbox"
                        checked={selectedStrategies.includes(strategyType)}
                        onChange={() => toggleStrategy(strategyType)}
                      />
                      {education.title}
                    </label>
                    <div className="mt-3">
                      <StrategyEducationCard
                        strategyType={strategyType}
                        selected={selectedStrategies.includes(strategyType)}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
            <details className="rounded-lg border border-slate-200 bg-slate-50 p-4">
              <summary className="cursor-pointer text-sm font-semibold text-slate-950">
                Advanced approach settings
              </summary>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {needsFrequency ? (
                  <div className="space-y-1 text-sm text-slate-600">
                    <label>
                      Strategy frequency
                      <select
                        className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                        value={strategyFrequency}
                        onChange={(event) =>
                          setStrategyFrequency(
                            event.target.value as RebalanceFrequency,
                          )
                        }
                      >
                        <option value="monthly">Monthly</option>
                        <option value="quarterly">Quarterly</option>
                        <option value="yearly">Yearly</option>
                      </select>
                    </label>
                    <ParameterInfo parameterId="strategy_frequency" />
                  </div>
                ) : null}
                {needsDefensiveHolding ? (
                  <div className="space-y-1 text-sm text-slate-600">
                    <label>
                      Defensive holding
                      <select
                        className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                        value={cashLikeAsset}
                        onChange={(event) => setCashLikeAsset(event.target.value)}
                      >
                        <option value="None">None</option>
                        {defensiveOptions.map((symbol) => (
                          <option key={symbol} value={symbol}>
                            {settings.getAssetInfo(symbol)?.friendly_name ?? symbol} (
                            {symbol})
                          </option>
                        ))}
                      </select>
                    </label>
                    <ParameterInfo parameterId="defensive_holding" />
                  </div>
                ) : null}
                {includesMomentum ? (
                  <>
                    <div className="space-y-1 text-sm text-slate-600">
                      <label>
                        Past days used for momentum
                        <Input
                          type="number"
                          min={1}
                          value={lookbackPeriods}
                          onChange={(event) =>
                            setLookbackPeriods(Number(event.target.value))
                          }
                        />
                      </label>
                      <ParameterInfo parameterId="momentum_lookback" />
                    </div>
                    <div className="space-y-1 text-sm text-slate-600">
                      <label>
                        Assets included by the rule
                        <Input
                          type="number"
                          min={1}
                          value={topN}
                          onChange={(event) => setTopN(Number(event.target.value))}
                        />
                      </label>
                      <ParameterInfo parameterId="momentum_top_n" />
                    </div>
                  </>
                ) : null}
                {includesTrend ? (
                  <div className="space-y-1 text-sm text-slate-600">
                    <label>
                      Trend average length
                      <Input
                        type="number"
                        min={2}
                        value={trendWindow}
                        onChange={(event) =>
                          setTrendWindow(Number(event.target.value))
                        }
                      />
                    </label>
                    <ParameterInfo parameterId="trend_window" />
                  </div>
                ) : null}
                {includesVolatilityTargeting || includesInverseVolatility ? (
                  <div className="space-y-1 text-sm text-slate-600">
                    <label>
                      Days used to estimate swings
                      <Input
                        type="number"
                        min={2}
                        value={volatilityWindow}
                        onChange={(event) =>
                          setVolatilityWindow(Number(event.target.value))
                        }
                      />
                    </label>
                    <ParameterInfo parameterId="volatility_window" />
                  </div>
                ) : null}
                {includesVolatilityTargeting ? (
                  <div className="space-y-1 text-sm text-slate-600">
                    <label>
                      Risk target (%)
                      <Input
                        type="number"
                        min={0.01}
                        value={targetVolatilityPercent}
                        onChange={(event) =>
                          setTargetVolatilityPercent(Number(event.target.value))
                        }
                      />
                    </label>
                    <ParameterInfo parameterId="volatility_target" />
                  </div>
                ) : null}
              </div>
            </details>
          </CardContent>
        </Card>
        {error ? (
          <StatusBanner
            tone="error"
            title="Approach comparison could not run"
            description={error.message}
            action={
              isRecoverableDataSourceError(error) ? (
                <div className="flex flex-wrap gap-2">
                  <button
                    className="rounded-md border border-rose-200 bg-white px-3 py-2 text-xs font-medium text-rose-950 shadow-sm"
                    disabled={isLoading}
                    onClick={handleSubmit}
                    type="button"
                  >
                    {settings.dataMode === "cache_only"
                      ? "Retry saved data"
                      : "Retry real market data"}
                  </button>
                  {settings.dataMode !== "cache_only" ? (
                    <button
                      className="rounded-md border border-rose-200 bg-white px-3 py-2 text-xs font-medium text-rose-950 shadow-sm"
                      onClick={handleUseSavedDataOnly}
                      type="button"
                    >
                      Use saved market data only
                    </button>
                  ) : null}
                </div>
              ) : undefined
            }
          />
        ) : null}
        {isLoading ? <LoadingState label="Comparing educational approaches..." /> : null}
        <Button
          type="button"
          onClick={handleSubmit}
          disabled={isLoading}
          className="w-full sm:w-auto"
        >
          {isLoading ? "Comparing..." : "Run Approach Comparison"}
        </Button>
      </section>

      <section className="space-y-4">
        {result && !resultIsStale ? (
          <StrategyResults result={result.value} />
        ) : resultIsStale ? (
          <>
            <StatusBanner
              title="Run needed"
              description="Portfolio or approach settings changed after the last run. Run the comparison again to see current results."
              tone="warning"
            />
            <StrategyEmptyState />
          </>
        ) : (
          <StrategyEmptyState />
        )}
      </section>
    </div>
  );
}

function StrategyResults({ result }: { result: StrategyComparisonResponse }) {
  const firstRun = result.runs[0];
  const reportingCurrency = result.data_source.reporting_currency;
  const comparisonColumns = makeComparisonColumns(reportingCurrency);
  const transactionColumns = makeTransactionColumns(reportingCurrency);
  return (
    <>
      <DataSourcePanel dataSource={result.data_source} />
      <div className="grid gap-4 sm:grid-cols-3">
        <MetricCard
          label="Approaches"
          value={String(result.runs.length)}
          caption="Educational comparison"
          tone="accent"
        />
        <MetricCard
          label="Reference final value"
          value={formatCurrency(
            firstRun.portfolio_values.at(-1)?.value ?? 0,
            reportingCurrency,
          )}
          caption={firstRun.name}
          info={<MetricInfo metricId="final_value" compact />}
        />
        <MetricCard
          label="Reference max drawdown"
          value={formatPercent(firstRun.metrics.max_drawdown)}
          caption="Time-weighted returns"
          tone="negative"
          info={<MetricInfo metricId="max_drawdown" compact />}
        />
      </div>

      <SectionCard
        title="Comparison table"
        description="Existing portfolio metrics for each educational rule."
      >
        <MetricInfo metricId="cagr" />
        <DataTable rows={result.comparison} columns={comparisonColumns} />
      </SectionCard>

      <SectionCard
        title="Portfolio value curves"
        description="Historical account-value paths for selected educational rules."
      >
        <MetricInfo metricId="final_value" />
        <TimeSeriesLineChart
          series={result.runs.map((run) => ({
            name: run.name,
            data: run.portfolio_values,
          }))}
          valueFormatter={(value) => formatCurrency(value, reportingCurrency)}
        />
      </SectionCard>

      <SectionCard
        title="Drawdown curves"
        description="Drawdowns derived from time-weighted returns."
      >
        <MetricInfo metricId="max_drawdown" />
        <TimeSeriesLineChart
          series={result.runs.map((run) => ({
            name: run.name,
            data: run.drawdown,
          }))}
          valueFormatter={formatPercent}
        />
      </SectionCard>

      <SectionCard
        title="Transaction logs"
        description="Per-approach transaction logs from the shared backtesting engine."
        contentClassName="space-y-3"
      >
        <MetricInfo metricId="transaction_count" />
        {result.runs.map((run) => (
          <details key={run.name} className="rounded-md border border-slate-200 p-3">
            <summary className="cursor-pointer text-sm font-medium text-slate-950">
              {run.name}
            </summary>
            <div className="mt-3">
              <DataTable rows={run.transactions} columns={transactionColumns} />
            </div>
          </details>
        ))}
      </SectionCard>
    </>
  );
}

function StrategyEmptyState() {
  return (
    <EmptyState
      title="Approach comparison ready"
      description="Run an educational comparison to inspect value curves, drawdowns, summary metrics, and transaction logs."
    />
  );
}

function makeComparisonColumns(currency: string) {
  return [
  {
    key: "strategy",
    header: "Approach",
    render: (row: StrategyComparisonRow) => row.strategy,
  },
  {
    key: "final_value",
    header: "Final value",
    align: "right" as const,
    render: (row: StrategyComparisonRow) => formatCurrency(row.final_value, currency),
  },
  {
    key: "total_return",
    header: "Total return",
    align: "right" as const,
    render: (row: StrategyComparisonRow) => formatPercent(row.total_return),
  },
  {
    key: "max_drawdown",
    header: "Max drawdown",
    align: "right" as const,
    render: (row: StrategyComparisonRow) => formatPercent(row.max_drawdown),
  },
  {
    key: "sharpe_ratio",
    header: "Sharpe",
    align: "right" as const,
    render: (row: StrategyComparisonRow) => row.sharpe_ratio.toFixed(2),
  },
  ];
}

function makeTransactionColumns(currency: string) {
  return [
  {
    key: "date",
    header: "Date",
    render: (row: TransactionPoint) => row.date,
  },
  {
    key: "asset",
    header: "Asset",
    render: (row: TransactionPoint) => row.asset,
  },
  {
    key: "trade_value",
    header: "Trade value",
    align: "right" as const,
    render: (row: TransactionPoint) => formatCurrency(row.trade_value, currency),
  },
  {
    key: "cost",
    header: "Cost",
    align: "right" as const,
    render: (row: TransactionPoint) => formatCurrency(row.cost, currency),
  },
  {
    key: "reason",
    header: "Reason",
    render: (row: TransactionPoint) => row.reason,
  },
  ];
}
