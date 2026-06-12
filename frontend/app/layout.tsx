import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import "./globals.css";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/backtest", label: "Historical Simulation" },
  { href: "/risk", label: "Risk" },
  { href: "/strategies", label: "Strategies" },
  { href: "/methodology", label: "Methodology" },
];

export const metadata: Metadata = {
  title: "AI Portfolio Lab",
  description: "Educational portfolio laboratory web migration foundation.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="min-h-screen">
          <header className="border-b border-slate-200 bg-white/85 backdrop-blur">
            <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
              <Link href="/" className="font-semibold tracking-tight text-slate-950">
                AI Portfolio Lab
              </Link>
              <nav className="flex flex-wrap gap-3 text-sm text-slate-600">
                {navItems.map((item) => (
                  <Link
                    key={item.href}
                    href={item.href}
                    className="rounded-md px-2 py-1 transition hover:bg-slate-100 hover:text-slate-950"
                  >
                    {item.label}
                  </Link>
                ))}
              </nav>
            </div>
          </header>
          <main className="mx-auto max-w-7xl px-6 py-8">{children}</main>
        </div>
      </body>
    </html>
  );
}
