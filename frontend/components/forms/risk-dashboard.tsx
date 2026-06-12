"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";
import { PortfolioSettingsPanel } from "@/components/forms/portfolio-settings-panel";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { DataTable } from "@/components/tables/data-table";
import { Alert } from "@/components/ui/alert";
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
        {error ? <Alert title="Risk analysis could not run" description={error} /> : null}
        <Button type="button" onClick={handleSubmit} disabled={isLoading}>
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
        <Alert
          title="Demo result"
          variant="warning"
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

      <Card>
        <CardHeader>
          <CardTitle>Drawdown</CardTitle>
        </CardHeader>
        <CardContent>
          <TimeSeriesLineChart
            series={[{ name: "Drawdown", data: result.drawdown }]}
            valueFormatter={formatPercent}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Rolling risk</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <TimeSeriesLineChart
            series={[{ name: "Rolling volatility", data: result.rolling_volatility }]}
            valueFormatter={formatPercent}
          />
          {result.rolling_correlation ? (
            <TimeSeriesLineChart
              series={[
                { name: "Rolling correlation", data: result.rolling_correlation },
              ]}
              valueFormatter={(value) => value.toFixed(2)}
            />
          ) : (
            <p className="text-sm text-slate-500">
              Choose a benchmark to view rolling correlation.
            </p>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Drawdown periods and worst returns</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 xl:grid-cols-3">
          <DataTable
            rows={result.top_drawdown_periods}
            columns={drawdownColumns}
          />
          <DataTable rows={result.worst_months} columns={periodColumns} />
          <DataTable rows={result.worst_years} columns={periodColumns} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Scenario analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <DataTable rows={result.stress_tests} columns={stressColumns} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Exposure and concentration</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-4 xl:grid-cols-2">
          <DataTable rows={result.exposure_by_asset_class} columns={exposureColumns} />
          <DataTable rows={result.exposure_by_region} columns={exposureColumns} />
          <DataTable rows={result.exposure_by_style} columns={exposureColumns} />
          <DataTable rows={result.concentration} columns={concentrationColumns} />
        </CardContent>
      </Card>
    </>
  );
}

function RiskEmptyState() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Risk dashboard</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm leading-6 text-slate-600">
          Run a risk analysis to review drawdowns, worst periods, rolling risk,
          stress scenarios, and approximate exposure.
        </p>
      </CardContent>
    </Card>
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
    render: (row: ConcentrationResponse) => formatPercent(row.weight),
  },
  {
    key: "cumulative",
    header: "Cumulative",
    render: (row: ConcentrationResponse) => formatPercent(row.cumulative_weight),
  },
];
