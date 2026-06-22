import type { DataReadinessRecord, DataReadinessResponse } from "@/lib/types";

export function formatReadinessStatus(status: string): string {
  const labels: Record<string, string> = {
    ready_cached: "Ready - verified saved data",
    ready_fetched: "Ready - fetched from provider",
    fetch_required: "Historical data will be downloaded",
    provider_unavailable: "Provider temporarily unavailable",
    insufficient_coverage: "History does not cover the request",
    invalid_series: "Exact series could not be validated",
    unsupported_instrument: "Instrument is not supported for simulation",
    cache_only_miss: "Saved data does not cover this range",
    cache_rejected: "Saved data could not be verified",
  };
  return labels[status] ?? "Data status unavailable";
}

export function readinessTone(status: string): "success" | "warning" | "error" | "info" {
  if (status === "ready_cached" || status === "ready_fetched") {
    return "success";
  }
  if (status === "fetch_required") {
    return "warning";
  }
  if (status === "provider_unavailable" || status === "cache_only_miss") {
    return "warning";
  }
  return "error";
}

export function readinessSummary(response: DataReadinessResponse): string {
  if (response.ready) {
    const range =
      response.effective_start_date && response.effective_end_date
        ? ` Effective simulation range: ${response.effective_start_date} to ${response.effective_end_date}.`
        : "";
    return `Real historical data is ready.${range}`;
  }
  const limiting = response.limiting_instrument_id
    ? ` Limiting instrument: ${response.limiting_instrument_id}.`
    : "";
  return `Real historical data is not ready yet.${limiting}`;
}

export function recordRange(record: DataReadinessRecord): string {
  if (record.effective_start_date && record.effective_end_date) {
    return `${record.effective_start_date} to ${record.effective_end_date}`;
  }
  if (record.available_start_date && record.available_end_date) {
    return `${record.available_start_date} to ${record.available_end_date}`;
  }
  return "Unavailable";
}
