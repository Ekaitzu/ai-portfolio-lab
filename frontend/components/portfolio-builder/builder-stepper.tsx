import { cn } from "@/lib/utils";

export type BuilderStep = "select" | "weights" | "review";

export type BuilderStepDefinition = {
  id: BuilderStep;
  label: string;
  description: string;
};

type BuilderStepperProps = {
  steps: BuilderStepDefinition[];
  currentStep: BuilderStep;
  onStepChange: (step: BuilderStep) => void;
};

export function BuilderStepper({
  steps,
  currentStep,
  onStepChange,
}: BuilderStepperProps) {
  const currentIndex = steps.findIndex((step) => step.id === currentStep);

  return (
    <nav aria-label="Portfolio setup steps" className="grid gap-2 md:grid-cols-3">
      {steps.map((step, index) => {
        const isActive = step.id === currentStep;
        const isComplete = index < currentIndex;
        return (
          <button
            key={step.id}
            type="button"
            onClick={() => onStepChange(step.id)}
            className={cn(
              "min-w-0 rounded-lg border px-4 py-3 text-left transition focus:outline-none focus:ring-2 focus:ring-teal-600 focus:ring-offset-2",
              isActive
                ? "border-teal-300 bg-teal-50 text-teal-950"
                : "border-slate-200 bg-white text-slate-700 hover:border-slate-300",
            )}
            aria-current={isActive ? "step" : undefined}
          >
            <span
              className={cn(
                "inline-flex h-6 w-6 items-center justify-center rounded-full text-xs font-semibold",
                isActive || isComplete
                  ? "bg-teal-700 text-white"
                  : "bg-slate-100 text-slate-600",
              )}
            >
              {index + 1}
            </span>
            <span className="ml-2 text-sm font-semibold">{step.label}</span>
            <span className="mt-2 block break-words text-xs leading-5 text-slate-500">
              {step.description}
            </span>
          </button>
        );
      })}
    </nav>
  );
}
