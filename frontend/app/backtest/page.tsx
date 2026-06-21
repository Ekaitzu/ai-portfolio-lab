import { BacktestForm } from "@/components/forms/backtest-form";
import { PageHeader } from "@/components/layout/page-header";

export default function BacktestPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Build & Simulate"
        title="Configure, run, and review one saved portfolio."
        description="Choose assets by friendly names, set weights and basic assumptions, then run the portfolio simulation. Advanced settings remain available when needed."
      />
      <BacktestForm />
    </div>
  );
}
