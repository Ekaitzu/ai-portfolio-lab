import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

type StatusTone = "info" | "warning" | "error" | "success";

const toneClasses: Record<StatusTone, string> = {
  info: "border-sky-200 bg-sky-50 text-sky-900",
  warning: "border-amber-200 bg-amber-50 text-amber-950",
  error: "border-rose-200 bg-rose-50 text-rose-950",
  success: "border-emerald-200 bg-emerald-50 text-emerald-950",
};

type StatusBannerProps = {
  title: string;
  description: string;
  tone?: StatusTone;
  action?: ReactNode;
};

export function StatusBanner({
  title,
  description,
  tone = "info",
  action,
}: StatusBannerProps) {
  return (
    <div
      className={cn(
        "rounded-lg border px-4 py-3 text-sm shadow-sm",
        toneClasses[tone],
      )}
    >
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="font-semibold text-slate-950">{title}</div>
          <p className="mt-1 leading-6">{description}</p>
        </div>
        {action ? <div className="shrink-0">{action}</div> : null}
      </div>
    </div>
  );
}
