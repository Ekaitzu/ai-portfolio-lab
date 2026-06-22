import type { ActualDataSource, DataSourceMetadata, DataMode } from "@/lib/types";

const modeLabels: Record<DataMode, string> = {
  auto: "Auto real market data",
  live: "Live market data",
  cache_only: "Saved market data only",
};

const sourceLabels: Record<ActualDataSource, string> = {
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
  if (dataSource.actual_source === "cache") {
    return "Validated real historical prices loaded from the local application cache.";
  }
  return "Validated real historical prices requested from the third-party provider and cached locally.";
}

export function formatDataSourceRange(dataSource: DataSourceMetadata): string {
  const actualRange =
    dataSource.actual_start_date && dataSource.actual_end_date
      ? `${dataSource.actual_start_date} to ${dataSource.actual_end_date}`
      : "Unavailable";
  return `${actualRange}`;
}

export function formatEffectiveDataSourceRange(
  dataSource: DataSourceMetadata,
): string {
  if (dataSource.effective_start_date && dataSource.effective_end_date) {
    return `${dataSource.effective_start_date} to ${dataSource.effective_end_date}`;
  }
  return "Unavailable";
}
