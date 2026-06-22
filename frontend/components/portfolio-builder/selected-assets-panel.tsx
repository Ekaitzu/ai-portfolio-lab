import { X } from "lucide-react";

import { formatAssetClass, getPreferredListing } from "@/lib/portfolio-builder";
import type { InstrumentInfo } from "@/lib/types";

type SelectedAssetsPanelProps = {
  selectedInstrumentIds: string[];
  instruments: InstrumentInfo[];
  weights: Record<string, number>;
  weightTotal: number;
  onRemove: (instrumentId: string) => void;
};

export function SelectedAssetsPanel({
  selectedInstrumentIds,
  instruments,
  weights,
  weightTotal,
  onRemove,
}: SelectedAssetsPanelProps) {
  const instrumentMap = new Map(instruments.map((instrument) => [instrument.id, instrument]));

  return (
    <aside className="rounded-lg border border-slate-200 bg-slate-50 p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-semibold text-slate-950">Selected assets</h3>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            Add instruments first, then assign weights in the next step.
          </p>
        </div>
        <span className="rounded-full bg-white px-2.5 py-1 text-xs font-semibold text-slate-700 ring-1 ring-slate-200">
          {selectedInstrumentIds.length}
        </span>
      </div>

      {selectedInstrumentIds.length === 0 ? (
        <div className="mt-4 rounded-md border border-dashed border-slate-300 bg-white p-4 text-sm text-slate-500">
          No assets selected yet.
        </div>
      ) : (
        <div className="mt-4 space-y-2">
          {selectedInstrumentIds.map((instrumentId) => {
            const instrument = instrumentMap.get(instrumentId);
            const listing = instrument ? getPreferredListing(instrument) : undefined;
            return (
              <div
                key={instrumentId}
                className="rounded-md border border-slate-200 bg-white p-3"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="break-words text-sm font-semibold text-slate-950">
                      {instrument?.short_name ?? instrumentId}
                    </div>
                    <div className="mt-1 text-xs leading-5 text-slate-500">
                      {instrument
                        ? `${formatAssetClass(instrument.exposure.asset_class)} - ${instrument.exposure.display_name}`
                        : instrumentId}
                    </div>
                    <div className="mt-1 text-xs text-slate-500">
                      {listing
                        ? `${listing.ticker} ${listing.exchange_name}`
                        : "Listing unavailable"}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => onRemove(instrumentId)}
                    className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-md border border-slate-200 bg-white text-slate-500 hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
                    aria-label={`Remove ${instrument?.short_name ?? instrumentId}`}
                  >
                    <X className="h-4 w-4" aria-hidden="true" />
                  </button>
                </div>
                <div className="mt-2 text-xs font-medium text-slate-700">
                  Weight: {(weights[instrumentId] ?? 0).toFixed(2)}%
                </div>
              </div>
            );
          })}
        </div>
      )}

      <div className="mt-4 rounded-md border border-slate-200 bg-white px-3 py-2 text-sm">
        <span className="text-slate-500">Current total weight</span>
        <span className="float-right font-semibold text-slate-950">
          {weightTotal.toFixed(2)}%
        </span>
      </div>
    </aside>
  );
}
