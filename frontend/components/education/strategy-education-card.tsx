import { EducationPopover } from "@/components/education/education-popover";
import { getStrategyEducation } from "@/lib/education/lookups";
import type { StrategyType } from "@/lib/types";

type StrategyEducationCardProps = {
  strategyType: StrategyType;
  selected: boolean;
};

export function StrategyEducationCard({
  strategyType,
  selected,
}: StrategyEducationCardProps) {
  const strategy = getStrategyEducation(strategyType);

  return (
    <div
      className={
        selected
          ? "rounded-lg border border-teal-200 bg-teal-50/60 p-3"
          : "rounded-lg border border-slate-200 bg-white p-3"
      }
    >
      <div className="space-y-1">
        <p className="text-sm font-semibold text-slate-950">{strategy.title}</p>
        <p className="text-sm leading-6 text-slate-600">
          {strategy.shortSummary}
        </p>
      </div>
      <EducationPopover
        title={strategy.title}
        summary={strategy.whatItDoes}
        triggerLabel="How this rule works"
        learnAnchor={strategy.learnAnchor}
        className="mt-3 bg-white"
      >
        <div className="grid gap-3">
          <div>
            <p className="font-medium text-slate-950">Steps</p>
            <ol className="mt-1 list-decimal space-y-1 pl-5">
              {strategy.howItWorks.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          </div>
          <div>
            <p className="font-medium text-slate-950">Fixed example</p>
            <ol className="mt-1 list-decimal space-y-1 pl-5">
              {strategy.stepByStepExample.map((step) => (
                <li key={step}>{step}</li>
              ))}
            </ol>
          </div>
          <dl className="grid gap-3">
            <div>
              <dt className="font-medium text-slate-950">
                Historical rationale
              </dt>
              <dd>{strategy.historicalRationale}</dd>
            </div>
            <div>
              <dt className="font-medium text-slate-950">Why it might help</dt>
              <dd>{strategy.whyItMightHelp}</dd>
            </div>
            <div>
              <dt className="font-medium text-slate-950">
                Situations where it may struggle
              </dt>
              <dd>{strategy.whenItMayStruggle}</dd>
            </div>
            <div>
              <dt className="font-medium text-slate-950">Main trade-off</dt>
              <dd>{strategy.mainTradeoff}</dd>
            </div>
            <div>
              <dt className="font-medium text-slate-950">Complexity</dt>
              <dd>{strategy.complexity}</dd>
            </div>
            <div>
              <dt className="font-medium text-slate-950">Trading frequency</dt>
              <dd>{strategy.typicalTradingFrequency}</dd>
            </div>
          </dl>
        </div>
      </EducationPopover>
    </div>
  );
}
