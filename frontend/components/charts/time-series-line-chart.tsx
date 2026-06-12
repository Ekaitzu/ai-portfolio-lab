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

type ChartSeries = {
  name: string;
  data: TimeSeriesPoint[];
  color?: string;
};

type TimeSeriesLineChartProps = {
  series: ChartSeries[];
  valueFormatter?: (value: number) => string;
};

const defaultColors = ["#0f766e", "#2563eb", "#7c3aed", "#c2410c", "#be123c"];

export function TimeSeriesLineChart({
  series,
  valueFormatter = (value) => value.toLocaleString(),
}: TimeSeriesLineChartProps) {
  const rowsByDate = new Map<string, Record<string, string | number>>();
  for (const item of series) {
    for (const point of item.data) {
      const row = rowsByDate.get(point.date) ?? { date: point.date };
      row[item.name] = point.value;
      rowsByDate.set(point.date, row);
    }
  }
  const rows = Array.from(rowsByDate.values()).sort((left, right) =>
    String(left.date).localeCompare(String(right.date)),
  );

  return (
    <div className="h-80 w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={rows} margin={{ left: 12, right: 12, top: 12, bottom: 12 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis
            dataKey="date"
            minTickGap={32}
            tick={{ fill: "#64748b", fontSize: 12 }}
          />
          <YAxis
            tick={{ fill: "#64748b", fontSize: 12 }}
            tickFormatter={(value: number) => valueFormatter(value)}
          />
          <Tooltip
            formatter={(value, name) => [
              valueFormatter(Number(value ?? 0)),
              String(name),
            ]}
          />
          {series.map((item, index) => (
            <Line
              key={item.name}
              type="monotone"
              dataKey={item.name}
              stroke={item.color ?? defaultColors[index % defaultColors.length]}
              strokeWidth={2.5}
              dot={false}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
