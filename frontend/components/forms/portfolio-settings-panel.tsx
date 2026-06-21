"use client";

import { StatusBanner } from "@/components/feedback/status-banner";
import { ParameterInfo } from "@/components/education/parameter-info";
import { AssetCard } from "@/components/portfolio/asset-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { formatRequestedMode } from "@/lib/data-source";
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
  const weightIsValid = Math.abs(settings.weightTotal - 100) <= 0.0001;
  const dataSourceDescription = dataModeDescriptions[settings.dataMode];

  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        <p className="text-sm leading-6 text-slate-500">
          Configure the portfolio once, then reuse it for simulation, risk, and
          approach comparison.
        </p>
      </CardHeader>
      <CardContent className="space-y-6">
        {!settings.isHydrated ? (
          <StatusBanner
            title="Loading saved portfolio"
            description="Checking this browser for saved portfolio settings."
          />
        ) : null}
        {settings.restorationNotice ? (
          <StatusBanner
            title="Saved settings adjusted"
            description={settings.restorationNotice}
            tone="warning"
            action={
              <button
                className="text-xs font-medium text-amber-950 underline"
                onClick={settings.dismissRestorationNotice}
                type="button"
              >
                Dismiss
              </button>
            }
          />
        ) : null}
        <section className="space-y-3">
          <div>
            <h2 className="text-sm font-semibold text-slate-950">Assets</h2>
            <p className="text-xs leading-5 text-slate-500">
              Choose building blocks by plain-language names. Tickers are shown
              as secondary details.
            </p>
          </div>
          <div className="grid gap-3 xl:grid-cols-2">
            {settings.assetDetails.map((asset) => (
              <AssetCard
                key={asset.symbol}
                asset={asset}
                checked={settings.selectedSymbols.includes(asset.symbol)}
                weight={settings.weights[asset.symbol]}
                onToggle={() => settings.toggleSymbol(asset.symbol)}
              />
            ))}
          </div>
        </section>

        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold text-slate-950">Weights</h2>
            <span
              className={
                weightIsValid
                  ? "text-sm font-medium text-emerald-700"
                  : "text-sm font-medium text-amber-700"
              }
            >
              Total: {settings.weightTotal.toFixed(2)}%
            </span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {settings.selectedSymbols.map((symbol) => (
              <label key={symbol} className="space-y-1 text-sm text-slate-600">
                {(settings.getAssetInfo(symbol)?.friendly_name ?? symbol)} weight (%)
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
            Initial amount
            <Input
              type="number"
              min={1}
              value={settings.initialCapital}
              onChange={(event) => settings.setInitialCapital(Number(event.target.value))}
            />
          </label>
          <label className="space-y-1 text-sm text-slate-600">
            Monthly addition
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
            Rebalance schedule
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
        </section>

        <details className="rounded-lg border border-slate-200 bg-slate-50 p-4">
          <summary className="cursor-pointer text-sm font-semibold text-slate-950">
            Advanced settings
          </summary>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <div className="space-y-1 text-sm text-slate-600">
              <label>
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
              <ParameterInfo parameterId="monthly_withdrawal" />
            </div>
            <div className="space-y-1 text-sm text-slate-600">
              <label>
                Trading cost assumption (%)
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
              <ParameterInfo parameterId="transaction_cost_rate" />
            </div>
            <div className="space-y-1 text-sm text-slate-600">
              <label>
                Comparison asset
                <select
                  className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                  value={settings.benchmarkSymbol}
                  onChange={(event) => settings.setBenchmarkSymbol(event.target.value)}
                >
                  <option value="None">None</option>
                  {settings.assetDetails.map((asset) => (
                    <option key={asset.symbol} value={asset.symbol}>
                      {asset.friendly_name} ({asset.symbol})
                    </option>
                  ))}
                </select>
              </label>
              <ParameterInfo parameterId="comparison_asset" />
            </div>
            <div className="space-y-1 text-sm text-slate-600">
              <label>
                Data source
                <select
                  className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                  value={settings.dataMode}
                  onChange={(event) =>
                    settings.setDataMode(event.target.value as DataMode)
                  }
                >
                  <option value="demo">{formatRequestedMode("demo")}</option>
                  <option value="live">{formatRequestedMode("live")}</option>
                  <option value="cache">{formatRequestedMode("cache")}</option>
                </select>
              </label>
              <p className="text-xs leading-5 text-slate-500">
                {dataSourceDescription}
              </p>
              <ParameterInfo parameterId="data_mode" />
            </div>
          </div>
        </details>

        {settings.settingsError ? (
          <StatusBanner
            tone="error"
            title="Setup needs attention"
            description={settings.settingsError}
          />
        ) : null}
        {settings.dataMode === "demo" ? (
          <StatusBanner
            title="Demo data active"
            tone="warning"
            description="Prices are artificial and results are only for exploring the app flow."
          />
        ) : null}
        {settings.dataMode === "live" ? (
          <StatusBanner
            title="Live historical data active"
            tone="info"
            description="The app will request historical prices from the external provider only when a valid cache entry is unavailable."
          />
        ) : null}
        {settings.dataMode === "cache" ? (
          <StatusBanner
            title="Saved market data only"
            tone="info"
            description="The app will use local cached prices only and will not contact the provider."
          />
        ) : null}
      </CardContent>
    </Card>
  );
}

const dataModeDescriptions: Record<DataMode, string> = {
  demo: "Artificial and reproducible. No internet required.",
  live: "Historical prices requested from the external provider and cached locally.",
  cache: "Uses local cached data only and does not contact the provider.",
};
