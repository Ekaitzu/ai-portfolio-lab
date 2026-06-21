import type { ReactNode } from "react";

import { getLearnHref } from "@/lib/education/anchors";
import type { LearnAnchor } from "@/lib/education/types";

type LearnMorePanelProps = {
  title: string;
  description: string;
  learnAnchor: LearnAnchor;
  children?: ReactNode;
};

export function LearnMorePanel({
  title,
  description,
  learnAnchor,
  children,
}: LearnMorePanelProps) {
  return (
    <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 text-sm leading-6 text-slate-600">
      <h3 className="font-semibold text-slate-950">{title}</h3>
      <p className="mt-1">{description}</p>
      {children ? <div className="mt-3">{children}</div> : null}
      <a
        className="mt-3 inline-flex font-medium text-teal-700 underline-offset-4 hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-600 focus-visible:ring-offset-2"
        href={getLearnHref(learnAnchor)}
      >
        Open related Learn section
      </a>
    </div>
  );
}
