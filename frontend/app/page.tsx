import Link from "next/link";

import { StatusBanner } from "@/components/feedback/status-banner";
import { PageHeader } from "@/components/layout/page-header";
import { SectionCard } from "@/components/layout/section-card";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { APP_VERSION_LABEL } from "@/lib/app-metadata";

const workflow = [
  {
    title: "1. Build & Simulate",
    body: "Choose plain-language assets, set weights, and run the portfolio simulation.",
    href: "/backtest",
  },
  {
    title: "2. Understand Risk",
    body: "Use the saved portfolio to review drawdowns, difficult periods, and scenarios.",
    href: "/risk",
  },
  {
    title: "3. Compare Approaches",
    body: "Compare educational rules without recommendation language.",
    href: "/strategies",
  },
  {
    title: "4. Learn",
    body: "Read the assumptions, limitations, and simplified methodology.",
    href: "/methodology",
  },
];

export default function HomePage() {
  return (
    <div className="space-y-8">
      <section className="grid gap-6 lg:grid-cols-[1.25fr_0.75fr] lg:items-start">
        <PageHeader
          eyebrow="Web product"
          badge={`Version ${APP_VERSION_LABEL.slice(1)}`}
          title="A guided portfolio laboratory for learning risk and trade-offs."
          description="Build one saved portfolio, run a simulation, understand risk, and compare educational approaches. The tested Python package remains the calculation source."
          actions={
            <>
              <Button asChild href="/backtest">
                Build & Simulate
              </Button>
              <Link
                href="/methodology"
                className="inline-flex h-10 items-center justify-center rounded-md border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm transition hover:bg-slate-50 hover:text-slate-950"
              >
                Learn Methodology
              </Link>
            </>
          }
        />
        <div className="space-y-3">
          <StatusBanner
            tone="warning"
            title="Educational use only"
            description="AI Portfolio Lab is not financial advice and does not provide recommendations, trading instructions, or performance promises."
          />
          <StatusBanner
            tone="info"
            title="Demo data by default"
            description="The web flows start with deterministic artificial prices so the product can run offline. Live data remains an explicit choice."
          />
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {workflow.map((item) => (
          <Card key={item.title} className="transition hover:-translate-y-0.5 hover:shadow-md">
            <CardHeader>
              <CardTitle>{item.title}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <p className="text-sm leading-6 text-slate-600">{item.body}</p>
              <Link
                href={item.href}
                className="text-sm font-medium text-teal-700 hover:text-teal-900"
              >
                Open page
              </Link>
            </CardContent>
          </Card>
        ))}
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <SectionCard
          title="Primary experience"
          description="One guided web flow is the main product surface."
          contentClassName="text-sm leading-6 text-slate-600"
        >
          Run the FastAPI backend and Next.js frontend together for the {APP_VERSION_LABEL}
          product experience.
        </SectionCard>
        <SectionCard
          title="Tested engines"
          description="Calculations stay in Python package modules."
          contentClassName="text-sm leading-6 text-slate-600"
        >
          Data, backtesting, risk, and strategy logic remain outside the web UI.
        </SectionCard>
        <SectionCard
          title="Legacy Streamlit"
          description="Still available, now documented as legacy."
          contentClassName="text-sm leading-6 text-slate-600"
        >
          Streamlit remains runnable during migration cleanup and is not removed
          in this release.
        </SectionCard>
      </section>
    </div>
  );
}
