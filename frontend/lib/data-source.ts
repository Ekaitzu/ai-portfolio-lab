import type { ActualDataSource, DataSourceMetadata, DataMode } from "@/lib/types";

const modeLabels: Record<DataMode, string> = {
  demo: "Demo data",
  live: "Live market data",
  cache: "Saved market data only",
};

const sourceLabels: Record<ActualDataSource, string> = {
  demo: "Demo",
  live: "Live",
  cache: "Cached",
};

export function formatRequestedMode(mode: DataMode): string {
  return modeLabels[mode] ?? "Unknown data mode";
}

export function formatActualSource(source: ActualDataSource): string {
  return sourceLabels[source] ?? "Unknown source";
}

export function formatDataSourceSummary(dataSource: DataSourceMetadata): string {
  if (dataSource.actual_source === "demo") {
    return "Artificial reproducible prices. No internet required.";
  }
  if (dataSource.actual_source === "cache") {
    return "Historical prices loaded from the local application cache.";
  }
  return "Historical prices requested from the external provider and cached locally.";
}

export function formatDataSourceRange(dataSource: DataSourceMetadata): string {
  const actualRange =
    dataSource.actual_start_date && dataSource.actual_end_date
      ? `${dataSource.actual_start_date} to ${dataSource.actual_end_date}`
      : "Unavailable";
  return `${actualRange}`;
}
