import { formatActualSource, formatDataSourceRange, formatDataSourceSummary } from "@/lib/data-source";
import type { DataSourceMetadata } from "@/lib/types";

type DataSourcePanelProps = {
  dataSource: DataSourceMetadata;
};

export function DataSourcePanel({ dataSource }: DataSourcePanelProps) {
  const badgeClassName =
    dataSource.actual_source === "demo"
      ? "border-amber-200 bg-amber-50 text-amber-900"
      : dataSource.actual_source === "cache"
        ? "border-sky-200 bg-sky-50 text-sky-900"
        : "border-emerald-200 bg-emerald-50 text-emerald-900";

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 text-sm shadow-sm">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`inline-flex rounded-full border px-2.5 py-1 text-xs font-semibold ${badgeClassName}`}
            >
              {formatActualSource(dataSource.actual_source)}
            </span>
            <h2 className="font-semibold text-slate-950">Data source</h2>
          </div>
          <p className="mt-2 leading-6 text-slate-600">
            {formatDataSourceSummary(dataSource)}
          </p>
        </div>
      </div>
      <dl className="mt-4 grid gap-3 text-slate-600 sm:grid-cols-2 xl:grid-cols-4">
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Provider
          </dt>
          <dd>{dataSource.provider ?? "Internal demo"}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Cache
          </dt>
          <dd>{dataSource.cache_hit ? "Cache hit" : "Not from cache"}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Data range
          </dt>
          <dd>{formatDataSourceRange(dataSource)}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Retrieved
          </dt>
          <dd>{dataSource.retrieved_at}</dd>
        </div>
      </dl>
      {dataSource.warnings.length > 0 ? (
        <div className="mt-4 rounded-md border border-amber-200 bg-amber-50 p-3 text-amber-950">
          <p className="font-medium">Data warnings</p>
          <ul className="mt-2 list-disc space-y-1 pl-5">
            {dataSource.warnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
