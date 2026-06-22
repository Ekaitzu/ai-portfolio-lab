import type { LearnAnchor, LearnSection } from "./types";

export const LEARN_SECTIONS: LearnSection[] = [
  {
    anchor: "portfolio-basics",
    title: "Portfolio basics",
    summary:
      "Building blocks, allocations, comparison assets, and the difference between account value and investment performance.",
  },
  {
    anchor: "return-metrics",
    title: "Understanding returns",
    summary:
      "Plain-language explanations of annualized return, annual returns, and how cash flows are treated.",
  },
  {
    anchor: "risk-metrics",
    title: "Understanding risk",
    summary:
      "Drawdowns, volatility, correlation, concentration, and scenario analysis in historical simulations.",
  },
  {
    anchor: "strategy-rules",
    title: "Understanding strategy rules",
    summary:
      "Educational rules used by the Strategy Lab, including their rationale and trade-offs.",
  },
  {
    anchor: "simulation-assumptions",
    title: "Simulation assumptions",
    summary:
      "Close-price execution, fractional shares, real-data requirements, trading costs, and time-weighted returns.",
  },
  {
    anchor: "common-limitations",
    title: "Common limitations",
    summary:
      "Why historical simulations and deterministic scenarios do not predict future outcomes.",
  },
  {
    anchor: "glossary",
    title: "Glossary",
    summary:
      "Short definitions for common portfolio and risk terms used throughout the app.",
  },
];

export const LEARN_ANCHORS = LEARN_SECTIONS.map((section) => section.anchor);

export function getLearnHref(anchor: LearnAnchor): string {
  return `/methodology#${anchor}`;
}
