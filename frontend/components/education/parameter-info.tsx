import { EducationPopover } from "@/components/education/education-popover";
import { getParameterEducation } from "@/lib/education/lookups";

type ParameterInfoProps = {
  parameterId: string;
};

export function ParameterInfo({ parameterId }: ParameterInfoProps) {
  const parameter = getParameterEducation(parameterId);

  return (
    <EducationPopover
      title={parameter.title}
      summary={parameter.explanation}
      learnAnchor={parameter.learnAnchor}
      triggerLabel="Setting help"
      className="mt-2 bg-white"
    >
      <div>
        <p className="font-medium text-slate-950">Trade-off</p>
        <p>{parameter.tradeoff}</p>
      </div>
    </EducationPopover>
  );
}
