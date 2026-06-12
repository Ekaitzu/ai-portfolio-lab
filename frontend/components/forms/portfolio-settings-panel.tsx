"use client";

import { Alert } from "@/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import type { DataMode, RebalanceFrequency } from "@/lib/types";

import type { PortfolioSettingsController } from "./use-portfolio-settings";

type PortfolioSettingsPanelProps = {
  settings: PortfolioSettingsController;
  title?: string;
};

export function PortfolioSettingsPanel({
  settings,
  title = "Portfolio settings",
}: PortfolioSettingsPanelProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        <section className="space-y-3">
          <h2 className="text-sm font-medium text-slate-950">Assets</h2>
          <div className="grid grid-cols-2 gap-2">
            {settings.availableAssets.map((symbol) => (
              <label
                key={symbol}
                className="flex items-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm"
              >
                <input
                  type="checkbox"
                  checked={settings.selectedSymbols.includes(symbol)}
                  onChange={() => settings.toggleSymbol(symbol)}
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
              Total: {settings.weightTotal.toFixed(2)}%
            </span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {settings.selectedSymbols.map((symbol) => (
              <label key={symbol} className="space-y-1 text-sm text-slate-600">
                {symbol} weight (%)
                <Input
                  type="number"
                  min={0}
                  max={100}
                  step={1}
                  value={settings.weights[symbol] ?? 0}
                  onChange={(event) =>
                    settings.setWeights((current) => ({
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
              value={settings.startDate}
              onChange={(event) => settings.setStartDate(event.target.value)}
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            End date
            <Input
              type="date"
              value={settings.endDate}
              onChange={(event) => settings.setEndDate(event.target.value)}
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            Initial capital
            <Input
              type="number"
              min={1}
              value={settings.initialCapital}
              onChange={(event) => settings.setInitialCapital(Number(event.target.value))}
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            Monthly contribution
            <Input
              type="number"
              min={0}
              value={settings.monthlyContribution}
              onChange={(event) =>
                settings.setMonthlyContribution(Number(event.target.value))
              }
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            Monthly withdrawal
            <Input
              type="number"
              min={0}
              value={settings.monthlyWithdrawal}
              onChange={(event) =>
                settings.setMonthlyWithdrawal(Number(event.target.value))
              }
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            Transaction cost (%)
            <Input
              type="number"
              min={0}
              step={0.01}
              value={settings.transactionCostPercent}
              onChange={(event) =>
                settings.setTransactionCostPercent(Number(event.target.value))
              }
            />
          </label>
        </section>

        <section className="grid gap-3 sm:grid-cols-2">
          <label className="space-y-1 text-sm text-slate-600">
            Rebalance frequency
            <select
              className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
              value={settings.rebalanceFrequency}
              onChange={(event) =>
                settings.setRebalanceFrequency(
                  event.target.value as RebalanceFrequency,
                )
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
              value={settings.benchmarkSymbol}
              onChange={(event) => settings.setBenchmarkSymbol(event.target.value)}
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
            Data mode
            <select
              className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
              value={settings.dataMode}
              onChange={(event) => settings.setDataMode(event.target.value as DataMode)}
            >
              <option value="demo">Demo data</option>
              <option value="live">Live or cached market data</option>
            </select>
          </label>
        </section>

        {settings.settingsError ? (
          <Alert title="Setup needs attention" description={settings.settingsError} />
        ) : null}
        {settings.dataMode === "demo" ? (
          <Alert
            title="Demo data active"
            variant="warning"
            description="Prices are artificial and results are only for proving the web app flow."
          />
        ) : null}
      </CardContent>
    </Card>
  );
}
