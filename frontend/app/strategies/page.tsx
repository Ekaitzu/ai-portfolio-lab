import { StrategyComparison } from "@/components/forms/strategy-comparison";

export default function StrategiesPage() {
  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
          Strategy Lab
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
          Compare educational strategy rules
        </h1>
        <p className="mt-3 max-w-3xl text-slate-600">
          Use the existing Python strategy engine to compare historical value
          curves, drawdowns, and metrics. These are educational simulations, not
          recommendations.
        </p>
      </section>
      <StrategyComparison />
    </div>
  );
}
