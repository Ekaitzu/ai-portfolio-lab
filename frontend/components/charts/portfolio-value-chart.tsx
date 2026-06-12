"use client";

import { TimeSeriesLineChart } from "@/components/charts/time-series-line-chart";

import type { TimeSeriesPoint } from "@/lib/types";

type PortfolioValueChartProps = {
  data: TimeSeriesPoint[];
  benchmark?: TimeSeriesPoint[] | null;
};

export function PortfolioValueChart({ data, benchmark }: PortfolioValueChartProps) {
  return (
    <TimeSeriesLineChart
      series={[
        { name: "Portfolio", data, color: "#0f766e" },
        ...(benchmark ? [{ name: "Benchmark", data: benchmark, color: "#2563eb" }] : []),
      ]}
      valueFormatter={(value) =>
        `$${value.toLocaleString(undefined, { maximumFractionDigits: 0 })}`
      }
    />
  );
}
