import type { ReactNode } from "react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";

type MetricCardProps = {
  label: string;
  value: string;
  caption?: string;
  tone?: "neutral" | "positive" | "negative" | "accent";
  info?: ReactNode;
  className?: string;
};

const toneClasses = {
  neutral: "text-slate-950",
  positive: "text-emerald-700",
  negative: "text-rose-700",
  accent: "text-teal-700",
};

export function MetricCard({
  label,
  value,
  caption,
  tone = "neutral",
  info,
  className,
}: MetricCardProps) {
  return (
    <Card className={cn("min-h-32", className)}>
      <CardHeader className="pb-2">
        <CardTitle className="text-xs font-semibold uppercase tracking-[0.14em] text-slate-500">
          {label}
        </CardTitle>
      </CardHeader>
      <CardContent>
        <div className={cn("text-2xl font-semibold tracking-tight", toneClasses[tone])}>
          {value}
        </div>
        {caption ? <p className="mt-1 text-xs text-slate-500">{caption}</p> : null}
        {info ? <div className="mt-3">{info}</div> : null}
      </CardContent>
    </Card>
  );
}
