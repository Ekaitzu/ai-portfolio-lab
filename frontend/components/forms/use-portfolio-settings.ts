"use client";

import type { Dispatch, SetStateAction } from "react";

import { usePortfolioContext } from "@/components/providers/portfolio-provider";
import {
  addInstrumentToConfig,
  buildBacktestRequest,
  calculateWeightTotal,
  clearWeightsForConfig,
  normalizeWeightsForConfig,
  removeInstrumentFromConfig,
  setEqualWeightsForConfig,
  setInstrumentWeightForConfig,
  weightsAreValid,
  type PortfolioConfig,
} from "@/lib/portfolio-state";
import type {
  DataMode,
  InflationMode,
  RebalanceFrequency,
  ReportingCurrency,
} from "@/lib/types";

type WeightInputs = Record<string, number>;

function resolveUpdate<T>(current: T, update: SetStateAction<T>): T {
  return typeof update === "function"
    ? (update as (currentValue: T) => T)(current)
    : update;
}

export function usePortfolioSettings() {
  const context = usePortfolioContext();
  const config = context.config;
  const weightTotal = calculateWeightTotal(
    config.selectedInstrumentIds,
    config.weights,
  );

  function updateField<K extends keyof PortfolioConfig>(
    field: K,
    value: PortfolioConfig[K],
  ): void {
    context.updateConfig((current) => ({ ...current, [field]: value }));
  }

  const setWeights: Dispatch<SetStateAction<WeightInputs>> = (update) => {
    context.updateConfig((current) => ({
      ...current,
      weights: resolveUpdate(current.weights, update),
    }));
  };

  function toggleSymbol(symbol: string): void {
    context.updateConfig((current) => {
      return current.selectedInstrumentIds.includes(symbol)
        ? removeInstrumentFromConfig(current, symbol)
        : addInstrumentToConfig(current, symbol);
    });
  }

  return {
    config,
    availableAssets: context.availableAssets,
    assetDetails: context.assetDetails,
    instrumentDetails: context.instrumentDetails,
    selectedSymbols: config.selectedInstrumentIds,
    selectedInstrumentIds: config.selectedInstrumentIds,
    weights: config.weights,
    startDate: config.startDate,
    endDate: config.endDate,
    initialCapital: config.initialCapital,
    monthlyContribution: config.monthlyContribution,
    monthlyWithdrawal: config.monthlyWithdrawal,
    rebalanceFrequency: config.rebalanceFrequency,
    transactionCostPercent: config.transactionCostPercent,
    benchmarkSymbol: config.benchmarkInstrumentId,
    benchmarkInstrumentId: config.benchmarkInstrumentId,
    defensiveInstrumentId: config.defensiveInstrumentId,
    dataMode: config.dataMode,
    reportingCurrency: config.reportingCurrency,
    inflationMode: config.inflationMode,
    fixedAnnualInflationRate: config.fixedAnnualInflationRate,
    settingsError: context.settingsError,
    restorationNotice: context.restorationNotice,
    isHydrated: context.hydrated,
    fingerprint: context.fingerprint,
    weightTotal,
    weightsAreValid: weightsAreValid(config.selectedInstrumentIds, config.weights),
    getAssetInfo: context.getAssetInfo,
    getInstrumentInfo: context.getInstrumentInfo,
    dismissRestorationNotice: context.dismissRestorationNotice,
    resetConfig: context.resetConfig,
    setWeights,
    setStartDate: (value: string) => updateField("startDate", value),
    setEndDate: (value: string) => updateField("endDate", value),
    setInitialCapital: (value: number) => updateField("initialCapital", value),
    setMonthlyContribution: (value: number) =>
      updateField("monthlyContribution", value),
    setMonthlyWithdrawal: (value: number) => updateField("monthlyWithdrawal", value),
    setRebalanceFrequency: (value: RebalanceFrequency) =>
      updateField("rebalanceFrequency", value),
    setTransactionCostPercent: (value: number) =>
      updateField("transactionCostPercent", value),
    setBenchmarkSymbol: (value: string) => updateField("benchmarkInstrumentId", value),
    setBenchmarkInstrumentId: (value: string) =>
      updateField("benchmarkInstrumentId", value),
    setDefensiveInstrumentId: (value: string) =>
      updateField("defensiveInstrumentId", value),
    setDataMode: (value: DataMode) => updateField("dataMode", value),
    setReportingCurrency: (value: ReportingCurrency) =>
      updateField("reportingCurrency", value),
    setInflationMode: (value: InflationMode) => updateField("inflationMode", value),
    setFixedAnnualInflationRate: (value: number) =>
      updateField("fixedAnnualInflationRate", value),
    setSettingsError: () => undefined,
    addInstrument: (instrumentId: string) =>
      context.updateConfig((current) => addInstrumentToConfig(current, instrumentId)),
    removeInstrument: (instrumentId: string) =>
      context.updateConfig((current) => removeInstrumentFromConfig(current, instrumentId)),
    setInstrumentWeight: (instrumentId: string, weight: number) =>
      context.updateConfig((current) =>
        setInstrumentWeightForConfig(current, instrumentId, weight),
      ),
    setEqualWeights: () =>
      context.updateConfig((current) => setEqualWeightsForConfig(current)),
    normalizeWeightsTo100: () =>
      context.updateConfig((current) => normalizeWeightsForConfig(current)),
    clearWeights: () => context.updateConfig((current) => clearWeightsForConfig(current)),
    toggleSymbol,
    buildRequest: () => buildBacktestRequest(config),
  };
}

export type PortfolioSettingsController = ReturnType<typeof usePortfolioSettings>;
