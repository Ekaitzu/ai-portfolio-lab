import { RiskDashboard } from "@/components/forms/risk-dashboard";
import { PageHeader } from "@/components/layout/page-header";

export default function RiskPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Understand Risk"
        title="Review risk for the saved portfolio."
        description="Use the portfolio built on the simulation page to review drawdowns, difficult periods, scenario analysis, and approximate exposure."
      />
      <RiskDashboard />
    </div>
  );
}
