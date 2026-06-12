"use client";

import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { TimeSeriesPoint } from "@/lib/types";

type PortfolioValueChartProps = {
  data: TimeSeriesPoint[];
};

export function PortfolioValueChart({ data }: PortfolioValueChartProps) {
  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ left: 12, right: 12, top: 12, bottom: 12 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            dataKey="date"
            minTickGap={32}
            tick={{ fill: "#64748b", fontSize: 12 }}
          />
          <YAxis
            tick={{ fill: "#64748b", fontSize: 12 }}
            tickFormatter={(value: number) => `$${Math.round(value).toLocaleString()}`}
          />
          <Tooltip
            formatter={(value) => {
              const numericValue = Number(value ?? 0);
              return [
                `$${numericValue.toLocaleString(undefined, {
                  maximumFractionDigits: 2,
                })}`,
                "Portfolio value",
              ];
            }}
          />
          <Line
            type="monotone"
            dataKey="value"
            stroke="#0f766e"
            strokeWidth={2.5}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
