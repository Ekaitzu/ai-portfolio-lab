"use client";

import type { KeyboardEvent, ReactNode } from "react";

import { getLearnHref } from "@/lib/education/anchors";
import type { LearnAnchor } from "@/lib/education/types";
import { cn } from "@/lib/utils";

type EducationPopoverProps = {
  title: string;
  summary: string;
  children: ReactNode;
  learnAnchor?: LearnAnchor;
  triggerLabel?: string;
  className?: string;
};

function handleSummaryKeyDown(event: KeyboardEvent<HTMLElement>): void {
  if (event.key !== "Enter") {
    return;
  }

  const details = event.currentTarget.closest("details");
  if (!details) {
    return;
  }

  event.preventDefault();
  details.open = !details.open;
}

export function EducationPopover({
  title,
  summary,
  children,
  learnAnchor,
  triggerLabel = "What does this mean?",
  className,
}: EducationPopoverProps) {
  return (
    <details
      className={cn(
        "group rounded-lg border border-slate-200 bg-slate-50 p-3 text-sm",
        className,
      )}
    >
      <summary
        aria-label={`${triggerLabel}: ${title}`}
        className="cursor-pointer list-none font-medium text-slate-950 outline-none focus-visible:ring-2 focus-visible:ring-teal-600 focus-visible:ring-offset-2"
        onKeyDown={handleSummaryKeyDown}
      >
        <span className="inline-flex items-center gap-2">
          <span>{triggerLabel}</span>
          <span
            aria-hidden="true"
            className="text-slate-400 transition group-open:rotate-45"
          >
            +
          </span>
        </span>
      </summary>
      <div className="mt-3 space-y-3 leading-6 text-slate-600">
        <div>
          <p className="font-semibold text-slate-950">{title}</p>
          <p>{summary}</p>
        </div>
        {children}
        {learnAnchor ? (
          <a
            className="inline-flex text-sm font-medium text-teal-700 underline-offset-4 hover:underline focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-teal-600 focus-visible:ring-offset-2"
            href={getLearnHref(learnAnchor)}
          >
            Learn more
          </a>
        ) : null}
      </div>
    </details>
  );
}
