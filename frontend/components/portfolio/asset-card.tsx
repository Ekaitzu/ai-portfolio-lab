import type { AssetInfo } from "@/lib/types";

type AssetCardProps = {
  asset: AssetInfo;
  checked: boolean;
  weight?: number;
  onToggle: () => void;
};

export function AssetCard({ asset, checked, weight, onToggle }: AssetCardProps) {
  return (
    <label className="flex cursor-pointer gap-3 rounded-lg border border-slate-200 bg-white p-3 text-sm shadow-sm transition hover:border-teal-200 hover:bg-teal-50/40">
      <input
        type="checkbox"
        checked={checked}
        onChange={onToggle}
        className="mt-1"
      />
      <span className="space-y-1">
        <span className="block font-semibold text-slate-950">
          {asset.friendly_name}
        </span>
        <span className="block text-xs font-medium uppercase tracking-[0.12em] text-slate-500">
          Instrument ID: {asset.symbol} - {asset.purpose}
        </span>
        <span className="block leading-5 text-slate-600">{asset.description}</span>
        <span className="block text-xs text-slate-500">{asset.risk_label}</span>
        {typeof weight === "number" ? (
          <span className="block text-xs font-medium text-teal-700">
            Current weight: {weight.toFixed(2)}%
          </span>
        ) : null}
      </span>
    </label>
  );
}
