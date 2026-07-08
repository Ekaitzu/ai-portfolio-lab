"use client";

import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";

import type { TimeSeriesPoint } from "@/lib/types";

type PortfolioValueChartProps = {
  data: TimeSeriesPoint[];
  benchmark?: TimeSeriesPoint[] | null;
  currency?: string;
};

export function PortfolioValueChart({
  data,
  benchmark,
  currency = "USD",
}: PortfolioValueChartProps) {
  return (
    <TimeSeriesLineChart
      series={[
        { name: "Portfolio", data, color: "#0f766e" },
        ...(benchmark ? [{ name: "Benchmark", data: benchmark, color: "#2563eb" }] : []),
      ]}
      valueFormatter={(value) =>
        new Intl.NumberFormat(undefined, {
          style: "currency",
          currency,
          maximumFractionDigits: 0,
        }).format(value)
      }
    />
  );
}
