import type { InstrumentInfo } from "@/lib/types";

export const BROKER_SAFE_COPY =
  "Search at your broker using this ISIN. Availability, minimum investment, and fees vary by broker and country.";

export type InstrumentFilterOptions = {
  query?: string;
  assetClass?: string;
  simulationOnly?: boolean;
};

export function filterInstruments(
  instruments: InstrumentInfo[],
  options: InstrumentFilterOptions,
): InstrumentInfo[] {
  const query = options.query?.trim().toLowerCase() ?? "";
  const assetClass = options.assetClass ?? "all";
  return instruments.filter((instrument) => {
    return (
      (query === "" || instrumentSearchText(instrument).includes(query)) &&
      (assetClass === "all" || instrument.exposure.asset_class === assetClass) &&
      (!options.simulationOnly || instrument.available_for_portfolio)
    );
  });
}

export function instrumentSearchText(instrument: InstrumentInfo): string {
  return [
    instrument.id,
    instrument.legal_name,
    instrument.short_name,
    instrument.isin ?? "",
    instrument.exposure.display_name,
    ...instrument.listings.map((listing) => listing.ticker),
    ...instrument.listings.map((listing) => listing.data_provider_symbol),
  ]
    .join(" ")
    .toLowerCase();
}

export function historyBadgeLabel(instrument: InstrumentInfo): string {
  return instrument.historical_series.available_for_simulation
    ? "Exact history available"
    : "Reference only";
}

export function isSimulationDisabled(instrument: InstrumentInfo): boolean {
  return !instrument.historical_series.available_for_simulation;
}
