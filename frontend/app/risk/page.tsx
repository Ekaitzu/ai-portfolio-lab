import { RiskDashboard } from "@/components/forms/risk-dashboard";
import { PageHeader } from "@/components/layout/page-header";

export default function RiskPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Risk dashboard"
        title="Explore risk beyond headline return metrics."
        description="Review drawdowns, difficult periods, rolling risk, scenario analysis, and approximate exposure using the existing Python risk engine."
      />
      <RiskDashboard />
    </div>
  );
}
