import type {
  AssetsResponse,
  BacktestRequest,
  BacktestResponse,
  ApiErrorCode,
  ApiErrorResponse,
  DataReadinessRequest,
  DataReadinessResponse,
  InstrumentInfo,
  InstrumentsResponse,
  PortfolioBuilderRequest,
  PortfolioBuilderResponse,
  RiskRequest,
  RiskResponse,
  StrategyComparisonRequest,
  StrategyComparisonResponse,
} from "@/lib/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api";

const RECOVERABLE_DATA_SOURCE_ERROR_CODES = new Set<ApiErrorCode>([
  "CACHE_MISS",
  "CACHE_CORRUPT",
  "PROVIDER_UNAVAILABLE",
  "PROVIDER_DATA_UNUSABLE",
  "HISTORICAL_COVERAGE_UNAVAILABLE",
  "START_COVERAGE_UNAVAILABLE",
  "END_COVERAGE_UNAVAILABLE",
  "NO_COMMON_EFFECTIVE_RANGE",
  "INSUFFICIENT_OBSERVATIONS",
  "PROVIDER_TIMEOUT",
  "PROVIDER_RATE_LIMIT",
  "PROVIDER_TEMPORARY_FAILURE",
  "INVALID_EXACT_SERIES",
  "CACHE_METADATA_MISMATCH",
  "UNSUPPORTED_CALENDAR_MAPPING",
]);

export class ApiClientError extends Error {
  status: number;
  code: ApiErrorCode;

  constructor({
    status,
    code,
    message,
  }: {
    status: number;
    code: ApiErrorCode;
    message: string;
  }) {
    super(message);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
  }
}

export function isRecoverableDataSourceError(error: unknown): boolean {
  return (
    error instanceof ApiClientError &&
    RECOVERABLE_DATA_SOURCE_ERROR_CODES.has(error.code)
  );
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });
  if (!response.ok) {
    throw await readApiError(response);
  }
  return (await response.json()) as T;
}

async function readApiError(response: Response): Promise<ApiClientError> {
  try {
    const payload = (await response.json()) as ApiErrorResponse;
    if (typeof payload.detail === "string") {
      return new ApiClientError({
        status: response.status,
        code: "UNKNOWN_ERROR",
        message: payload.detail,
      });
    }
    if (
      typeof payload.detail === "object" &&
      payload.detail !== null &&
      !Array.isArray(payload.detail)
    ) {
      const code = readApiErrorCode(payload.detail.code);
      const message =
        typeof payload.detail.message === "string"
          ? payload.detail.message
          : `API request failed with status ${response.status}`;
      return new ApiClientError({ status: response.status, code, message });
    }
    if (Array.isArray(payload.detail)) {
      const message = payload.detail
        .map((item) => {
          if (
            typeof item === "object" &&
            item !== null &&
            "msg" in item &&
            typeof item.msg === "string"
          ) {
            return item.msg;
          }
          return "Validation error";
        })
        .join("; ");
      return new ApiClientError({
        status: response.status,
        code: "VALIDATION_ERROR",
        message,
      });
    }
  } catch {
    return new ApiClientError({
      status: response.status,
      code: "UNKNOWN_ERROR",
      message: `API request failed with status ${response.status}`,
    });
  }
  return new ApiClientError({
    status: response.status,
    code: "UNKNOWN_ERROR",
    message: `API request failed with status ${response.status}`,
  });
}

function readApiErrorCode(value: unknown): ApiErrorCode {
  if (
    value === "BAD_REQUEST" ||
    value === "CACHE_MISS" ||
    value === "CACHE_CORRUPT" ||
    value === "PROVIDER_UNAVAILABLE" ||
    value === "PROVIDER_DATA_UNUSABLE" ||
    value === "HISTORICAL_COVERAGE_UNAVAILABLE" ||
    value === "START_COVERAGE_UNAVAILABLE" ||
    value === "END_COVERAGE_UNAVAILABLE" ||
    value === "NO_COMMON_EFFECTIVE_RANGE" ||
    value === "INSUFFICIENT_OBSERVATIONS" ||
    value === "PROVIDER_TIMEOUT" ||
    value === "PROVIDER_RATE_LIMIT" ||
    value === "PROVIDER_TEMPORARY_FAILURE" ||
    value === "INVALID_EXACT_SERIES" ||
    value === "CACHE_METADATA_MISMATCH" ||
    value === "UNSUPPORTED_CALENDAR_MAPPING" ||
    value === "UNKNOWN_INSTRUMENT" ||
    value === "INSTRUMENT_HISTORY_UNAVAILABLE" ||
    value === "MIXED_IDENTIFIER_MODES" ||
    value === "INVALID_INSTRUMENT_WEIGHTS" ||
    value === "INVALID_AUXILIARY_INSTRUMENT" ||
    value === "INCOMPLETE_QUESTIONNAIRE" ||
    value === "INVALID_ANSWER_COMBINATION" ||
    value === "NO_ELIGIBLE_INSTRUMENT_FOR_EXPOSURE" ||
    value === "INVALID_GENERATED_ALLOCATION" ||
    value === "INCOMPATIBLE_CATALOG_VERSION"
  ) {
    return value;
  }
  return "UNKNOWN_ERROR";
}

export function getAssets(): Promise<AssetsResponse> {
  return requestJson<AssetsResponse>("/assets");
}

export function getInstruments(params?: URLSearchParams): Promise<InstrumentsResponse> {
  const query = params && params.toString() ? `?${params.toString()}` : "";
  return requestJson<InstrumentsResponse>(`/instruments${query}`);
}

export function getInstrument(instrumentId: string): Promise<InstrumentInfo> {
  return requestJson<InstrumentInfo>(
    `/instruments/${encodeURIComponent(instrumentId)}`,
  );
}

export function runBacktest(request: BacktestRequest): Promise<BacktestResponse> {
  return requestJson<BacktestResponse>("/backtest", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export function checkDataReadiness(
  request: DataReadinessRequest,
): Promise<DataReadinessResponse> {
  return requestJson<DataReadinessResponse>("/data/readiness", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export function runRiskAnalysis(request: RiskRequest): Promise<RiskResponse> {
  return requestJson<RiskResponse>("/risk", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export function compareStrategies(
  request: StrategyComparisonRequest,
): Promise<StrategyComparisonResponse> {
  return requestJson<StrategyComparisonResponse>("/strategies/compare", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export function buildEducationalPortfolio(
  request: PortfolioBuilderRequest,
): Promise<PortfolioBuilderResponse> {
  return requestJson<PortfolioBuilderResponse>("/portfolio-builder/build", {
    method: "POST",
    body: JSON.stringify(request),
  });
}
