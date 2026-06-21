import type { Metadata } from "next";
import type { ReactNode } from "react";

import { AppNav } from "@/components/layout/app-nav";
import { WorkflowNav } from "@/components/layout/workflow-nav";
import { PortfolioProvider } from "@/components/providers/portfolio-provider";

import "./globals.css";

export const metadata: Metadata = {
  title: "AI Portfolio Lab",
  description: "Educational portfolio laboratory powered by FastAPI and Next.js.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <PortfolioProvider>
          <div className="min-h-screen">
            <AppNav />
            <main className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6 lg:py-10">
              <WorkflowNav />
              {children}
            </main>
            <footer className="border-t border-slate-200/80 bg-white/70">
              <div className="mx-auto flex max-w-7xl flex-col gap-2 px-4 py-6 text-xs text-slate-500 sm:px-6 md:flex-row md:items-center md:justify-between">
                <span>AI Portfolio Lab is an educational portfolio laboratory.</span>
                <span>Not financial advice. No trading or broker integration.</span>
              </div>
            </footer>
          </div>
        </PortfolioProvider>
      </body>
    </html>
  );
}
