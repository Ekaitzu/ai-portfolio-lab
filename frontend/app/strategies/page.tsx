import { StrategyComparison } from "@/components/forms/strategy-comparison";
import { PageHeader } from "@/components/layout/page-header";

export default function StrategiesPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Compare Approaches"
        title="Compare educational approaches for the saved portfolio."
        description="Use the existing Python strategy engine to compare historical value curves, drawdowns, and metrics. These are educational simulations, not predictions or instructions."
      />
      <StrategyComparison />
    </div>
  );
}
