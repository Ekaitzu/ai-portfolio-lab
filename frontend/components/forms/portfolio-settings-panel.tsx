"use client";

import Link from "next/link";
import { useMemo, useState, type ReactNode } from "react";

import {
  BuilderStepper,
  type BuilderStep,
  type BuilderStepDefinition,
} from "@/components/portfolio-builder/builder-stepper";
import { InstrumentFilters } from "@/components/portfolio-builder/instrument-filters";
import { InstrumentList } from "@/components/portfolio-builder/instrument-list";
import { PortfolioReview } from "@/components/portfolio-builder/portfolio-review";
import { PortfolioWeightEditor } from "@/components/portfolio-builder/portfolio-weight-editor";
import { SelectedAssetsPanel } from "@/components/portfolio-builder/selected-assets-panel";
import { ParameterInfo } from "@/components/education/parameter-info";
import { EmptyState } from "@/components/feedback/empty-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { formatRequestedMode } from "@/lib/data-source";
import {
  createDefaultBuilderFilters,
  filterBuilderInstruments,
  getSimulationReadinessIssues,
  type PortfolioBuilderFilters,
} from "@/lib/portfolio-builder";
import type {
  DataMode,
  InflationMode,
  RebalanceFrequency,
  ReportingCurrency,
} from "@/lib/types";

import type { PortfolioSettingsController } from "./use-portfolio-settings";

type PortfolioSettingsPanelProps = {
  settings: PortfolioSettingsController;
  title?: string;
  reviewAction?: ReactNode;
};

const builderSteps: BuilderStepDefinition[] = [
  {
    id: "select",
    label: "Select assets",
    description: "Search the real catalog and add simulation-compatible instruments.",
  },
  {
    id: "weights",
    label: "Assign weights",
    description: "Preserve, equalize, normalize, or clear weights explicitly.",
  },
  {
    id: "review",
    label: "Review and simulate",
    description: "Check assumptions and run the historical simulation.",
  },
];

export function PortfolioSettingsPanel({
  settings,
  title = "Portfolio setup",
  reviewAction,
}: PortfolioSettingsPanelProps) {
  const [step, setStep] = useState<BuilderStep>("select");
  const [filters, setFilters] = useState<PortfolioBuilderFilters>(
    createDefaultBuilderFilters,
  );
  const instruments = settings.instrumentDetails;
  const filteredInstruments = useMemo(
    () => filterBuilderInstruments(instruments, filters),
    [filters, instruments],
  );
  const readinessIssues = getSimulationReadinessIssues(
    settings.config,
    instruments,
  );
  const dataSourceDescription = dataModeDescriptions[settings.dataMode];

  return (
    <Card>
      <CardHeader>
        <CardTitle>{title}</CardTitle>
        <p className="max-w-3xl text-sm leading-6 text-slate-500">
          Configure once and reuse the same saved portfolio for simulation, risk,
          and approach comparison. The workflow is split into asset selection,
          weights, and final review so each choice is easier to inspect.
        </p>
      </CardHeader>
      <CardContent className="space-y-6">
        <SetupNotices settings={settings} />
        <BuilderStepper
          steps={builderSteps}
          currentStep={step}
          onStepChange={setStep}
        />

        {step === "select" ? (
          <SelectAssetsStep
            settings={settings}
            filters={filters}
            filteredInstruments={filteredInstruments}
            onFiltersChange={setFilters}
          />
        ) : null}

        {step === "weights" ? (
          <PortfolioWeightEditor
            selectedInstrumentIds={settings.selectedInstrumentIds}
            instruments={instruments}
            weights={settings.weights}
            weightTotal={settings.weightTotal}
            weightsAreValid={settings.weightsAreValid}
            onWeightChange={settings.setInstrumentWeight}
            onRemove={settings.removeInstrument}
            onEqualWeights={settings.setEqualWeights}
            onNormalizeWeights={settings.normalizeWeightsTo100}
            onClearWeights={settings.clearWeights}
          />
        ) : null}

        {step === "review" ? (
          <PortfolioReview
            selectedInstrumentIds={settings.selectedInstrumentIds}
            instruments={instruments}
            weights={settings.weights}
            startDate={settings.startDate}
            endDate={settings.endDate}
            initialCapital={settings.initialCapital}
            monthlyContribution={settings.monthlyContribution}
            monthlyWithdrawal={settings.monthlyWithdrawal}
            transactionCostPercent={settings.transactionCostPercent}
            rebalanceFrequency={settings.rebalanceFrequency}
            benchmarkInstrumentId={settings.benchmarkInstrumentId}
            dataMode={settings.dataMode}
            readinessIssues={readinessIssues}
          />
        ) : null}

        <SimulationAssumptions settings={settings} />

        {settings.settingsError ? (
          <StatusBanner
            tone="error"
            title="Setup needs attention"
            description={settings.settingsError}
          />
        ) : null}
        <DataModeNotice dataMode={settings.dataMode} description={dataSourceDescription} />
        {step === "review" && reviewAction ? reviewAction : null}
      </CardContent>
    </Card>
  );
}

function SetupNotices({
  settings,
}: {
  settings: PortfolioSettingsController;
}) {
  return (
    <>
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
    </>
  );
}

function SelectAssetsStep({
  settings,
  filters,
  filteredInstruments,
  onFiltersChange,
}: {
  settings: PortfolioSettingsController;
  filters: PortfolioBuilderFilters;
  filteredInstruments: ReturnType<typeof filterBuilderInstruments>;
  onFiltersChange: (filters: PortfolioBuilderFilters) => void;
}) {
  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <h2 className="text-sm font-semibold text-slate-950">Instrument catalog</h2>
          <p className="mt-1 max-w-3xl text-xs leading-5 text-slate-500">
            Browse real instruments with friendly names, ISINs, listings, and
            history status. Reference-only products are visible for education but
            cannot be added to a simulation in this version.
          </p>
        </div>
        <Link
          className="text-sm font-medium text-teal-700 underline"
          href="/instruments"
        >
          Open full catalog
        </Link>
      </div>

      {settings.instrumentDetails.length === 0 ? (
        <StatusBanner
          title="Catalog loading"
          description="The app is loading the full instrument catalog. Fallback portfolio labels remain available while this completes."
        />
      ) : null}

      <InstrumentFilters
        instruments={settings.instrumentDetails}
        filters={filters}
        onFiltersChange={onFiltersChange}
      />

      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_320px]">
        <div className="min-w-0 space-y-3">
          <div className="flex items-center justify-between gap-3 text-xs text-slate-500">
            <span>{filteredInstruments.length} instruments shown</span>
            <span>Selected: {settings.selectedInstrumentIds.length}</span>
          </div>
          {filteredInstruments.length > 0 ? (
            <InstrumentList
              instruments={filteredInstruments}
              selectedInstrumentIds={settings.selectedInstrumentIds}
              onAdd={settings.addInstrument}
              onRemove={settings.removeInstrument}
            />
          ) : (
            <EmptyState
              title="No instruments match these filters"
              description="Adjust the search, group, or advanced filters to continue browsing the catalog."
            />
          )}
        </div>
        <SelectedAssetsPanel
          selectedInstrumentIds={settings.selectedInstrumentIds}
          instruments={settings.instrumentDetails}
          weights={settings.weights}
          weightTotal={settings.weightTotal}
          onRemove={settings.removeInstrument}
        />
      </div>
    </section>
  );
}

function SimulationAssumptions({
  settings,
}: {
  settings: PortfolioSettingsController;
}) {
  return (
    <section className="space-y-4 rounded-lg border border-slate-200 bg-slate-50 p-4">
      <div>
        <h2 className="text-sm font-semibold text-slate-950">
          Simulation assumptions
        </h2>
        <p className="mt-1 text-xs leading-5 text-slate-500">
          These settings apply to the historical simulation request. Advanced
          items are optional and remain collapsed by default.
        </p>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
        <label className="space-y-1 text-sm text-slate-600">
          Report results in
          <select
            className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
            value={settings.reportingCurrency}
            onChange={(event) =>
              settings.setReportingCurrency(event.target.value as ReportingCurrency)
            }
          >
            <option value="EUR">EUR</option>
            <option value="USD">USD</option>
            <option value="GBP">GBP</option>
          </select>
        </label>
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
            onChange={(event) =>
              settings.setInitialCapital(Math.max(1, Number(event.target.value)))
            }
          />
        </label>
        <label className="space-y-1 text-sm text-slate-600">
          Monthly addition
          <Input
            type="number"
            min={0}
            value={settings.monthlyContribution}
            onChange={(event) =>
              settings.setMonthlyContribution(readNonNegative(event.target.value))
            }
          />
        </label>
        <label className="space-y-1 text-sm text-slate-600">
          Rebalance schedule
          <select
            className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
            value={settings.rebalanceFrequency}
            onChange={(event) =>
              settings.setRebalanceFrequency(event.target.value as RebalanceFrequency)
            }
          >
            <option value="none">None</option>
            <option value="monthly">Monthly</option>
            <option value="quarterly">Quarterly</option>
            <option value="yearly">Yearly</option>
          </select>
        </label>
      </div>

      <details className="rounded-lg border border-slate-200 bg-white p-4">
        <summary className="cursor-pointer text-sm font-semibold text-slate-950 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2">
          Advanced settings
        </summary>
        <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <div className="space-y-1 text-sm text-slate-600">
            <label>
              Monthly withdrawal
              <Input
                type="number"
                min={0}
                value={settings.monthlyWithdrawal}
                onChange={(event) =>
                  settings.setMonthlyWithdrawal(readNonNegative(event.target.value))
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
                  settings.setTransactionCostPercent(
                    readNonNegative(event.target.value),
                  )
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
                value={settings.benchmarkInstrumentId}
                onChange={(event) =>
                  settings.setBenchmarkInstrumentId(event.target.value)
                }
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
              Inflation view
              <select
                className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                value={settings.inflationMode}
                onChange={(event) =>
                  settings.setInflationMode(event.target.value as InflationMode)
                }
              >
                <option value="none">Nominal results</option>
                <option value="fixed_assumption">Fixed inflation assumption</option>
              </select>
            </label>
            <p className="text-xs leading-5 text-slate-500">
              Real values are shown only as start-date purchasing-power views.
            </p>
          </div>
          {settings.inflationMode === "fixed_assumption" ? (
            <div className="space-y-1 text-sm text-slate-600">
              <label>
                Fixed annual inflation (%)
                <Input
                  type="number"
                  min={-99}
                  max={50}
                  step={0.1}
                  value={settings.fixedAnnualInflationRate * 100}
                  onChange={(event) =>
                    settings.setFixedAnnualInflationRate(
                      readBoundedInflationRate(event.target.value),
                    )
                  }
                />
              </label>
              <p className="text-xs leading-5 text-slate-500">
                Scenario assumption only; historical CPI/HICP is not modeled in v1.8.
              </p>
            </div>
          ) : null}
          <div className="space-y-1 text-sm text-slate-600">
            <label>
              Data source
              <select
                className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
                value={settings.dataMode}
                onChange={(event) => settings.setDataMode(event.target.value as DataMode)}
              >
                <option value="auto">{formatRequestedMode("auto")}</option>
                <option value="live">{formatRequestedMode("live")}</option>
                <option value="cache_only">{formatRequestedMode("cache_only")}</option>
              </select>
            </label>
            <p className="text-xs leading-5 text-slate-500">
              {dataModeDescriptions[settings.dataMode]}
            </p>
            <ParameterInfo parameterId="data_mode" />
          </div>
        </div>
        <StatusBanner
          title="Currency note"
          tone="info"
          description="A EUR trading currency does not eliminate underlying foreign-currency exposure. No currency-conversion fees, spreads, taxes, or broker costs are modeled."
        />
      </details>
    </section>
  );
}

function DataModeNotice({
  dataMode,
  description,
}: {
  dataMode: DataMode;
  description: string;
}) {
  if (dataMode === "auto") {
    return (
      <StatusBanner
        title="Auto real market data active"
        tone="info"
        description="The app will use verified real cache entries when possible and otherwise request real historical observations from the configured provider."
      />
    );
  }
  if (dataMode === "live") {
    return (
      <StatusBanner
        title="Live historical data active"
        tone="info"
        description="The app will request historical prices from the third-party provider only when a valid fresh cache entry is unavailable."
      />
    );
  }
  return (
    <StatusBanner
      title="Saved market data only"
      tone="info"
      description={description}
    />
  );
}

function readNonNegative(rawValue: string): number {
  const value = Number(rawValue);
  return Number.isFinite(value) ? Math.max(0, value) : 0;
}

function readBoundedInflationRate(rawValue: string): number {
  const value = Number(rawValue);
  if (!Number.isFinite(value)) {
    return 0;
  }
  return Math.min(50, Math.max(-99, value)) / 100;
}

const dataModeDescriptions: Record<DataMode, string> = {
  auto: "Uses verified real cache entries when available, otherwise requests real historical observations.",
  live: "Historical prices requested from the third-party provider and cached locally.",
  cache_only: "Uses verified local cached real data only and does not contact the provider.",
};
