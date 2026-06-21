import { EducationPopover } from "@/components/education/education-popover";
import { getMetricEducation } from "@/lib/education/lookups";

type MetricInfoProps = {
  metricId: string;
  compact?: boolean;
};

export function MetricInfo({ metricId, compact = false }: MetricInfoProps) {
  const metric = getMetricEducation(metricId);

  return (
    <EducationPopover
      title={metric.title}
      summary={metric.shortExplanation}
      learnAnchor={metric.learnAnchor}
      triggerLabel={compact ? "Meaning" : "What does this mean?"}
      className={compact ? "mt-3" : undefined}
    >
      <dl className="grid gap-3">
        <div>
          <dt className="font-medium text-slate-950">What it measures</dt>
          <dd>{metric.measures}</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-950">How to interpret it</dt>
          <dd>{metric.interpretation}</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-950">Why it is useful</dt>
          <dd>{metric.whyItMatters}</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-950">Important limitation</dt>
          <dd>{metric.limitation}</dd>
        </div>
        {metric.example ? (
          <div>
            <dt className="font-medium text-slate-950">Fixed example</dt>
            <dd>{metric.example}</dd>
          </div>
        ) : null}
      </dl>
    </EducationPopover>
  );
}
