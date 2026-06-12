import { StrategyComparison } from "@/components/forms/strategy-comparison";
import { PageHeader } from "@/components/layout/page-header";

export default function StrategiesPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Strategy Lab"
        title="Compare educational strategy rules with no recommendation language."
        description="Use the existing Python strategy engine to compare historical value curves, drawdowns, and metrics. Strategy rules are educational simulations, not predictions or instructions."
      />
      <StrategyComparison />
    </div>
  );
}
