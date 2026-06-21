import { LEARN_SECTIONS } from "./anchors";
import { GLOSSARY } from "./glossary";
import { METRIC_EDUCATION } from "./metrics";
import { PARAMETER_EDUCATION } from "./parameters";
import { STRATEGY_EDUCATION } from "./strategies";
import type {
  GlossaryEntry,
  LearnAnchor,
  MetricEducation,
  ParameterEducation,
  StrategyEducation,
} from "./types";
import type { StrategyType } from "../types";

const fallbackMetric: MetricEducation = {
  id: "unknown",
  title: "Metric explanation unavailable",
  shortExplanation:
    "This item is part of the educational interface, but a detailed explanation has not been added yet.",
  measures: "No measurement description is available.",
  interpretation:
    "Use the surrounding section context and methodology notes for now.",
  whyItMatters:
    "A future education update can add a more specific explanation.",
  limitation:
    "This fallback is intentionally generic and should not be treated as methodology detail.",
  relatedGlossaryKeys: [],
  learnAnchor: "common-limitations",
};

const fallbackParameter: ParameterEducation = {
  id: "unknown",
  title: "Setting explanation unavailable",
  explanation:
    "This setting does not have a specific plain-language explanation yet.",
  tradeoff:
    "Review the Learn page for broader assumptions and limitations.",
  relatedGlossaryKeys: [],
  learnAnchor: "common-limitations",
};

const fallbackGlossary: GlossaryEntry = {
  key: "unknown",
  term: "Glossary term unavailable",
  definition:
    "This term is not in the glossary yet. Review nearby educational text for context.",
  relatedKeys: [],
};

const fallbackStrategy: StrategyEducation = {
  strategyType: "buy-and-hold",
  title: "Strategy explanation unavailable",
  shortSummary:
    "This strategy does not have a specific explanation in the catalog yet.",
  whatItDoes:
    "Review the Strategy Lab controls and Learn page for current methodology.",
  howItWorks: ["No step-by-step explanation is available yet."],
  stepByStepExample: ["No fixed example is available yet."],
  historicalRationale:
    "No historical rationale has been written for this entry yet.",
  whyItMightHelp:
    "No specific rationale has been written for this entry yet.",
  whenItMayStruggle:
    "No specific struggle case has been written for this entry yet.",
  mainTradeoff: "No specific trade-off has been written for this entry yet.",
  complexity: "Low",
  typicalTradingFrequency: "Not specified.",
  parameterIds: [],
  relatedGlossaryKeys: [],
  learnAnchor: "common-limitations",
};

export function getMetricEducation(id: string): MetricEducation {
  return METRIC_EDUCATION.find((entry) => entry.id === id) ?? {
    ...fallbackMetric,
    id,
  };
}

export function getStrategyEducation(
  strategyType: StrategyType | string,
): StrategyEducation {
  return (
    STRATEGY_EDUCATION.find((entry) => entry.strategyType === strategyType) ??
    fallbackStrategy
  );
}

export function getParameterEducation(id: string): ParameterEducation {
  return PARAMETER_EDUCATION.find((entry) => entry.id === id) ?? {
    ...fallbackParameter,
    id,
  };
}

export function getGlossaryEntry(key: string): GlossaryEntry {
  return GLOSSARY.find((entry) => entry.key === key) ?? {
    ...fallbackGlossary,
    key,
  };
}

export function getLearnSection(anchor: LearnAnchor) {
  return LEARN_SECTIONS.find((section) => section.anchor === anchor);
}
