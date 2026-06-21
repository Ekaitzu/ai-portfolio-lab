"use client";

import type { Dispatch, SetStateAction } from "react";

import { usePortfolioContext } from "@/components/providers/portfolio-provider";
import {
  buildBacktestRequest,
  calculateWeightTotal,
  createEqualWeights,
  weightsAreValid,
  type PortfolioConfig,
} from "@/lib/portfolio-state";
import type { DataMode, RebalanceFrequency } from "@/lib/types";

type WeightInputs = Record<string, number>;

function resolveUpdate<T>(current: T, update: SetStateAction<T>): T {
  return typeof update === "function"
    ? (update as (currentValue: T) => T)(current)
    : update;
}

export function usePortfolioSettings() {
  const context = usePortfolioContext();
  const config = context.config;
  const weightTotal = calculateWeightTotal(config.selectedSymbols, config.weights);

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
      const nextSymbols = current.selectedSymbols.includes(symbol)
        ? current.selectedSymbols.filter((selected) => selected !== symbol)
        : [...current.selectedSymbols, symbol];
      const finalSymbols = nextSymbols.length > 0 ? nextSymbols : [];
      return {
        ...current,
        selectedSymbols: finalSymbols,
        weights: createEqualWeights(finalSymbols),
      };
    });
  }

  return {
    availableAssets: context.availableAssets,
    assetDetails: context.assetDetails,
    selectedSymbols: config.selectedSymbols,
    weights: config.weights,
    startDate: config.startDate,
    endDate: config.endDate,
    initialCapital: config.initialCapital,
    monthlyContribution: config.monthlyContribution,
    monthlyWithdrawal: config.monthlyWithdrawal,
    rebalanceFrequency: config.rebalanceFrequency,
    transactionCostPercent: config.transactionCostPercent,
    benchmarkSymbol: config.benchmarkSymbol,
    dataMode: config.dataMode,
    settingsError: context.settingsError,
    restorationNotice: context.restorationNotice,
    isHydrated: context.hydrated,
    fingerprint: context.fingerprint,
    weightTotal,
    weightsAreValid: weightsAreValid(config.selectedSymbols, config.weights),
    getAssetInfo: context.getAssetInfo,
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
    setBenchmarkSymbol: (value: string) => updateField("benchmarkSymbol", value),
    setDataMode: (value: DataMode) => updateField("dataMode", value),
    setSettingsError: () => undefined,
    toggleSymbol,
    buildRequest: () => buildBacktestRequest(config),
  };
}

export type PortfolioSettingsController = ReturnType<typeof usePortfolioSettings>;
