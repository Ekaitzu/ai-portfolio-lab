import { Check, Plus } from "lucide-react";

import {
  formatAssetClass,
  formatToken,
  getPreferredListing,
} from "@/lib/portfolio-builder";
import { cn } from "@/lib/utils";
import type { InstrumentInfo } from "@/lib/types";

type InstrumentListProps = {
  instruments: InstrumentInfo[];
  selectedInstrumentIds: string[];
  onAdd: (instrumentId: string) => void;
  onRemove: (instrumentId: string) => void;
};

export function InstrumentList({
  instruments,
  selectedInstrumentIds,
  onAdd,
  onRemove,
}: InstrumentListProps) {
  const selectedSet = new Set(selectedInstrumentIds);

  return (
    <div className="divide-y divide-slate-200 overflow-hidden rounded-lg border border-slate-200 bg-white">
      {instruments.map((instrument) => {
        const selected = selectedSet.has(instrument.id);
        return (
          <InstrumentListItem
            key={instrument.id}
            instrument={instrument}
            selected={selected}
            onAdd={onAdd}
            onRemove={onRemove}
          />
        );
      })}
    </div>
  );
}

function InstrumentListItem({
  instrument,
  selected,
  onAdd,
  onRemove,
}: {
  instrument: InstrumentInfo;
  selected: boolean;
  onAdd: (instrumentId: string) => void;
  onRemove: (instrumentId: string) => void;
}) {
  const listing = getPreferredListing(instrument);
  const canSimulate = instrument.available_for_portfolio;

  return (
    <article className="grid gap-3 p-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-center">
      <div className="min-w-0 space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h3 className="min-w-0 break-words text-sm font-semibold text-slate-950">
            {instrument.short_name}
          </h3>
          <span
            className={cn(
              "rounded-full border px-2 py-0.5 text-[11px] font-semibold",
              canSimulate
                ? "border-emerald-200 bg-emerald-50 text-emerald-800"
                : "border-slate-200 bg-slate-50 text-slate-600",
            )}
          >
            {canSimulate ? "Exact history" : "Reference only"}
          </span>
        </div>
        <p className="line-clamp-2 text-xs leading-5 text-slate-500">
          {instrument.exposure.display_name} - {instrument.exposure.short_description}
        </p>
        <dl className="grid gap-2 text-xs text-slate-600 sm:grid-cols-3">
          <Info label="ISIN" value={instrument.isin ?? "Not available"} />
          <Info
            label="Listing"
            value={
              listing
                ? `${listing.ticker} - ${listing.exchange_name} - ${listing.trading_currency}`
                : "No verified listing"
            }
          />
          <Info
            label="Type"
            value={`${formatAssetClass(instrument.exposure.asset_class)} - ${formatToken(instrument.vehicle_type)}`}
          />
        </dl>
      </div>
      <div className="flex justify-end">
        {selected ? (
          <button
            type="button"
            onClick={() => onRemove(instrument.id)}
            className="inline-flex h-9 items-center justify-center gap-2 rounded-md border border-teal-200 bg-teal-50 px-3 text-xs font-semibold text-teal-900 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
          >
            <Check className="h-4 w-4" aria-hidden="true" />
            Selected
          </button>
        ) : (
          <button
            type="button"
            onClick={() => onAdd(instrument.id)}
            disabled={!canSimulate}
            className="inline-flex h-9 items-center justify-center gap-2 rounded-md border border-slate-200 bg-white px-3 text-xs font-semibold text-slate-800 shadow-sm hover:bg-slate-50 disabled:cursor-not-allowed disabled:bg-slate-50 disabled:text-slate-400 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
            title={
              canSimulate
                ? "Add to portfolio"
                : "Reference-only instruments cannot be simulated in this version"
            }
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            Add
          </button>
        )}
      </div>
    </article>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-w-0">
      <dt className="font-semibold uppercase tracking-wide text-slate-400">{label}</dt>
      <dd className="mt-0.5 break-words text-slate-700">{value}</dd>
    </div>
  );
}
