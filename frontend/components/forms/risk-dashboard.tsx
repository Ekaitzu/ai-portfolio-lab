"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";
import { EmptyState } from "@/components/feedback/empty-state";
import { LoadingState } from "@/components/feedback/loading-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { PortfolioSettingsPanel } from "@/components/forms/portfolio-settings-panel";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { SectionCard } from "@/components/layout/section-card";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { runRiskAnalysis } from "@/lib/api";
import { formatPercent } from "@/lib/format";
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
  const [result, setResult] = useState<RiskResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(): Promise<void> {
    setError(null);
    setResult(null);
    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(requestError ?? "Portfolio settings are incomplete.");
      return;
    }

    setIsLoading(true);
    try {
      setResult(
        await runRiskAnalysis({
          ...request,
          rolling_window: rollingWindow,
          top_n_periods: topNPeriods,
        }),
      );
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Risk analysis failed.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSettingsPanel settings={settings} title="Risk settings" />
        <Card>
          <CardHeader>
            <CardTitle>Risk controls</CardTitle>
            <p className="text-sm leading-6 text-slate-500">
              These controls affect presentation depth and rolling-window
              analysis only.
            </p>
          </CardHeader>
          <CardContent className="grid gap-3 sm:grid-cols-2">
            <label className="space-y-1 text-sm text-slate-600">
              Rolling window
              <Input
                type="number"
                min={2}
                value={rollingWindow}
                onChange={(event) => setRollingWindow(Number(event.target.value))}
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Period rows
              <Input
                type="number"
                min={1}
                value={topNPeriods}
                onChange={(event) => setTopNPeriods(Number(event.target.value))}
              />
            </label>
          </CardContent>
        </Card>
        {error ? (
          <StatusBanner
            tone="error"
            title="Risk analysis could not run"
            description={error}
          />
        ) : null}
        {isLoading ? <LoadingState label="Analyzing risk views..." /> : null}
        <Button
          type="button"
          onClick={handleSubmit}
          disabled={isLoading}
          className="w-full sm:w-auto"
        >
          {isLoading ? "Analyzing..." : "Run Risk Analysis"}
        </Button>
      </section>

      <section className="space-y-4">
        {result ? <RiskResults result={result} /> : <RiskEmptyState />}
      </section>
    </div>
  );
}

function RiskResults({ result }: { result: RiskResponse }) {
  const maxPeriod = result.max_drawdown_period;
  return (
    <>
      {result.used_demo_data ? (
        <StatusBanner
          title="Demo result"
          tone="warning"
          description="This risk view used artificial prices, not real market history."
        />
      ) : null}
      <div className="grid gap-4 sm:grid-cols-3">
        <MetricCard
          label="Max drawdown"
          value={formatPercent(maxPeriod.depth)}
          caption="From time-weighted returns"
        />
        <MetricCard label="Trough" value={maxPeriod.trough} caption="Deepest point" />
        <MetricCard
          label="Duration"
          value={`${maxPeriod.duration_days} days`}
          caption={maxPeriod.recovered ? "Recovered" : "Unrecovered"}
        />
      </div>

      <SectionCard
        title="Drawdown"
        description="Built from time-weighted returns so cash flows do not distort the view."
      >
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
        <TimeSeriesLineChart
          series={[{ name: "Rolling volatility", data: result.rolling_volatility }]}
          valueFormatter={formatPercent}
        />
        {result.rolling_correlation ? (
          <TimeSeriesLineChart
            series={[{ name: "Rolling correlation", data: result.rolling_correlation }]}
            valueFormatter={(value) => value.toFixed(2)}
            heightClassName="h-64"
          />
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
        <DataTable rows={result.stress_tests} columns={stressColumns} />
      </SectionCard>

      <SectionCard
        title="Exposure and concentration"
        description="Approximate educational grouping, not institutional classification."
        contentClassName="grid gap-4 xl:grid-cols-2"
      >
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
