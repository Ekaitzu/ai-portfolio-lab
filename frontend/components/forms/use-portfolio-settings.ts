"use client";

import { useEffect, useMemo, useState } from "react";

import { getAssets } from "@/lib/api";
import type { BacktestRequest, DataMode, RebalanceFrequency } from "@/lib/types";

const defaultSymbols = ["SPY", "QQQ", "GLD", "TLT"];

type WeightInputs = Record<string, number>;

function defaultWeights(symbols: string[]): WeightInputs {
  const weight = symbols.length > 0 ? 100 / symbols.length : 0;
  return Object.fromEntries(symbols.map((symbol) => [symbol, weight]));
}

export function usePortfolioSettings() {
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
  const [settingsError, setSettingsError] = useState<string | null>(null);

  useEffect(() => {
    getAssets()
      .then((response) => setAvailableAssets(response.assets))
      .catch(() => {
        setSettingsError(
          "Could not load API assets. Confirm the FastAPI server is running.",
        );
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

  function buildRequest(): { request: BacktestRequest | null; error: string | null } {
    if (selectedSymbols.length === 0) {
      return { request: null, error: "Select at least one asset." };
    }
    if (Math.abs(weightTotal - 100) > 0.0001) {
      return {
        request: null,
        error: "Weights must total 100% before running a simulation.",
      };
    }
    return {
      request: {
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
      },
      error: null,
    };
  }

  return {
    availableAssets,
    selectedSymbols,
    weights,
    startDate,
    endDate,
    initialCapital,
    monthlyContribution,
    monthlyWithdrawal,
    rebalanceFrequency,
    transactionCostPercent,
    benchmarkSymbol,
    dataMode,
    settingsError,
    weightTotal,
    setWeights,
    setStartDate,
    setEndDate,
    setInitialCapital,
    setMonthlyContribution,
    setMonthlyWithdrawal,
    setRebalanceFrequency,
    setTransactionCostPercent,
    setBenchmarkSymbol,
    setDataMode,
    setSettingsError,
    toggleSymbol,
    buildRequest,
  };
}

export type PortfolioSettingsController = ReturnType<typeof usePortfolioSettings>;
