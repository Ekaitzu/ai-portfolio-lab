import { describe, expect, it } from "vitest";

import { LEARN_ANCHORS } from "./anchors";
import { GLOSSARY } from "./glossary";
import {
  getGlossaryEntry,
  getMetricEducation,
  getParameterEducation,
  getStrategyEducation,
} from "./lookups";
import { METRIC_EDUCATION } from "./metrics";
import { PARAMETER_EDUCATION } from "./parameters";
import { STRATEGY_EDUCATION } from "./strategies";
import {
  DISPLAYED_METRIC_IDS,
  DISPLAYED_PARAMETER_IDS,
  PROHIBITED_EDUCATION_PHRASES,
  SUPPORTED_STRATEGY_TYPES,
} from "./validation";

describe("education catalog", () => {
  it("has content for every displayed metric identifier", () => {
    const metricIds = new Set(METRIC_EDUCATION.map((metric) => metric.id));

    expect(DISPLAYED_METRIC_IDS.every((id) => metricIds.has(id))).toBe(true);
  });

  it("has content for every supported strategy type", () => {
    const strategyTypes = new Set(
      STRATEGY_EDUCATION.map((strategy) => strategy.strategyType),
    );

    expect(SUPPORTED_STRATEGY_TYPES.every((type) => strategyTypes.has(type))).toBe(
      true,
    );
  });

  it("has helper content for every displayed advanced parameter", () => {
    const parameterIds = new Set(
      PARAMETER_EDUCATION.map((parameter) => parameter.id),
    );

    expect(DISPLAYED_PARAMETER_IDS.every((id) => parameterIds.has(id))).toBe(true);
  });

  it("uses unique glossary keys", () => {
    const glossaryKeys = GLOSSARY.map((entry) => entry.key);

    expect(new Set(glossaryKeys).size).toBe(glossaryKeys.length);
  });

  it("uses valid glossary references", () => {
    const glossaryKeys = new Set(GLOSSARY.map((entry) => entry.key));
    const referencedKeys = [
      ...METRIC_EDUCATION.flatMap((entry) => entry.relatedGlossaryKeys),
      ...STRATEGY_EDUCATION.flatMap((entry) => entry.relatedGlossaryKeys),
      ...PARAMETER_EDUCATION.flatMap((entry) => entry.relatedGlossaryKeys),
      ...GLOSSARY.flatMap((entry) => entry.relatedKeys),
    ];

    expect(referencedKeys.every((key) => glossaryKeys.has(key))).toBe(true);
  });

  it("uses valid Learn anchors", () => {
    const anchors = new Set(LEARN_ANCHORS);
    const referencedAnchors = [
      ...METRIC_EDUCATION.map((entry) => entry.learnAnchor),
      ...STRATEGY_EDUCATION.map((entry) => entry.learnAnchor),
      ...PARAMETER_EDUCATION.map((entry) => entry.learnAnchor),
    ];

    expect(referencedAnchors.every((anchor) => anchors.has(anchor))).toBe(true);
  });

  it("uses valid strategy parameter references", () => {
    const parameterIds = new Set(
      PARAMETER_EDUCATION.map((parameter) => parameter.id),
    );

    expect(
      STRATEGY_EDUCATION.flatMap((strategy) => strategy.parameterIds).every((id) =>
        parameterIds.has(id),
      ),
    ).toBe(true);
  });

  it("returns safe fallback content for unknown identifiers", () => {
    expect(getMetricEducation("not-a-metric").title).toContain("unavailable");
    expect(getParameterEducation("not-a-parameter").title).toContain("unavailable");
    expect(getGlossaryEntry("not-a-term").term).toContain("unavailable");
    expect(getStrategyEducation("not-a-strategy").title).toContain("unavailable");
  });

  it("does not include explicitly prohibited recommendation phrases", () => {
    const catalogText = JSON.stringify(
      {
        metrics: METRIC_EDUCATION,
        strategies: STRATEGY_EDUCATION,
        parameters: PARAMETER_EDUCATION,
        glossary: GLOSSARY,
      },
      null,
      2,
    ).toLowerCase();

    expect(
      PROHIBITED_EDUCATION_PHRASES.filter((phrase) =>
        catalogText.includes(phrase),
      ),
    ).toEqual([]);
  });
});
