import { RiskDashboard } from "@/components/forms/risk-dashboard";

export default function RiskPage() {
  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
          Risk dashboard
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
          Explore portfolio risk beyond headline returns
        </h1>
        <p className="mt-3 max-w-3xl text-slate-600">
          Review drawdowns, difficult periods, rolling risk, stress scenarios,
          and approximate exposure using the existing Python risk engine.
        </p>
      </section>
      <RiskDashboard />
    </div>
  );
}
