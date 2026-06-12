"use client";

import { useState } from "react";

import { MetricCard } from "@/components/cards/metric-card";
import { PortfolioValueChart } from "@/components/charts/portfolio-value-chart";
import { PortfolioSettingsPanel } from "@/components/forms/portfolio-settings-panel";
import { usePortfolioSettings } from "@/components/forms/use-portfolio-settings";
import { Alert } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { runBacktest } from "@/lib/api";
import { formatCurrency, formatPercent } from "@/lib/format";
import type { BacktestResponse } from "@/lib/types";

export function BacktestForm() {
  const settings = usePortfolioSettings();
  const [result, setResult] = useState<BacktestResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(): Promise<void> {
    setError(null);
    setResult(null);
    const { request, error: requestError } = settings.buildRequest();
    if (requestError !== null || request === null) {
      setError(requestError ?? "Portfolio settings are incomplete.");
      return;
    }

    setIsLoading(true);
    try {
      setResult(await runBacktest(request));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Simulation failed.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="space-y-4">
        <PortfolioSettingsPanel settings={settings} />
        {error ? (
          <Alert title="Simulation could not run" description={error} />
        ) : null}
        <Button type="button" onClick={handleSubmit} disabled={isLoading}>
          {isLoading ? "Running..." : "Run Historical Simulation"}
        </Button>
      </section>

      <section className="space-y-4">
        {result ? (
          <>
            {result.used_demo_data ? (
              <Alert
                title="Demo result"
                variant="warning"
                description="This output used artificial prices, not real market history."
              />
            ) : null}
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <MetricCard
                label="Final value"
                value={formatCurrency(
                  result.portfolio_values[result.portfolio_values.length - 1].value,
                )}
                caption="Ending account value"
              />
              <MetricCard
                label="CAGR"
                value={formatPercent(result.metrics.cagr)}
                caption="Existing portfolio metric"
              />
              <MetricCard
                label="Max drawdown"
                value={formatPercent(result.metrics.max_drawdown)}
                caption="Time-weighted returns"
              />
              <MetricCard
                label="Sharpe ratio"
                value={result.metrics.sharpe_ratio.toFixed(2)}
                caption="Simple-return estimate"
              />
            </div>
            <Card>
              <CardHeader>
                <CardTitle>Portfolio value</CardTitle>
              </CardHeader>
              <CardContent>
                <PortfolioValueChart data={result.portfolio_values} />
              </CardContent>
            </Card>
          </>
        ) : (
          <Card>
            <CardHeader>
              <CardTitle>Ready when you are</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-sm leading-6 text-slate-600">
                Run a historical simulation to see portfolio value and key
                metrics from the FastAPI backend.
              </p>
            </CardContent>
          </Card>
        )}
      </section>
    </div>
  );
}
