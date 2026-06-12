import { cn } from "@/lib/utils";

type AlertProps = {
  title: string;
  description: string;
  variant?: "default" | "warning";
};

export function Alert({ title, description, variant = "default" }: AlertProps) {
  return (
    <div
      className={cn(
        "rounded-lg border p-4 text-sm",
        variant === "warning"
          ? "border-amber-200 bg-amber-50 text-amber-900"
          : "border-slate-200 bg-white text-slate-700",
      )}
    >
      <div className="font-medium text-slate-950">{title}</div>
      <p className="mt-1 leading-6">{description}</p>
    </div>
  );
}
