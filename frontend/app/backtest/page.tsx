import { BacktestForm } from "@/components/forms/backtest-form";
import { PageHeader } from "@/components/layout/page-header";

export default function BacktestPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Historical simulation"
        title="Run a portfolio simulation through the web product."
        description="Configure assets, dates, cash flows, benchmark, and transaction-cost assumptions. The page calls the FastAPI backend, which delegates to the existing Python backtesting engine."
      />
      <BacktestForm />
    </div>
  );
}
