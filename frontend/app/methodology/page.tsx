import type { ReactNode } from "react";

import {
  ConcentrationDiagram,
  DrawdownDiagram,
  MomentumDiagram,
  RebalancingDiagram,
  VolatilityDiagram,
} from "@/components/education/mini-diagrams";
import { StatusBanner } from "@/components/feedback/status-banner";
import { PageHeader } from "@/components/layout/page-header";
import { SectionCard } from "@/components/layout/section-card";
import { LEARN_SECTIONS } from "@/lib/education/anchors";
import { GLOSSARY } from "@/lib/education/glossary";
import { METRIC_EDUCATION } from "@/lib/education/metrics";
import { PARAMETER_EDUCATION } from "@/lib/education/parameters";
import { STRATEGY_EDUCATION } from "@/lib/education/strategies";

export default function MethodologyPage() {
  const returnMetrics = METRIC_EDUCATION.filter((metric) =>
    ["final_value", "cagr", "annual_returns"].includes(metric.id),
  );
  const riskMetrics = METRIC_EDUCATION.filter((metric) =>
    [
      "annualized_volatility",
      "max_drawdown",
      "sharpe_ratio",
      "sortino_ratio",
      "calmar_ratio",
      "rolling_volatility",
      "rolling_correlation",
      "concentration",
      "stress_test_impact",
    ].includes(metric.id),
  );

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Learn"
        title="Plain-language guide to portfolio simulations."
        description="Use this hub to understand the metrics, risk views, strategy rules, assumptions, and limitations used throughout AI Portfolio Lab."
      />
      <StatusBanner
        tone="warning"
        title="Not financial advice"
        description="Outputs are educational historical simulations and scenario views. The app does not provide personal advice, trading instructions, or performance promises."
      />

      <SectionCard
        title="Learn sections"
        description="Each contextual explanation in the app links back to one of these stable sections."
      >
        <nav className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3" aria-label="Learn sections">
          {LEARN_SECTIONS.map((section) => (
            <a
              key={section.anchor}
              className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm font-medium text-slate-950 hover:border-teal-300 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-600 focus-visible:ring-offset-2"
              href={`#${section.anchor}`}
            >
              {section.title}
              <span className="mt-1 block font-normal leading-5 text-slate-500">
                {section.summary}
              </span>
            </a>
          ))}
        </nav>
      </SectionCard>

      <SectionCard
        title="Portfolio basics"
        description="What the app means by assets, allocations, comparison assets, and account value."
      >
        <div id="portfolio-basics" className="scroll-mt-24 space-y-4">
          <p className="text-sm leading-6 text-slate-600">
            A portfolio is a set of assets with chosen weights. Final account value
            can include starting capital, additions, withdrawals, investment gains
            or losses, and simulated trading costs. It is useful in money terms,
            but it is not a pure performance measure when cash flows are present.
          </p>
          <div className="grid gap-4 lg:grid-cols-2">
            <RebalancingDiagram />
            <ConcentrationDiagram />
          </div>
        </div>
      </SectionCard>

      <SectionCard
        title="Understanding returns"
        description="Return metrics summarize time-weighted investment performance."
      >
        <div id="return-metrics" className="scroll-mt-24 grid gap-3">
          {returnMetrics.map((metric) => (
            <EducationSummary key={metric.id} title={metric.title}>
              {metric.shortExplanation} {metric.limitation}
            </EducationSummary>
          ))}
        </div>
      </SectionCard>

      <SectionCard
        title="Understanding risk"
        description="Risk views describe historical swings, relationships, and simple scenarios."
      >
        <div id="risk-metrics" className="scroll-mt-24 space-y-4">
          <div className="grid gap-4 lg:grid-cols-2">
            <DrawdownDiagram />
            <VolatilityDiagram />
          </div>
          <div className="grid gap-3">
            {riskMetrics.map((metric) => (
              <EducationSummary key={metric.id} title={metric.title}>
                {metric.shortExplanation} {metric.limitation}
              </EducationSummary>
            ))}
          </div>
        </div>
      </SectionCard>

      <SectionCard
        title="Understanding strategy rules"
        description="Strategy Lab rules are educational simulations, not forecasts."
      >
        <div id="strategy-rules" className="scroll-mt-24 space-y-4">
          <MomentumDiagram />
          <div className="grid gap-3 md:grid-cols-2">
            {STRATEGY_EDUCATION.map((strategy) => (
              <EducationSummary key={strategy.strategyType} title={strategy.title}>
                {strategy.shortSummary} Main trade-off: {strategy.mainTradeoff}
              </EducationSummary>
            ))}
          </div>
          <div className="grid gap-3 md:grid-cols-2">
            {PARAMETER_EDUCATION.map((parameter) => (
              <EducationSummary key={parameter.id} title={parameter.title}>
                {parameter.explanation} Trade-off: {parameter.tradeoff}
              </EducationSummary>
            ))}
          </div>
        </div>
      </SectionCard>

      <SectionCard
        title="Simulation assumptions"
        description="Core assumptions shared by the web app and backend."
      >
        <div id="simulation-assumptions" className="scroll-mt-24">
          <ul className="list-disc space-y-2 pl-5 text-sm leading-6 text-slate-600">
            <li>
              Production simulations require validated real market observations
              from the configured third-party provider or a verified local cache.
            </li>
            <li>
              Auto mode uses validated cache entries when they exactly match the
              request, otherwise it requests missing real observations from the
              provider.
            </li>
            <li>
              Requested calendar dates and effective market-observation dates
              are shown separately, so weekend and holiday boundaries are not
              confused with genuine missing history.
            </li>
            <li>
              Forward filling is used only as a portfolio-alignment operation
              after the first real observation; it is not represented as an
              actual market observation.
            </li>
            <li>Portfolio simulations use close-price execution and fractional shares.</li>
            <li>
              Contributions and withdrawals are external cash flows and are excluded
              from time-weighted investment returns.
            </li>
            <li>
              Transaction costs are simulated as a simple percentage of trade value.
            </li>
          </ul>
        </div>
      </SectionCard>

      <SectionCard
        title="Common limitations"
        description="Important boundaries to keep in mind while learning from simulations."
      >
        <div id="common-limitations" className="scroll-mt-24">
          <ul className="list-disc space-y-2 pl-5 text-sm leading-6 text-slate-600">
            <li>Historical simulations do not predict future performance.</li>
            <li>Stress tests are deterministic scenarios, not probability estimates.</li>
            <li>The app does not model taxes, spreads, broker execution, or liquidity.</li>
            <li>Strategy rules use prior data, but they can still lag or whipsaw.</li>
            <li>The legacy Streamlit app remains available during migration cleanup.</li>
          </ul>
        </div>
      </SectionCard>

      <SectionCard title="Glossary" description="Plain-language definitions.">
        <div
          id="glossary"
          className="scroll-mt-24 grid gap-3 md:grid-cols-2 xl:grid-cols-3"
        >
          {GLOSSARY.map((entry) => (
            <article
              key={entry.key}
              id={`glossary-${entry.key}`}
              className="scroll-mt-24 rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm"
            >
              <h3 className="font-semibold text-slate-950">{entry.term}</h3>
              <p className="mt-1 leading-6 text-slate-600">{entry.definition}</p>
              {entry.example ? (
                <p className="mt-2 text-xs leading-5 text-slate-500">
                  Example: {entry.example}
                </p>
              ) : null}
            </article>
          ))}
        </div>
      </SectionCard>
    </div>
  );
}

function EducationSummary({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <article className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm">
      <h3 className="font-semibold text-slate-950">{title}</h3>
      <p className="mt-1 leading-6 text-slate-600">{children}</p>
    </article>
  );
}
