"use client";

import { useEffect, useMemo, useState } from "react";

import { EmptyState } from "@/components/feedback/empty-state";
import { LoadingState } from "@/components/feedback/loading-state";
import { StatusBanner } from "@/components/feedback/status-banner";
import { InstrumentCard } from "@/components/instruments/instrument-card";
import { Input } from "@/components/ui/input";
import { getInstruments } from "@/lib/api";
import { filterInstruments } from "@/lib/instruments";
import type { InstrumentInfo } from "@/lib/types";

export function InstrumentBrowser() {
  const [instruments, setInstruments] = useState<InstrumentInfo[]>([]);
  const [query, setQuery] = useState("");
  const [assetClass, setAssetClass] = useState("all");
  const [simulationOnly, setSimulationOnly] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getInstruments()
      .then((response) => {
        setInstruments(response.instruments);
        setError(null);
      })
      .catch(() => {
        setError("Instrument catalog could not be loaded from the API.");
      })
      .finally(() => setIsLoading(false));
  }, []);

  const assetClasses = useMemo(
    () =>
      Array.from(
        new Set(instruments.map((instrument) => instrument.exposure.asset_class)),
      ).sort(),
    [instruments],
  );
  const filtered = filterInstruments(instruments, {
    query,
    assetClass,
    simulationOnly,
  });

  return (
    <section className="space-y-4">
      <div className="grid gap-3 rounded-lg border border-slate-200 bg-white p-4 shadow-sm md:grid-cols-3">
        <label className="space-y-1 text-sm text-slate-600 md:col-span-2">
          Search by name, ISIN, ticker, or exposure
          <Input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Try IE00BK5BQT80, SXR8, gold..."
          />
        </label>
        <label className="space-y-1 text-sm text-slate-600">
          Asset class
          <select
            className="h-10 w-full rounded-md border border-slate-200 bg-white px-3 text-sm"
            value={assetClass}
            onChange={(event) => setAssetClass(event.target.value)}
          >
            <option value="all">All asset classes</option>
            {assetClasses.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>
        </label>
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={simulationOnly}
            onChange={(event) => setSimulationOnly(event.target.checked)}
          />
          Show simulation-compatible instruments only
        </label>
      </div>

      {error ? <StatusBanner title="Catalog unavailable" description={error} tone="error" /> : null}
      {isLoading ? <LoadingState label="Loading instrument catalog..." /> : null}
      {!isLoading && filtered.length === 0 ? (
        <EmptyState
          title="No instruments match the current filters"
          description="Adjust the search text or filters to browse the educational catalog."
        />
      ) : null}
      <div className="grid gap-4 xl:grid-cols-2">
        {filtered.map((instrument) => (
          <InstrumentCard key={instrument.id} instrument={instrument} />
        ))}
      </div>
    </section>
  );
}
