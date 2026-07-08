import {
  formatActualSource,
  formatDataSourceRange,
  formatDataSourceSummary,
  formatEffectiveDataSourceRange,
} from "@/lib/data-source";
import type { DataSourceMetadata } from "@/lib/types";

type DataSourcePanelProps = {
  dataSource: DataSourceMetadata;
};

export function DataSourcePanel({ dataSource }: DataSourcePanelProps) {
  const badgeClassName =
    dataSource.actual_source === "cache"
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
          <dd>{dataSource.provider ?? "Unavailable"}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Cache
          </dt>
          <dd>{dataSource.cache_hit ? "Cache hit" : "Not from cache"}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Returned range
          </dt>
          <dd>{formatDataSourceRange(dataSource)}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Effective range
          </dt>
          <dd>{formatEffectiveDataSourceRange(dataSource)}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Reporting currency
          </dt>
          <dd>{dataSource.reporting_currency}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Retrieved
          </dt>
          <dd>{dataSource.retrieved_at}</dd>
        </div>
      </dl>
      <dl className="mt-4 grid gap-3 text-slate-600 sm:grid-cols-2 xl:grid-cols-4">
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Currency policy
          </dt>
          <dd>{dataSource.currency_policy_version}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Inflation mode
          </dt>
          <dd>{dataSource.inflation.inflation_mode}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Inflation assumption
          </dt>
          <dd>
            {dataSource.inflation.fixed_annual_inflation_rate === null
              ? "None"
              : `${(dataSource.inflation.fixed_annual_inflation_rate * 100).toFixed(2)}%`}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Purchasing-power reference
          </dt>
          <dd>{dataSource.inflation.purchasing_power_reference_date ?? "Nominal only"}</dd>
        </div>
      </dl>
      <dl className="mt-4 grid gap-3 text-slate-600 sm:grid-cols-2 xl:grid-cols-4">
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Series semantics
          </dt>
          <dd>{dataSource.price_series_semantics}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Price field
          </dt>
          <dd>
            {dataSource.price_field} · policy {dataSource.price_policy_version}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Adjustment basis
          </dt>
          <dd>{dataSource.adjustment_basis}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Adjustments
          </dt>
          <dd>
            Distributions {dataSource.distributions_adjusted ? "included" : "not included"};
            splits {dataSource.splits_adjusted ? "included" : "not included"}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Engine
          </dt>
          <dd>
            Financial engine {dataSource.financial_engine_version}; formulas{" "}
            {dataSource.formula_spec_version}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Validation policy
          </dt>
          <dd>{dataSource.validation_policy}</dd>
        </div>
        <div>
          <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            Alignment
          </dt>
          <dd>{dataSource.alignment_policy ?? "Raw observations"}</dd>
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
      {dataSource.instrument_mappings.length > 0 ? (
        <div className="mt-4 rounded-md border border-slate-200 bg-slate-50 p-3 text-slate-700">
          <p className="font-medium text-slate-950">Instrument history support</p>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            Current result source and instrument historical capability are separate.
            These mappings identify the exact provider series used for this
            historical simulation.
          </p>
          <ul className="mt-2 space-y-1 text-xs">
            {dataSource.instrument_mappings.map((mapping) => (
              <li key={mapping.instrument_id}>
                <span className="font-medium">{mapping.instrument_id}</span> uses{" "}
                {mapping.provider} {mapping.provider_symbol} ({mapping.currency ?? "currency unavailable"},{" "}
                {mapping.series_type})
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {dataSource.fx_conversions.length > 0 ? (
        <div className="mt-4 rounded-md border border-slate-200 bg-slate-50 p-3 text-slate-700">
          <p className="font-medium text-slate-950">FX conversion policy</p>
          <p className="mt-1 text-xs leading-5 text-slate-500">
            Prices are converted before returns and strategy signals are calculated.
            Daily market and FX closes may not be perfectly time-synchronized; this
            is an end-of-day historical valuation convention.
          </p>
          <ul className="mt-2 space-y-1 text-xs">
            {dataSource.fx_conversions.map((conversion) => (
              <li
                key={`${conversion.source_currency}-${conversion.reporting_currency}-${conversion.provider_symbol ?? "identity"}`}
              >
                {conversion.source_currency} to {conversion.reporting_currency}:{" "}
                {conversion.conversion_method}
                {conversion.provider_symbol
                  ? ` via ${conversion.provider_symbol} (${conversion.quote_convention}, max staleness ${conversion.max_staleness_calendar_days} days)`
                  : " conversion"}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
