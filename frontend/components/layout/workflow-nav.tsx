"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { cn } from "@/lib/utils";

const workflowSteps = [
  { href: "/backtest", label: "Build & Simulate", step: "1" },
  { href: "/risk", label: "Understand Risk", step: "2" },
  { href: "/strategies", label: "Compare Approaches", step: "3" },
  { href: "/methodology", label: "Learn", step: "4" },
];

export function WorkflowNav() {
  const pathname = usePathname();

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-2 shadow-sm">
      <ol className="grid gap-2 text-sm sm:grid-cols-2 lg:grid-cols-4">
        {workflowSteps.map((step) => {
          const isActive = pathname.startsWith(step.href);
          return (
            <li key={step.href}>
              <Link
                href={step.href}
                className={cn(
                  "flex items-center gap-3 rounded-md px-3 py-2 text-slate-600 transition hover:bg-slate-50 hover:text-slate-950",
                  isActive && "bg-teal-50 text-teal-900",
                )}
              >
                <span
                  className={cn(
                    "flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-slate-200 bg-white text-xs font-semibold",
                    isActive && "border-teal-200 bg-teal-700 text-white",
                  )}
                >
                  {step.step}
                </span>
                {step.label}
              </Link>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
