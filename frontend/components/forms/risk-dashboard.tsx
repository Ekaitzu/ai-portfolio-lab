"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";
import { DataSourcePanel } from "@/components/data/data-source-panel";
import { MetricInfo } from "@/components/education/metric-info";
import { ParameterInfo } from "@/components/education/parameter-info";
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
import { isRecoverableDataSourceError, runRiskAnalysis } from "@/lib/api";
import { formatPercent } from "@/lib/format";
import type { ConfiguredResult } from "@/lib/portfolio-state";
import type {
  ConcentrationResponse,
  DrawdownPeriodResponse,
  ExposureResponse,
  PeriodReturnResponse,
  RiskResponse,
  StressTestResponse,
} from "@/lib/types";

export function RiskDashboard() {
  const settings = usePortfolioSettings();
  const [rollingWindow, setRollingWindow] = useState(63);
  const [topNPeriods, setTopNPeriods] = useState(5);
  const [result, setResult] = useState<ConfiguredResult<RiskResponse> | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const analysisFingerprint = `${settings.fingerprint}|risk:${rollingWindow}:${topNPeriods}`;
  const resultIsStale =
    result !== null && result.fingerprint !== analysisFingerprint;

  async function handleSubmit(): Promise<void> {
    setError(null);
    setResult(null);
    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(new Error(requestError ?? "Portfolio settings are incomplete."));
      return;
    }

    setIsLoading(true);
    try {
      setResult({
        fingerprint: analysisFingerprint,
        value: await runRiskAnalysis({
          ...request,
          rolling_window: rollingWindow,
          top_n_periods: topNPeriods,
        }),
      });
    } catch (caught) {
      setError(caught instanceof Error ? caught : new Error("Risk analysis failed."));
    } finally {
      setIsLoading(false);
    }
  }

  function handleUseSavedDataOnly(): void {
    settings.setDataMode("cache_only");
    setError(null);
    setResult(null);
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSummary title="Portfolio used for risk review" />
        <Card>
          <CardHeader>
            <CardTitle>Risk review controls</CardTitle>
            <p className="text-sm leading-6 text-slate-500">
              Most users can keep these defaults. Open the section when you want
              to change how much history or how many difficult periods are shown.
            </p>
          </CardHeader>
          <CardContent>
            <details className="rounded-lg border border-slate-200 bg-slate-50 p-4">
              <summary className="cursor-pointer text-sm font-semibold text-slate-950">
                Advanced risk settings
              </summary>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                <div className="space-y-1 text-sm text-slate-600">
                  <label>
                    Lookback period for risk
                    <Input
                      type="number"
                      min={2}
                      value={rollingWindow}
                      onChange={(event) =>
                        setRollingWindow(Number(event.target.value))
                      }
                    />
                  </label>
                  <ParameterInfo parameterId="risk_lookback_window" />
                </div>
                <div className="space-y-1 text-sm text-slate-600">
                  <label>
                    Number of difficult periods to show
                    <Input
                      type="number"
                      min={1}
                      value={topNPeriods}
                      onChange={(event) =>
                        setTopNPeriods(Number(event.target.value))
                      }
                    />
                  </label>
                  <ParameterInfo parameterId="difficult_period_count" />
                </div>
              </div>
            </details>
          </CardContent>
        </Card>
        {error ? (
          <StatusBanner
            tone="error"
            title="Risk analysis could not run"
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
        {isLoading ? <LoadingState label="Analyzing risk views..." /> : null}
        <Button
          type="button"
          onClick={handleSubmit}
          disabled={isLoading}
          className="w-full sm:w-auto"
        >
          {isLoading ? "Analyzing..." : "Run Risk Review"}
        </Button>
      </section>

      <section className="space-y-4">
        {result && !resultIsStale ? (
          <RiskResults result={result.value} />
        ) : resultIsStale ? (
          <>
            <StatusBanner
              title="Run needed"
              description="Portfolio or risk settings changed after the last run. Run the review again to see current results."
              tone="warning"
            />
            <RiskEmptyState />
          </>
        ) : (
          <RiskEmptyState />
        )}
      </section>
    </div>
  );
}

function RiskResults({ result }: { result: RiskResponse }) {
  const maxPeriod = result.max_drawdown_period;
  return (
    <>
      <DataSourcePanel dataSource={result.data_source} />
      <div className="grid gap-4 sm:grid-cols-3">
        <MetricCard
          label="Max drawdown"
          value={formatPercent(maxPeriod.depth)}
          caption="From time-weighted returns"
          info={<MetricInfo metricId="max_drawdown" compact />}
        />
        <MetricCard
          label="Trough"
          value={maxPeriod.trough}
          caption="Deepest point"
          info={<MetricInfo metricId="max_drawdown" compact />}
        />
        <MetricCard
          label="Duration"
          value={`${maxPeriod.total_underwater_days} days`}
          caption={maxPeriod.recovered ? "Recovered" : "Unrecovered"}
          info={<MetricInfo metricId="max_drawdown" compact />}
        />
      </div>

      <SectionCard
        title="Drawdown recovery"
        description="Peak-to-trough, recovery, and total underwater time from the time-weighted performance path."
      >
        <MetricInfo metricId="drawdown_recovery" />
        <div className="grid gap-3 text-sm text-slate-700 sm:grid-cols-2 lg:grid-cols-4">
          <RecoveryItem label="Peak" value={maxPeriod.start} />
          <RecoveryItem label="Trough" value={maxPeriod.trough} />
          <RecoveryItem
            label="Time to trough"
            value={`${maxPeriod.decline_duration_days} days`}
          />
          <RecoveryItem
            label="Recovery"
            value={
              maxPeriod.recovered && maxPeriod.recovery
                ? `${maxPeriod.recovery_duration_days ?? 0} days`
                : "Not recovered in range"
            }
          />
        </div>
        <p className="mt-3 text-sm leading-6 text-slate-600">
          The portfolio fell {formatPercent(Math.abs(maxPeriod.depth))} from its
          previous peak.{" "}
          {maxPeriod.recovered && maxPeriod.recovery
            ? `It recovered on ${maxPeriod.recovery} after ${maxPeriod.total_underwater_days} total days underwater.`
            : "It had not recovered its previous peak by the end of the selected period."}
        </p>
      </SectionCard>

      <SectionCard
        title="Drawdown"
        description="Built from time-weighted returns so cash flows do not distort the view."
      >
        <MetricInfo metricId="max_drawdown" />
        <TimeSeriesLineChart
          series={[{ name: "Drawdown", data: result.drawdown }]}
          valueFormatter={formatPercent}
        />
      </SectionCard>

      <SectionCard
        title="Rolling risk"
        description="Rolling volatility and optional benchmark correlation from existing risk helpers."
        contentClassName="space-y-4"
      >
        <MetricInfo metricId="rolling_volatility" />
        <TimeSeriesLineChart
          series={[{ name: "Rolling volatility", data: result.rolling_volatility }]}
          valueFormatter={formatPercent}
        />
        {result.rolling_correlation ? (
          <>
            <MetricInfo metricId="rolling_correlation" />
            <TimeSeriesLineChart
              series={[
                { name: "Rolling correlation", data: result.rolling_correlation },
              ]}
              valueFormatter={(value) => value.toFixed(2)}
              heightClassName="h-64"
            />
          </>
        ) : (
          <StatusBanner
            title="Benchmark optional"
            description="Choose a benchmark in settings to view rolling correlation."
          />
        )}
      </SectionCard>

      <SectionCard
        title="Drawdown periods and worst returns"
        description="Time-weighted period analysis from the risk package."
        contentClassName="grid gap-4 xl:grid-cols-3"
      >
        <div className="xl:col-span-3">
          <MetricInfo metricId="annual_returns" />
        </div>
        <DataTable
          rows={result.top_drawdown_periods}
          columns={drawdownColumns}
          caption="Drawdowns"
        />
        <DataTable rows={result.worst_months} columns={periodColumns} caption="Months" />
        <DataTable rows={result.worst_years} columns={periodColumns} caption="Years" />
      </SectionCard>

      <SectionCard
        title="Scenario analysis"
        description="Deterministic educational shocks applied to the current weights."
      >
        <MetricInfo metricId="stress_test_impact" />
        <DataTable rows={result.stress_tests} columns={stressColumns} />
      </SectionCard>

      <SectionCard
        title="Exposure and concentration"
        description="Approximate educational grouping, not institutional classification."
        contentClassName="grid gap-4 xl:grid-cols-2"
      >
        <div className="xl:col-span-2">
          <MetricInfo metricId="concentration" />
        </div>
        <DataTable
          rows={result.exposure_by_asset_class}
          columns={exposureColumns}
          caption="Asset class"
        />
        <DataTable
          rows={result.exposure_by_region}
          columns={exposureColumns}
          caption="Region"
        />
        <DataTable
          rows={result.exposure_by_style}
          columns={exposureColumns}
          caption="Style"
        />
        <DataTable
          rows={result.concentration}
          columns={concentrationColumns}
          caption="Concentration"
        />
      </SectionCard>
    </>
  );
}

function RiskEmptyState() {
  return (
    <EmptyState
      title="Risk dashboard ready"
      description="Run a risk analysis to review drawdowns, worst periods, rolling risk, scenario analysis, and approximate exposure."
    />
  );
}

const drawdownColumns = [
  {
    key: "trough",
    header: "Trough",
    render: (row: DrawdownPeriodResponse) => row.trough,
  },
  {
    key: "depth",
    header: "Depth",
    align: "right" as const,
    render: (row: DrawdownPeriodResponse) => formatPercent(row.depth),
  },
  {
    key: "duration",
    header: "Duration",
    render: (row: DrawdownPeriodResponse) => `${row.duration_days} days`,
  },
];

function RecoveryItem({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-slate-200 bg-slate-50 p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </p>
      <p className="mt-1 font-medium text-slate-950">{value}</p>
    </div>
  );
}

const periodColumns = [
  {
    key: "period",
    header: "Period",
    render: (row: PeriodReturnResponse) => row.period,
  },
  {
    key: "return",
    header: "Return",
    align: "right" as const,
    render: (row: PeriodReturnResponse) => formatPercent(row.value),
  },
];

const stressColumns = [
  {
    key: "scenario",
    header: "Scenario",
    render: (row: StressTestResponse) => row.scenario,
  },
  {
    key: "impact",
    header: "Impact",
    align: "right" as const,
    render: (row: StressTestResponse) => formatPercent(row.portfolio_impact),
  },
  {
    key: "description",
    header: "Description",
    render: (row: StressTestResponse) => row.description,
  },
];

const exposureColumns = [
  {
    key: "group",
    header: "Group",
    render: (row: ExposureResponse) => row.group,
  },
  {
    key: "weight",
    header: "Weight",
    align: "right" as const,
    render: (row: ExposureResponse) => formatPercent(row.weight),
  },
];

const concentrationColumns = [
  {
    key: "asset",
    header: "Asset",
    render: (row: ConcentrationResponse) => row.asset,
  },
  {
    key: "weight",
    header: "Weight",
    align: "right" as const,
    render: (row: ConcentrationResponse) => formatPercent(row.weight),
  },
  {
    key: "cumulative",
    header: "Cumulative",
    align: "right" as const,
    render: (row: ConcentrationResponse) => formatPercent(row.cumulative_weight),
  },
];
