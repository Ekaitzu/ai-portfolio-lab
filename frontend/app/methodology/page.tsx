import { StatusBanner } from "@/components/feedback/status-banner";
import { PageHeader } from "@/components/layout/page-header";
import { SectionCard } from "@/components/layout/section-card";

const methodologySections = [
  {
    title: "Architecture",
    description:
      "Next.js handles presentation. FastAPI validates requests and serializes results. The Python package owns data, backtesting, risk, and strategy logic.",
  },
  {
    title: "Data behavior",
    description:
      "Demo mode uses deterministic artificial prices by default. Live/cached market data remains an explicit user choice and is not required for the standard web flow.",
  },
  {
    title: "Simulation model",
    description:
      "Historical simulations use the existing close-price, fractional-share model. External contributions and withdrawals are excluded from time-weighted returns.",
  },
  {
    title: "Risk and strategy analysis",
    description:
      "Risk views use time-weighted returns. Strategy comparisons reuse tested no-lookahead schedules and are educational rules, not forecasts.",
  },
  {
    title: "Legacy Streamlit",
    description:
      "The Streamlit app remains available during migration cleanup, but the primary v1.0 product surface is the FastAPI + Next.js web app.",
  },
];

export default function MethodologyPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Methodology"
        title="Assumptions, boundaries, and migration status."
        description="AI Portfolio Lab is an educational product for historical simulation, risk review, and strategy comparison. It is not a financial advisory product."
      />
      <StatusBanner
        tone="warning"
        title="Not financial advice"
        description="Outputs are educational historical simulations. The app does not provide recommendations, trading instructions, or performance promises."
      />
      <section className="grid gap-4 md:grid-cols-2">
        {methodologySections.map((section) => (
          <SectionCard
            key={section.title}
            title={section.title}
            contentClassName="text-sm leading-6 text-slate-600"
          >
            {section.description}
          </SectionCard>
        ))}
      </section>
    </div>
  );
}
