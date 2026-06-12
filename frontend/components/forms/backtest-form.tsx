"use client";

import { useEffect, useMemo, useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { PortfolioValueChart } from "@/components/charts/portfolio-value-chart";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { getAssets, runBacktest } from "@/lib/api";
import type { BacktestResponse, DataMode, RebalanceFrequency } from "@/lib/types";

const defaultSymbols = ["SPY", "QQQ", "GLD", "TLT"];

type WeightInputs = Record<string, number>;

function defaultWeights(symbols: string[]): WeightInputs {
  const weight = symbols.length > 0 ? 100 / symbols.length : 0;
  return Object.fromEntries(symbols.map((symbol) => [symbol, weight]));
}

function formatPercent(value: number): string {
  return `${(value * 100).toFixed(2)}%`;
}

function formatCurrency(value: number): string {
  return `$${value.toLocaleString(undefined, { maximumFractionDigits: 2 })}`;
}

export function BacktestForm() {
  const [availableAssets, setAvailableAssets] = useState(defaultSymbols);
  const [selectedSymbols, setSelectedSymbols] = useState(defaultSymbols);
  const [weights, setWeights] = useState<WeightInputs>(defaultWeights(defaultSymbols));
  const [startDate, setStartDate] = useState("2020-01-01");
  const [endDate, setEndDate] = useState("2024-12-31");
  const [initialCapital, setInitialCapital] = useState(10000);
  const [monthlyContribution, setMonthlyContribution] = useState(0);
  const [monthlyWithdrawal, setMonthlyWithdrawal] = useState(0);
  const [rebalanceFrequency, setRebalanceFrequency] =
    useState<RebalanceFrequency>("none");
  const [transactionCostPercent, setTransactionCostPercent] = useState(0);
  const [benchmarkSymbol, setBenchmarkSymbol] = useState("None");
  const [dataMode, setDataMode] = useState<DataMode>("demo");
  const [result, setResult] = useState<BacktestResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    getAssets()
      .then((response) => setAvailableAssets(response.assets))
      .catch(() => {
        setError("Could not load API assets. Confirm the FastAPI server is running.");
      });
  }, []);

  const weightTotal = useMemo(
    () => selectedSymbols.reduce((total, symbol) => total + (weights[symbol] ?? 0), 0),
    [selectedSymbols, weights],
  );

  function toggleSymbol(symbol: string): void {
    const nextSymbols = selectedSymbols.includes(symbol)
      ? selectedSymbols.filter((selected) => selected !== symbol)
      : [...selectedSymbols, symbol];
    setSelectedSymbols(nextSymbols);
    setWeights((current) => ({
      ...defaultWeights(nextSymbols),
      ...Object.fromEntries(
        nextSymbols.map((nextSymbol) => [nextSymbol, current[nextSymbol] ?? 0]),
      ),
    }));
    if (benchmarkSymbol !== "None" && !nextSymbols.includes(benchmarkSymbol)) {
      setBenchmarkSymbol("None");
    }
  }

  async function handleSubmit(): Promise<void> {
    setError(null);
    setResult(null);

    if (selectedSymbols.length === 0) {
      setError("Select at least one asset.");
      return;
    }
    if (Math.abs(weightTotal - 100) > 0.0001) {
      setError("Weights must total 100% before running a simulation.");
      return;
    }

    setIsLoading(true);
    try {
      const response = await runBacktest({
        symbols: selectedSymbols,
        start_date: startDate,
        end_date: endDate,
        weights: Object.fromEntries(
          selectedSymbols.map((symbol) => [symbol, (weights[symbol] ?? 0) / 100]),
        ),
        initial_capital: initialCapital,
        monthly_contribution: monthlyContribution,
        monthly_withdrawal: monthlyWithdrawal,
        rebalance_frequency: rebalanceFrequency,
        transaction_cost_rate: transactionCostPercent / 100,
        benchmark_symbol: benchmarkSymbol === "None" ? null : benchmarkSymbol,
        data_mode: dataMode,
      });
      setResult(response);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Simulation failed.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <Card>
        <CardHeader>
          <CardTitle>Portfolio settings</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <section className="space-y-3">
            <h2 className="text-sm font-medium text-slate-950">Assets</h2>
            <div className="grid grid-cols-2 gap-2">
              {availableAssets.map((symbol) => (
                <label
                  key={symbol}
                  className="flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm"
                >
                  <input
                    type="checkbox"
                    checked={selectedSymbols.includes(symbol)}
                    onChange={() => toggleSymbol(symbol)}
                  />
                  {symbol}
                </label>
              ))}
            </div>
          </section>

          <section className="space-y-3">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-medium text-slate-950">Weights</h2>
              <span className="text-sm text-slate-500">
                Total: {weightTotal.toFixed(2)}%
              </span>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              {selectedSymbols.map((symbol) => (
                <label key={symbol} className="space-y-1 text-sm text-slate-600">
                  {symbol} weight (%)
                  <Input
                    type="number"
                    min={0}
                    max={100}
                    step={1}
                    value={weights[symbol] ?? 0}
                    onChange={(event) =>
                      setWeights((current) => ({
                        ...current,
                        [symbol]: Number(event.target.value),
                      }))
                    }
                  />
                </label>
              ))}
            </div>
          </section>

          <section className="grid gap-3 sm:grid-cols-2">
            <label className="space-y-1 text-sm text-slate-600">
              Start date
              <Input
                type="date"
                value={startDate}
                onChange={(event) => setStartDate(event.target.value)}
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              End date
              <Input
                type="date"
                value={endDate}
                onChange={(event) => setEndDate(event.target.value)}
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Initial capital
              <Input
                type="number"
                min={1}
                value={initialCapital}
                onChange={(event) => setInitialCapital(Number(event.target.value))}
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Monthly contribution
              <Input
                type="number"
                min={0}
                value={monthlyContribution}
                onChange={(event) =>
                  setMonthlyContribution(Number(event.target.value))
                }
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Monthly withdrawal
              <Input
                type="number"
                min={0}
                value={monthlyWithdrawal}
                onChange={(event) => setMonthlyWithdrawal(Number(event.target.value))}
              />
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Transaction cost (%)
              <Input
                type="number"
                min={0}
                step={0.01}
                value={transactionCostPercent}
                onChange={(event) =>
                  setTransactionCostPercent(Number(event.target.value))
                }
              />
            </label>
          </section>

          <section className="grid gap-3 sm:grid-cols-2">
            <label className="space-y-1 text-sm text-slate-600">
              Rebalance frequency
              <select
                className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                value={rebalanceFrequency}
                onChange={(event) =>
                  setRebalanceFrequency(event.target.value as RebalanceFrequency)
                }
              >
                <option value="none">None</option>
                <option value="monthly">Monthly</option>
                <option value="quarterly">Quarterly</option>
                <option value="yearly">Yearly</option>
              </select>
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Benchmark
              <select
                className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                value={benchmarkSymbol}
                onChange={(event) => setBenchmarkSymbol(event.target.value)}
              >
                <option value="None">None</option>
                {selectedSymbols.map((symbol) => (
                  <option key={symbol} value={symbol}>
                    {symbol}
                  </option>
                ))}
              </select>
            </label>
            <label className="space-y-1 text-sm text-slate-600">
              Data mode
              <select
                className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                value={dataMode}
                onChange={(event) => setDataMode(event.target.value as DataMode)}
              >
                <option value="demo">Demo data</option>
                <option value="live">Live or cached market data</option>
              </select>
            </label>
          </section>

          {error ? (
            <Alert title="Simulation could not run" description={error} />
          ) : null}
          {dataMode === "demo" ? (
            <Alert
              title="Demo data active"
              variant="warning"
              description="Prices are artificial and results are only for proving the web app flow."
            />
          ) : null}
          <Button type="button" onClick={handleSubmit} disabled={isLoading}>
            {isLoading ? "Running..." : "Run Historical Simulation"}
          </Button>
        </CardContent>
      </Card>

      <section className="space-y-4">
        {result ? (
          <>
            {result.used_demo_data ? (
              <Alert
                title="Demo result"
                variant="warning"
                description="This output used artificial prices, not real market history."
              />
            ) : null}
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <MetricCard
                label="Final value"
                value={formatCurrency(
                  result.portfolio_values[result.portfolio_values.length - 1].value,
                )}
                caption="Ending account value"
              />
              <MetricCard
                label="CAGR"
                value={formatPercent(result.metrics.cagr)}
                caption="Existing portfolio metric"
              />
              <MetricCard
                label="Max drawdown"
                value={formatPercent(result.metrics.max_drawdown)}
                caption="Time-weighted returns"
              />
              <MetricCard
                label="Sharpe ratio"
                value={result.metrics.sharpe_ratio.toFixed(2)}
                caption="Simple-return estimate"
              />
            </div>
            <Card>
              <CardHeader>
                <CardTitle>Portfolio value</CardTitle>
              </CardHeader>
              <CardContent>
                <PortfolioValueChart data={result.portfolio_values} />
              </CardContent>
            </Card>
          </>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>Ready when you are</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-6 text-slate-600">
                Run a historical simulation to see portfolio value and key
                metrics from the FastAPI backend.
              </p>
            </CardContent>
          </Card>
        )}
      </section>
    </div>
  );
}
