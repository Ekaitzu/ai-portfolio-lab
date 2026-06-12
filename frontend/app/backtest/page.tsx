import { BacktestForm } from "@/components/forms/backtest-form";

export default function BacktestPage() {
  return (
    <div className="space-y-6">
      <section>
        <p className="text-sm font-medium uppercase tracking-[0.18em] text-teal-700">
          Historical simulation
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
          Run the first web-based portfolio simulation
        </h1>
        <p className="mt-3 max-w-3xl text-slate-600">
          This page calls the FastAPI backend and displays results from the
          existing Python backtesting engine. Demo data is artificial and clearly
          labeled when used.
        </p>
      </section>
      <BacktestForm />
    </div>
  );
}
