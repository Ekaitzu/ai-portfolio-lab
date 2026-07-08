"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { PortfolioValueChart } from "@/components/charts/portfolio-value-chart";
import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";
import { DataReadinessPanel } from "@/components/data/data-readiness-panel";
import { DataSourcePanel } from "@/components/data/data-source-panel";
import { MetricInfo } from "@/components/education/metric-info";
import { EmptyState } from "@/components/feedback/empty-state";
import { LoadingState } from "@/components/feedback/loading-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { PortfolioSettingsPanel } from "@/components/forms/portfolio-settings-panel";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { SectionCard } from "@/components/layout/section-card";
import { DataTable } from "@/components/tables/data-table";
import { Button } from "@/components/ui/button";
import {
  checkDataReadiness,
  isRecoverableDataSourceError,
  runBacktest,
} from "@/lib/api";
import {
  formatCurrency,
  formatPercent,
  formatSignedCurrency,
  formatSignedPercent,
} from "@/lib/format";
import { getSimulationReadinessIssues } from "@/lib/portfolio-builder";
import type { ConfiguredResult } from "@/lib/portfolio-state";
import type {
  AnnualReturnPoint,
  BacktestResponse,
  DataReadinessResponse,
  TransactionPoint,
} from "@/lib/types";

export function BacktestForm() {
  const settings = usePortfolioSettings();
  const [result, setResult] = useState<ConfiguredResult<BacktestResponse> | null>(
    null,
  );
  const [readiness, setReadiness] =
    useState<ConfiguredResult<DataReadinessResponse> | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isCheckingReadiness, setIsCheckingReadiness] = useState(false);
  const resultIsStale = result !== null && result.fingerprint !== settings.fingerprint;
  const readinessIsCurrent =
    readiness !== null && readiness.fingerprint === settings.fingerprint;
  const readinessIssues = getSimulationReadinessIssues(
    settings.config,
    settings.instrumentDetails,
  );
  const canCheckReadiness = readinessIssues.length === 0;
  const canSubmit =
    canCheckReadiness &&
    readinessIsCurrent &&
    readiness?.value.ready === true &&
    !isLoading &&
    !isCheckingReadiness;

  async function handleReadinessCheck(fetchPolicy: "check_only" | "fetch_if_needed") {
    setError(null);
    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(new Error(requestError ?? "Portfolio settings are incomplete."));
      return;
    }
    setIsCheckingReadiness(true);
    try {
      const fingerprint = settings.fingerprint;
      setReadiness({
        fingerprint,
        value: await checkDataReadiness({
          ...request,
          fetch_policy: fetchPolicy,
          defensive_instrument_id:
            settings.defensiveInstrumentId === "None"
              ? null
              : settings.defensiveInstrumentId,
        }),
      });
    } catch (caught) {
      setError(caught instanceof Error ? caught : new Error("Data check failed."));
    } finally {
      setIsCheckingReadiness(false);
    }
  }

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
      const fingerprint = settings.fingerprint;
      setResult({ fingerprint, value: await runBacktest(request) });
    } catch (caught) {
      setError(caught instanceof Error ? caught : new Error("Simulation failed."));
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
    <div className="grid gap-6 2xl:grid-cols-[minmax(0,1.2fr)_minmax(420px,0.8fr)]">
      <section className="min-w-0 space-y-4">
        <PortfolioSettingsPanel
          settings={settings}
          reviewAction={
            <div className="space-y-4">
              {error ? (
                <StatusBanner
                  tone="error"
                  title="Simulation could not run"
                  description={error.message}
                  action={
                    isRecoverableDataSourceError(error) ? (
                      <div className="flex flex-wrap gap-2">
                        <button
                          className="rounded-md border border-rose-200 bg-white px-3 py-2 text-xs font-medium text-rose-950 shadow-sm"
                          disabled={!canSubmit}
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
              <DataReadinessPanel
                readiness={readiness?.value ?? null}
                isCurrent={readinessIsCurrent}
                isLoading={isCheckingReadiness}
                canCheck={canCheckReadiness}
                canFetch={settings.dataMode !== "cache_only"}
                onCheck={() => void handleReadinessCheck("check_only")}
                onFetch={() => void handleReadinessCheck("fetch_if_needed")}
              />
              {isLoading ? (
                <LoadingState label="Running historical simulation..." />
              ) : null}
              <Button
                type="button"
                onClick={handleSubmit}
                disabled={!canSubmit}
                title={
                  readinessIssues[0] ??
                  (!canSubmit
                    ? "Check data readiness before running."
                    : undefined)
                }
                className="w-full sm:w-auto"
              >
                {isLoading ? "Running..." : "Run Historical Simulation"}
              </Button>
            </div>
          }
        />
      </section>

      <section className="min-w-0 space-y-4">
        {result && !resultIsStale ? (
          <BacktestResults result={result.value} />
        ) : resultIsStale ? (
          <>
            <StatusBanner
              title="Run needed"
              description="Portfolio settings changed after the last run. Run the simulation again to review current results."
              tone="warning"
            />
            <EmptyState
              title="Results need an update"
              description="The previous result is hidden so it is not mistaken for the current saved portfolio."
            />
          </>
        ) : (
          <EmptyState
            title="Ready for a portfolio simulation"
            description="Run the configured portfolio to see value curves, key metrics, annual returns, realized weights, and transaction details from the FastAPI backend."
          />
        )}
      </section>
    </div>
  );
}

function BacktestResults({ result }: { result: BacktestResponse }) {
  const finalValue = result.portfolio_values.at(-1)?.value ?? 0;
  const reportingCurrency = result.data_source.reporting_currency;
  const latestWeights = result.weights.at(-1);
  const latestWeightRows = latestWeights
    ? Object.entries(latestWeights.weights).map(([asset, weight]) => ({ asset, weight }))
    : [];
  const transactionRows = result.transactions.slice(-25).reverse();
  const transactionColumns = makeTransactionColumns(reportingCurrency);

  return (
    <>
      <DataSourcePanel dataSource={result.data_source} />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          label="Final value"
          value={formatCurrency(finalValue, reportingCurrency)}
          caption={`Nominal account value in ${reportingCurrency}`}
          tone="accent"
          info={<MetricInfo metricId="final_value" compact />}
        />
        {result.real_returns ? (
          <MetricCard
            label="Real final value"
            value={formatCurrency(
              result.real_returns.real_final_account_value,
              reportingCurrency,
            )}
            caption={`Start-date purchasing power: ${result.real_returns.purchasing_power_reference_date}`}
            info={<MetricInfo metricId="real_return" compact />}
          />
        ) : null}
        <MetricCard
          label="CAGR"
          value={formatSignedPercent(result.metrics.cagr)}
          caption="Time-weighted investment return"
          tone={result.metrics.cagr >= 0 ? "positive" : "negative"}
          info={<MetricInfo metricId="cagr" compact />}
        />
        <MetricCard
          label="Max drawdown"
          value={formatPercent(result.metrics.max_drawdown)}
          caption="Time-weighted returns"
          tone="negative"
          info={<MetricInfo metricId="max_drawdown" compact />}
        />
        <MetricCard
          label="Sharpe ratio"
          value={result.metrics.sharpe_ratio.toFixed(2)}
          caption="Simple-return estimate"
          info={<MetricInfo metricId="sharpe_ratio" compact />}
        />
        <MetricCard
          label="Annualized volatility"
          value={formatPercent(result.metrics.annualized_volatility)}
          caption="Return swings scaled to a year"
          info={<MetricInfo metricId="annualized_volatility" compact />}
        />
        <MetricCard
          label="Sortino ratio"
          value={result.metrics.sortino_ratio.toFixed(2)}
          caption="Return versus downside swings"
          info={<MetricInfo metricId="sortino_ratio" compact />}
        />
        <MetricCard
          label="Calmar ratio"
          value={result.metrics.calmar_ratio.toFixed(2)}
          caption="Return versus max drawdown"
          info={<MetricInfo metricId="calmar_ratio" compact />}
        />
        <MetricCard
          label="Transactions"
          value={String(result.transactions.length)}
          caption="Logged simulated trades"
          info={<MetricInfo metricId="transaction_count" compact />}
        />
      </div>

      <SectionCard
        title="Portfolio value"
        description="Portfolio and optional benchmark values from the backtest response."
      >
        <MetricInfo metricId="final_value" />
        <PortfolioValueChart
          data={result.portfolio_values}
          benchmark={result.benchmark_values}
          currency={reportingCurrency}
        />
      </SectionCard>

      {result.real_returns ? (
        <SectionCard
          title="Performance wealth index"
          description="Nominal and real time-weighted performance indexes. These exclude external cash flows from investment performance."
        >
          <TimeSeriesLineChart
            series={[
              {
                name: "Nominal performance",
                data: result.real_returns.nominal_performance_wealth_index,
                color: "#0f766e",
              },
              {
                name: "Real performance",
                data: result.real_returns.real_performance_wealth_index,
                color: "#7c3aed",
              },
            ]}
            valueFormatter={(value) => value.toFixed(2)}
          />
          <p className="mt-3 text-xs leading-5 text-slate-500">
            Real values use a fixed annual inflation assumption of{" "}
            {result.real_returns.fixed_annual_inflation_rate === null
              ? "0.00"
              : (result.real_returns.fixed_annual_inflation_rate * 100).toFixed(2)}
            % and reference purchasing power at{" "}
            {result.real_returns.purchasing_power_reference_date}. Nominal account
            values still include contributions and withdrawals.
          </p>
        </SectionCard>
      ) : null}

      <section className="grid gap-4 xl:grid-cols-2">
        <SectionCard
          title="Annual returns"
          description="Existing backtest metric output by calendar year."
        >
          <MetricInfo metricId="annual_returns" />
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
        <MetricInfo metricId="transaction_count" />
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
    render: (row: TransactionPoint) => formatSignedCurrency(row.trade_value, currency),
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
