export const APP_VERSION = "1.6.0";

export function createVersionLabel(version: string): string {
  const [major = "0", minor = "0"] = version.split(".");
  return `v${major}.${minor}`;
}

export const APP_VERSION_LABEL = createVersionLabel(APP_VERSION);
