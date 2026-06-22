"use client";

import Link from "next/link";

import { StatusBanner } from "@/components/feedback/status-banner";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { SectionCard } from "@/components/layout/section-card";
import { Button } from "@/components/ui/button";
import { formatCurrency } from "@/lib/format";

type PortfolioSummaryProps = {
  title?: string;
};

export function PortfolioSummary({
  title = "Current portfolio",
}: PortfolioSummaryProps) {
  const settings = usePortfolioSettings();
  const assetNames = settings.selectedSymbols.map((symbol) => {
    const asset = settings.getAssetInfo(symbol);
    return asset ? asset.friendly_name : symbol;
  });
  const dataModeLabel =
    settings.dataMode === "cache_only"
      ? "Saved real market data only"
      : "Real market data";

  return (
    <SectionCard
      title={title}
      description="Saved browser-local configuration used by this page."
      action={
        <Button asChild href="/backtest">
          Edit portfolio
        </Button>
      }
      contentClassName="space-y-4"
    >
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
      <div className="grid gap-3 text-sm sm:grid-cols-2 xl:grid-cols-4">
        <SummaryItem label="Assets" value={assetNames.join(", ") || "None"} />
        <SummaryItem
          label="Weights"
          value={`${settings.weightTotal.toFixed(2)}% total`}
          state={settings.weightsAreValid ? "Ready" : "Needs attention"}
        />
        <SummaryItem
          label="Dates"
          value={`${settings.startDate} to ${settings.endDate}`}
        />
        <SummaryItem label="Data" value={dataModeLabel} />
        <SummaryItem
          label="Initial amount"
          value={formatCurrency(settings.initialCapital)}
        />
        <SummaryItem
          label="Monthly addition"
          value={formatCurrency(settings.monthlyContribution)}
        />
        <SummaryItem
          label="Rebalance"
          value={settings.rebalanceFrequency}
        />
        <SummaryItem
          label="Comparison asset"
          value={
            settings.benchmarkSymbol === "None"
              ? "None"
              : (settings.getAssetInfo(settings.benchmarkSymbol)?.friendly_name ??
                settings.benchmarkSymbol)
          }
        />
      </div>
      {!settings.weightsAreValid ? (
        <StatusBanner
          title="Weights need attention"
          description="Adjust weights on the Build & Simulate page before running this analysis."
          tone="warning"
          action={
            <Link href="/backtest" className="text-xs font-medium underline">
              Edit portfolio
            </Link>
          }
        />
      ) : null}
    </SectionCard>
  );
}

function SummaryItem({
  label,
  value,
  state,
}: {
  label: string;
  value: string;
  state?: string;
}) {
  return (
    <div className="rounded-md border border-slate-200 bg-slate-50 px-3 py-2">
      <div className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-500">
        {label}
      </div>
      <div className="mt-1 text-sm font-medium text-slate-950">{value}</div>
      {state ? <div className="mt-1 text-xs text-slate-500">{state}</div> : null}
    </div>
  );
}
