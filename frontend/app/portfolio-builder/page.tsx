import { PageHeader } from "@/components/layout/page-header";
import { ProfileBuilderFlow } from "@/components/profile-builder/profile-builder-flow";

export default function PortfolioBuilderPage() {
  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Guided Builder"
        title="Create an educational portfolio model from your answers."
        description="Answer a concise questionnaire, review the rule-based result, edit it, and apply it only when you are ready. This is not financial advice or a suitability assessment."
      />
      <ProfileBuilderFlow />
    </div>
  );
}
