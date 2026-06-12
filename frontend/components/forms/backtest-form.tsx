"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { PortfolioValueChart } from "@/components/charts/portfolio-value-chart";
import { EmptyState } from "@/components/feedback/empty-state";
import { LoadingState } from "@/components/feedback/loading-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { PortfolioSettingsPanel } from "@/components/forms/portfolio-settings-panel";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { SectionCard } from "@/components/layout/section-card";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import { runBacktest } from "@/lib/api";
import {
  formatCurrency,
  formatPercent,
  formatSignedCurrency,
  formatSignedPercent,
} from "@/lib/format";
import type {
  AnnualReturnPoint,
  BacktestResponse,
  TransactionPoint,
} from "@/lib/types";

export function BacktestForm() {
  const settings = usePortfolioSettings();
  const [result, setResult] = useState<BacktestResponse | null>(null);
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
      setResult(await runBacktest(request));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Simulation failed.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSettingsPanel settings={settings} />
        {error ? (
          <StatusBanner
            tone="error"
            title="Simulation could not run"
            description={error}
          />
        ) : null}
        {isLoading ? <LoadingState label="Running historical simulation..." /> : null}
        <Button
          type="button"
          onClick={handleSubmit}
          disabled={isLoading}
          className="w-full sm:w-auto"
        >
          {isLoading ? "Running..." : "Run Historical Simulation"}
        </Button>
      </section>

      <section className="space-y-4">
        {result ? (
          <BacktestResults result={result} />
        ) : (
          <EmptyState
            title="Ready for a historical simulation"
            description="Run the configured portfolio to see value curves, key metrics, annual returns, realized weights, and transaction details from the FastAPI backend."
          />
        )}
      </section>
    </div>
  );
}

function BacktestResults({ result }: { result: BacktestResponse }) {
  const finalValue = result.portfolio_values.at(-1)?.value ?? 0;
  const latestWeights = result.weights.at(-1);
  const latestWeightRows = latestWeights
    ? Object.entries(latestWeights.weights).map(([asset, weight]) => ({ asset, weight }))
    : [];
  const transactionRows = result.transactions.slice(-25).reverse();

  return (
    <>
      {result.used_demo_data ? (
        <StatusBanner
          tone="warning"
          title="Demo result"
          description="This output used artificial prices, not real market history. Use it only to inspect the app flow."
        />
      ) : null}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Final value"
          value={formatCurrency(finalValue)}
          caption="Ending account value"
          tone="accent"
        />
        <MetricCard
          label="CAGR"
          value={formatSignedPercent(result.metrics.cagr)}
          caption="Existing portfolio metric"
          tone={result.metrics.cagr >= 0 ? "positive" : "negative"}
        />
        <MetricCard
          label="Max drawdown"
          value={formatPercent(result.metrics.max_drawdown)}
          caption="Time-weighted returns"
          tone="negative"
        />
        <MetricCard
          label="Sharpe ratio"
          value={result.metrics.sharpe_ratio.toFixed(2)}
          caption="Simple-return estimate"
        />
      </div>

      <SectionCard
        title="Portfolio value"
        description="Portfolio and optional benchmark values from the backtest response."
      >
        <PortfolioValueChart
          data={result.portfolio_values}
          benchmark={result.benchmark_values}
        />
      </SectionCard>

      <section className="grid gap-4 xl:grid-cols-2">
        <SectionCard
          title="Annual returns"
          description="Existing backtest metric output by calendar year."
        >
          <DataTable rows={result.annual_returns} columns={annualReturnColumns} />
        </SectionCard>
        <SectionCard
          title="Latest realized weights"
          description="Final weights reported by the simulation."
        >
          <DataTable rows={latestWeightRows} columns={weightColumns} />
        </SectionCard>
      </section>

      <SectionCard
        title="Transaction details"
        description="Most recent logged transactions, including explicit transaction costs."
      >
        <DataTable
          rows={transactionRows}
          columns={transactionColumns}
          emptyMessage="No transactions were logged."
        />
      </SectionCard>
    </>
  );
}

const annualReturnColumns = [
  {
    key: "year",
    header: "Year",
    render: (row: AnnualReturnPoint) => row.year,
  },
  {
    key: "value",
    header: "Return",
    align: "right" as const,
    render: (row: AnnualReturnPoint) => formatSignedPercent(row.value),
  },
];

const weightColumns = [
  {
    key: "asset",
    header: "Asset",
    render: (row: { asset: string; weight: number }) => row.asset,
  },
  {
    key: "weight",
    header: "Weight",
    align: "right" as const,
    render: (row: { asset: string; weight: number }) => formatPercent(row.weight),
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
    align: "right" as const,
    render: (row: TransactionPoint) => formatSignedCurrency(row.trade_value),
  },
  {
    key: "cost",
    header: "Cost",
    align: "right" as const,
    render: (row: TransactionPoint) => formatCurrency(row.cost),
  },
  {
    key: "reason",
    header: "Reason",
    render: (row: TransactionPoint) => row.reason,
  },
];
