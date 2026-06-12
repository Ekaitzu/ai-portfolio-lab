import type {
  AssetsResponse,
  BacktestRequest,
  BacktestResponse,
  RiskRequest,
  RiskResponse,
  StrategyComparisonRequest,
  StrategyComparisonResponse,
} from "@/lib/types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000/api";

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...init?.headers,
    },
  });
  if (!response.ok) {
    const message = await readErrorMessage(response);
    throw new Error(message);
  }
  return (await response.json()) as T;
}

async function readErrorMessage(response: Response): Promise<string> {
  try {
    const payload = (await response.json()) as { detail?: unknown };
    if (typeof payload.detail === "string") {
      return payload.detail;
    }
    if (Array.isArray(payload.detail)) {
      return payload.detail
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
    }
  } catch {
    return `API request failed with status ${response.status}`;
  }
  return `API request failed with status ${response.status}`;
}

export function getAssets(): Promise<AssetsResponse> {
  return requestJson<AssetsResponse>("/assets");
}

export function runBacktest(request: BacktestRequest): Promise<BacktestResponse> {
  return requestJson<BacktestResponse>("/backtest", {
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
