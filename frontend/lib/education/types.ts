import type { StrategyType } from "../types";

export type LearnAnchor =
  | "portfolio-basics"
  | "return-metrics"
  | "risk-metrics"
  | "strategy-rules"
  | "simulation-assumptions"
  | "common-limitations"
  | "glossary";

export type MetricEducation = {
  id: string;
  title: string;
  shortExplanation: string;
  measures: string;
  interpretation: string;
  whyItMatters: string;
  limitation: string;
  example?: string;
  relatedGlossaryKeys: string[];
  learnAnchor: LearnAnchor;
};

export type StrategyEducation = {
  strategyType: StrategyType;
  title: string;
  shortSummary: string;
  whatItDoes: string;
  howItWorks: string[];
  stepByStepExample: string[];
  historicalRationale: string;
  whyItMightHelp: string;
  whenItMayStruggle: string;
  mainTradeoff: string;
  complexity: "Low" | "Medium" | "Higher";
  typicalTradingFrequency: string;
  parameterIds: string[];
  relatedGlossaryKeys: string[];
  learnAnchor: LearnAnchor;
};

export type ParameterEducation = {
  id: string;
  title: string;
  explanation: string;
  tradeoff: string;
  relatedGlossaryKeys: string[];
  learnAnchor: LearnAnchor;
};

export type GlossaryEntry = {
  key: string;
  term: string;
  definition: string;
  example?: string;
  relatedKeys: string[];
};

export type LearnSection = {
  anchor: LearnAnchor;
  title: string;
  summary: string;
};
