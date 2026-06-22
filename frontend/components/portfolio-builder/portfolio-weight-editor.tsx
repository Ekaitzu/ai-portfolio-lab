import { Equal, Eraser, Scale } from "lucide-react";
import type { ReactNode } from "react";

import { StatusBanner } from "@/components/feedback/status-banner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { formatAssetClass } from "@/lib/portfolio-builder";
import type { InstrumentInfo } from "@/lib/types";

type PortfolioWeightEditorProps = {
  selectedInstrumentIds: string[];
  instruments: InstrumentInfo[];
  weights: Record<string, number>;
  weightTotal: number;
  weightsAreValid: boolean;
  onWeightChange: (instrumentId: string, value: number) => void;
  onRemove: (instrumentId: string) => void;
  onEqualWeights: () => void;
  onNormalizeWeights: () => void;
  onClearWeights: () => void;
};

export function PortfolioWeightEditor({
  selectedInstrumentIds,
  instruments,
  weights,
  weightTotal,
  weightsAreValid,
  onWeightChange,
  onRemove,
  onEqualWeights,
  onNormalizeWeights,
  onClearWeights,
}: PortfolioWeightEditorProps) {
  const instrumentMap = new Map(instruments.map((instrument) => [instrument.id, instrument]));
  const canNormalize = weightTotal > 0;

  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <h3 className="text-sm font-semibold text-slate-950">Assign weights</h3>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            Enter percentage weights. The total must be exactly 100% before a
            historical simulation can run.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <SmallActionButton onClick={onEqualWeights} disabled={selectedInstrumentIds.length === 0}>
            <Equal className="h-4 w-4" aria-hidden="true" />
            Equal
          </SmallActionButton>
          <SmallActionButton onClick={onNormalizeWeights} disabled={!canNormalize}>
            <Scale className="h-4 w-4" aria-hidden="true" />
            Normalize
          </SmallActionButton>
          <SmallActionButton onClick={onClearWeights} disabled={selectedInstrumentIds.length === 0}>
            <Eraser className="h-4 w-4" aria-hidden="true" />
            Clear
          </SmallActionButton>
        </div>
      </div>

      <div
        className={
          weightsAreValid
            ? "rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-3 text-sm font-semibold text-emerald-800"
            : "rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm font-semibold text-amber-900"
        }
        role="status"
      >
        Total weight: {weightTotal.toFixed(2)}%
      </div>

      {selectedInstrumentIds.length === 0 ? (
        <StatusBanner
          title="No assets selected"
          description="Return to asset selection and add at least one simulation-compatible instrument."
          tone="warning"
        />
      ) : null}

      <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
        <table className="min-w-[640px] w-full border-collapse text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500">
            <tr>
              <th className="px-4 py-3 font-semibold">Instrument</th>
              <th className="px-4 py-3 font-semibold">Exposure</th>
              <th className="px-4 py-3 text-right font-semibold">Weight</th>
              <th className="px-4 py-3 text-right font-semibold">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {selectedInstrumentIds.map((instrumentId) => {
              const instrument = instrumentMap.get(instrumentId);
              return (
                <tr key={instrumentId}>
                  <td className="px-4 py-3 align-top">
                    <div className="max-w-sm break-words font-medium text-slate-950">
                      {instrument?.short_name ?? instrumentId}
                    </div>
                    <div className="mt-1 break-all text-xs text-slate-500">
                      {instrumentId}
                    </div>
                  </td>
                  <td className="px-4 py-3 align-top text-slate-600">
                    {instrument
                      ? `${formatAssetClass(instrument.exposure.asset_class)} - ${instrument.exposure.display_name}`
                      : "Unknown"}
                  </td>
                  <td className="px-4 py-3 align-top">
                    <label className="sr-only" htmlFor={`weight-${instrumentId}`}>
                      {instrument?.short_name ?? instrumentId} weight
                    </label>
                    <Input
                      id={`weight-${instrumentId}`}
                      type="number"
                      min={0}
                      max={100}
                      step={0.01}
                      value={weights[instrumentId] ?? 0}
                      onChange={(event) =>
                        onWeightChange(instrumentId, Number(event.target.value))
                      }
                      className="ml-auto w-28 text-right"
                    />
                  </td>
                  <td className="px-4 py-3 text-right align-top">
                    <button
                      type="button"
                      onClick={() => onRemove(instrumentId)}
                      className="rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 shadow-sm hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2"
                    >
                      Remove
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function SmallActionButton({
  children,
  disabled,
  onClick,
}: {
  children: ReactNode;
  disabled?: boolean;
  onClick: () => void;
}) {
  return (
    <Button
      type="button"
      onClick={onClick}
      disabled={disabled}
      className="h-9 gap-2 bg-white px-3 text-xs text-slate-800 ring-1 ring-slate-200 hover:bg-slate-50"
    >
      {children}
    </Button>
  );
}
