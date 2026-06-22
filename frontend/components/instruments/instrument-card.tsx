import type { InstrumentInfo } from "@/lib/types";
import { BROKER_SAFE_COPY, historyBadgeLabel } from "@/lib/instruments";

type InstrumentCardProps = {
  instrument: InstrumentInfo;
};

export function InstrumentCard({ instrument }: InstrumentCardProps) {
  const preferredListing = instrument.listings.find(
    (listing) => listing.is_preferred_data_listing,
  );
  const canSimulate = instrument.historical_series.available_for_simulation;

  return (
    <article className="rounded-lg border border-slate-200 bg-white p-4 text-sm shadow-sm">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.12em] text-slate-500">
            {instrument.vehicle_type.replaceAll("_", " ")}
          </p>
          <h2 className="mt-1 text-base font-semibold text-slate-950">
            {instrument.short_name}
          </h2>
          <p className="mt-1 leading-6 text-slate-600">{instrument.legal_name}</p>
        </div>
        <span
          className={
            canSimulate
              ? "rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-800"
              : "rounded-full border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-semibold text-slate-600"
          }
        >
          {historyBadgeLabel(instrument)}
        </span>
      </div>

      <dl className="mt-4 grid gap-3 sm:grid-cols-2">
        <Info label="Instrument ID" value={instrument.id} />
        <Info label="ISIN" value={instrument.isin ?? "Not available"} />
        <Info label="Exposure" value={instrument.exposure.display_name} />
        <Info label="Asset class" value={instrument.exposure.asset_class} />
        <Info
          label="Listing"
          value={
            preferredListing
              ? `${preferredListing.exchange_name} ${preferredListing.ticker} (${preferredListing.trading_currency})`
              : "No verified simulation listing"
          }
        />
        <Info
          label="History"
          value={
            canSimulate
              ? `${instrument.historical_series.data_provider} ${instrument.historical_series.provider_symbol}`
              : "Not available for simulation in this version"
          }
        />
        <Info
          label="Series type"
          value={instrument.historical_series.series_type.replaceAll("_", " ")}
        />
        <Info
          label="Price basis"
          value={instrument.historical_series.price_basis ?? "Not available"}
        />
        <Info
          label="Series verified"
          value={instrument.historical_series.verified_at ?? "Not currently verified"}
        />
        <Info
          label="Simulation"
          value={
            canSimulate
              ? "Simulation-compatible exact market series"
              : (instrument.historical_series.proxy_explanation ??
                "Browsable only; no exact supported market series is configured.")
          }
        />
      </dl>

      <div className="mt-4 rounded-md border border-amber-200 bg-amber-50 p-3 text-xs leading-5 text-amber-950">
        {BROKER_SAFE_COPY}
      </div>

      {instrument.official_product_url ? (
        <a
          className="mt-3 inline-flex text-sm font-medium text-teal-700 underline"
          href={instrument.official_product_url}
          rel="noopener noreferrer"
          target="_blank"
        >
          Official product source
        </a>
      ) : null}
    </article>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="text-xs font-semibold uppercase tracking-wide text-slate-500">
        {label}
      </dt>
      <dd className="mt-1 break-words text-slate-700">{value}</dd>
    </div>
  );
}
