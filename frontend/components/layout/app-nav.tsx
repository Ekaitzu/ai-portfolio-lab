"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { Badge } from "@/components/ui/badge";
import { APP_VERSION_LABEL } from "@/lib/app-metadata";
import { cn } from "@/lib/utils";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/portfolio-builder", label: "Guided Builder" },
  { href: "/backtest", label: "Build & Simulate" },
  { href: "/instruments", label: "Instruments" },
  { href: "/risk", label: "Understand Risk" },
  { href: "/strategies", label: "Compare Approaches" },
  { href: "/methodology", label: "Learn" },
];

export function AppNav() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 lg:flex-row lg:items-center lg:justify-between">
        <Link href="/" className="flex items-center gap-3">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-950 text-sm font-semibold text-white">
            AI
          </span>
          <span>
            <span className="block text-sm font-semibold tracking-tight text-slate-950">
              AI Portfolio Lab
            </span>
            <span className="block text-xs text-slate-500">
              Educational portfolio laboratory
            </span>
          </span>
          <Badge className="hidden border-teal-100 bg-teal-50 text-teal-800 sm:inline-flex">
            {APP_VERSION_LABEL}
          </Badge>
        </Link>

        <nav className="flex flex-wrap gap-1 text-sm text-slate-600">
          {navItems.map((item) => {
            const isActive =
              item.href === "/"
                ? pathname === item.href
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "rounded-md px-3 py-2 transition hover:bg-slate-100 hover:text-slate-950",
                  isActive &&
                    "bg-slate-950 text-white shadow-sm hover:bg-slate-950 hover:text-white",
                )}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>
    </header>
  );
}
