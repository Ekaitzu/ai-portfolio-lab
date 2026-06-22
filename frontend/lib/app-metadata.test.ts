import { describe, expect, it } from "vitest";

import packageJson from "../package.json";

import { APP_VERSION, APP_VERSION_LABEL, createVersionLabel } from "./app-metadata";

describe("app metadata", () => {
  it("keeps the frontend app version aligned with package metadata", () => {
    expect(APP_VERSION).toBe(packageJson.version);
  });

  it("derives the visible major-minor version label from the app version", () => {
    expect(createVersionLabel("1.3.0")).toBe("v1.3");
    expect(APP_VERSION_LABEL).toBe(createVersionLabel(APP_VERSION));
  });
});
