import type { ReactNode } from "react";

import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

type EmptyStateProps = {
  title: string;
  description: string;
  action?: ReactNode;
  className?: string;
};

export function EmptyState({
  title,
  description,
  action,
  className,
}: EmptyStateProps) {
  return (
    <Card className={cn("border-dashed", className)}>
      <CardContent className="flex min-h-64 flex-col items-start justify-center gap-4 p-8">
        <div className="space-y-2">
          <h2 className="text-lg font-semibold tracking-tight text-slate-950">
            {title}
          </h2>
          <p className="max-w-xl text-sm leading-6 text-slate-600">
            {description}
          </p>
        </div>
        {action}
      </CardContent>
    </Card>
  );
}
