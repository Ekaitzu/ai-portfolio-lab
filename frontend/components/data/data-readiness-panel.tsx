import { formatReadinessStatus, readinessSummary, readinessTone, recordRange } from "@/lib/readiness";
import type { DataReadinessResponse } from "@/lib/types";

type DataReadinessPanelProps = {
  readiness: DataReadinessResponse | null;
  isCurrent: boolean;
  isLoading: boolean;
  canCheck: boolean;
  canFetch: boolean;
  onCheck: () => void;
  onFetch: () => void;
};

export function DataReadinessPanel({
  readiness,
  isCurrent,
  isLoading,
  canCheck,
  canFetch,
  onCheck,
  onFetch,
}: DataReadinessPanelProps) {
  const stale = readiness !== null && !isCurrent;
  const title = readiness
    ? formatReadinessStatus(readiness.status)
    : "Market-data readiness";
  const tone = readiness ? readinessTone(readiness.status) : "info";

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 text-sm shadow-sm">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h3 className="font-semibold text-slate-950">
            {stale ? "Readiness needs an update" : title}
          </h3>
          <p className="mt-1 leading-6 text-slate-600">
            {stale
              ? "Portfolio settings changed after the last data check."
              : readiness
                ? readinessSummary(readiness)
                : "Check exact real historical-data coverage before running the simulation."}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            className="rounded-md border border-slate-200 bg-white px-3 py-2 text-xs font-medium text-slate-900 shadow-sm disabled:opacity-50"
            disabled={!canCheck || isLoading}
            onClick={onCheck}
            type="button"
          >
            {isLoading ? "Checking..." : "Check data readiness"}
          </button>
          {canFetch ? (
            <button
              className="rounded-md bg-teal-700 px-3 py-2 text-xs font-medium text-white shadow-sm disabled:opacity-50"
              disabled={!canCheck || isLoading}
              onClick={onFetch}
              type="button"
            >
              Fetch real market data
            </button>
          ) : null}
        </div>
      </div>

      {readiness ? (
        <div
          className={`mt-4 rounded-md border p-3 ${
            tone === "success"
              ? "border-emerald-200 bg-emerald-50 text-emerald-950"
              : tone === "warning"
                ? "border-amber-200 bg-amber-50 text-amber-950"
                : tone === "error"
                  ? "border-rose-200 bg-rose-50 text-rose-950"
                  : "border-sky-200 bg-sky-50 text-sky-950"
          }`}
        >
          <p className="font-medium">{formatReadinessStatus(readiness.status)}</p>
          <p className="mt-1 text-xs leading-5">{readinessSummary(readiness)}</p>
        </div>
      ) : null}

      {readiness?.records.length ? (
        <div className="mt-4 overflow-x-auto rounded-md border border-slate-200">
          <table className="min-w-[760px] w-full text-left text-xs">
            <thead className="bg-slate-50 uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-3 py-2 font-semibold">Instrument</th>
                <th className="px-3 py-2 font-semibold">Status</th>
                <th className="px-3 py-2 font-semibold">Effective range</th>
                <th className="px-3 py-2 font-semibold">Provider</th>
                <th className="px-3 py-2 font-semibold">Observations</th>
                <th className="px-3 py-2 font-semibold">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {readiness.records.map((record) => (
                <tr key={`${record.instrument_id}-${record.provider_symbol}`}>
                  <td className="px-3 py-2 align-top">
                    <div className="font-medium text-slate-950">
                      {record.display_name}
                    </div>
                    <div className="break-all text-slate-500">
                      {record.instrument_id}
                    </div>
                  </td>
                  <td className="px-3 py-2 align-top">
                    {formatReadinessStatus(record.readiness_status)}
                    <div className="mt-1 text-slate-500">
                      {record.validation_message}
                    </div>
                  </td>
                  <td className="px-3 py-2 align-top">{recordRange(record)}</td>
                  <td className="px-3 py-2 align-top">
                    {record.provider ?? "Unavailable"}{" "}
                    {record.provider_symbol ? `(${record.provider_symbol})` : ""}
                  </td>
                  <td className="px-3 py-2 align-top">
                    {record.observation_count}
                  </td>
                  <td className="px-3 py-2 align-top">
                    {record.recovery_action ?? "No action needed"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : null}
    </section>
  );
}
