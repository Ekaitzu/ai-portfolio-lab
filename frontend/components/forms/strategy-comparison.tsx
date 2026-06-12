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
import { compareStrategies } from "@/lib/api";
import { formatCurrency, formatPercent } from "@/lib/format";
import type {
  RebalanceFrequency,
  StrategyComparisonResponse,
  StrategyComparisonRow,
  StrategyParametersRequest,
  StrategyType,
  TransactionPoint,
} from "@/lib/types";

const strategyOptions: { type: StrategyType; label: string; description: string }[] = [
  {
    type: "buy-and-hold",
    label: "Buy & Hold",
    description: "Initial allocation without scheduled rebalancing.",
  },
  {
    type: "periodic-rebalance",
    label: "Periodic Rebalance",
    description: "Return to target weights on a fixed schedule.",
  },
  {
    type: "momentum-12m",
    label: "12-Month Momentum",
    description: "Equal-weight top assets using prior trailing returns.",
  },
  {
    type: "trend-following",
    label: "Simple Trend Following",
    description: "Prior moving-average signal with a defensive sleeve.",
  },
  {
    type: "volatility-targeting",
    label: "Volatility Targeting",
    description: "Reduce exposure when prior realized volatility is high.",
  },
  {
    type: "inverse-volatility",
    label: "Inverse-Volatility",
    description: "Simple trailing inverse-volatility allocation.",
  },
];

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
  const [result, setResult] = useState<StrategyComparisonResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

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
      setError("Select at least one educational strategy.");
      return;
    }
    if (
      cashLikeAsset === "None" &&
      selectedStrategies.some((strategyType) => cashRequired.has(strategyType))
    ) {
      setError("Trend following and volatility targeting require a cash-like asset.");
      return;
    }

    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(requestError ?? "Portfolio settings are incomplete.");
      return;
    }

    setIsLoading(true);
    try {
      setResult(
        await compareStrategies({
          ...request,
          strategies: selectedStrategies.map(buildStrategyParameters),
        }),
      );
    } catch (caught) {
      setError(
        caught instanceof Error ? caught.message : "Strategy comparison failed.",
      );
    } finally {
      setIsLoading(false);
    }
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
      cash_like_asset: cashLikeAsset === "None" ? null : cashLikeAsset,
    };
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSettingsPanel settings={settings} title="Strategy settings" />
        <Card>
          <CardHeader>
            <CardTitle>Strategy selection</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-2">
              {strategyOptions.map((option) => (
                <label
                  key={option.type}
                  className="rounded-md border border-slate-200 bg-white p-3 text-sm"
                >
                  <span className="flex items-center gap-2 font-medium text-slate-950">
                    <input
                      type="checkbox"
                      checked={selectedStrategies.includes(option.type)}
                      onChange={() => toggleStrategy(option.type)}
                    />
                    {option.label}
                  </span>
                  <span className="mt-1 block text-slate-500">
                    {option.description}
                  </span>
                </label>
              ))}
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <label className="space-y-1 text-sm text-slate-600">
                Strategy frequency
                <select
                  className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                  value={strategyFrequency}
                  onChange={(event) =>
                    setStrategyFrequency(event.target.value as RebalanceFrequency)
                  }
                >
                  <option value="monthly">Monthly</option>
                  <option value="quarterly">Quarterly</option>
                  <option value="yearly">Yearly</option>
                </select>
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Cash-like asset
                <select
                  className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                  value={cashLikeAsset}
                  onChange={(event) => setCashLikeAsset(event.target.value)}
                >
                  <option value="None">None</option>
                  {settings.selectedSymbols.map((symbol) => (
                    <option key={symbol} value={symbol}>
                      {symbol}
                    </option>
                  ))}
                </select>
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Momentum lookback sessions
                <Input
                  type="number"
                  min={1}
                  value={lookbackPeriods}
                  onChange={(event) => setLookbackPeriods(Number(event.target.value))}
                />
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Momentum selected assets
                <Input
                  type="number"
                  min={1}
                  value={topN}
                  onChange={(event) => setTopN(Number(event.target.value))}
                />
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Trend window sessions
                <Input
                  type="number"
                  min={2}
                  value={trendWindow}
                  onChange={(event) => setTrendWindow(Number(event.target.value))}
                />
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Volatility window sessions
                <Input
                  type="number"
                  min={2}
                  value={volatilityWindow}
                  onChange={(event) => setVolatilityWindow(Number(event.target.value))}
                />
              </label>
              <label className="space-y-1 text-sm text-slate-600">
                Target volatility (%)
                <Input
                  type="number"
                  min={0.01}
                  value={targetVolatilityPercent}
                  onChange={(event) =>
                    setTargetVolatilityPercent(Number(event.target.value))
                  }
                />
              </label>
            </div>
          </CardContent>
        </Card>
        {error ? (
          <Alert title="Strategy comparison could not run" description={error} />
        ) : null}
        <Button type="button" onClick={handleSubmit} disabled={isLoading}>
          {isLoading ? "Comparing..." : "Run Strategy Comparison"}
        </Button>
      </section>

      <section className="space-y-4">
        {result ? <StrategyResults result={result} /> : <StrategyEmptyState />}
      </section>
    </div>
  );
}

function StrategyResults({ result }: { result: StrategyComparisonResponse }) {
  const firstRun = result.runs[0];
  return (
    <>
      {result.used_demo_data ? (
        <Alert
          title="Demo result"
          variant="warning"
          description="This comparison used artificial prices, not real market history."
        />
      ) : null}
      <div className="grid gap-4 sm:grid-cols-3">
        <MetricCard
          label="Strategies"
          value={String(result.runs.length)}
          caption="Educational comparison"
        />
        <MetricCard
          label="First final value"
          value={formatCurrency(firstRun.portfolio_values.at(-1)?.value ?? 0)}
          caption={firstRun.name}
        />
        <MetricCard
          label="First max drawdown"
          value={formatPercent(firstRun.metrics.max_drawdown)}
          caption="Time-weighted returns"
        />
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Comparison table</CardTitle>
        </CardHeader>
        <CardContent>
          <DataTable rows={result.comparison} columns={comparisonColumns} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Portfolio value curves</CardTitle>
        </CardHeader>
        <CardContent>
          <TimeSeriesLineChart
            series={result.runs.map((run) => ({
              name: run.name,
              data: run.portfolio_values,
            }))}
            valueFormatter={formatCurrency}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Drawdown curves</CardTitle>
        </CardHeader>
        <CardContent>
          <TimeSeriesLineChart
            series={result.runs.map((run) => ({
              name: run.name,
              data: run.drawdown,
            }))}
            valueFormatter={formatPercent}
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Transaction logs</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {result.runs.map((run) => (
            <details key={run.name} className="rounded-md border border-slate-200 p-3">
              <summary className="cursor-pointer text-sm font-medium">
                {run.name}
              </summary>
              <div className="mt-3">
                <DataTable rows={run.transactions} columns={transactionColumns} />
              </div>
            </details>
          ))}
        </CardContent>
      </Card>
    </>
  );
}

function StrategyEmptyState() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Strategy Lab</CardTitle>
      </CardHeader>
      <CardContent>
        <p className="text-sm leading-6 text-slate-600">
          Run an educational comparison to inspect value curves, drawdowns,
          summary metrics, and transaction logs.
        </p>
      </CardContent>
    </Card>
  );
}

const comparisonColumns = [
  {
    key: "strategy",
    header: "Strategy",
    render: (row: StrategyComparisonRow) => row.strategy,
  },
  {
    key: "final_value",
    header: "Final value",
    render: (row: StrategyComparisonRow) => formatCurrency(row.final_value),
  },
  {
    key: "total_return",
    header: "Total return",
    render: (row: StrategyComparisonRow) => formatPercent(row.total_return),
  },
  {
    key: "max_drawdown",
    header: "Max drawdown",
    render: (row: StrategyComparisonRow) => formatPercent(row.max_drawdown),
  },
  {
    key: "sharpe_ratio",
    header: "Sharpe",
    render: (row: StrategyComparisonRow) => row.sharpe_ratio.toFixed(2),
  },
];

const transactionColumns = [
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
    render: (row: TransactionPoint) => formatCurrency(row.trade_value),
  },
  {
    key: "cost",
    header: "Cost",
    render: (row: TransactionPoint) => formatCurrency(row.cost),
  },
  {
    key: "reason",
    header: "Reason",
    render: (row: TransactionPoint) => row.reason,
  },
];
