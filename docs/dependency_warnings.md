# Dependency Warning Review

Reviewed for v1.3.

## npm audit

`npm audit` reports three advisories:

- `esbuild` advisory `GHSA-g7r4-m6w7-qqqr`, introduced through frontend
  dev/test tooling;
- `postcss` XSS advisory `GHSA-qx2v-qp2m-jg93`;
- `next`, affected through its nested `postcss` dependency.

`npm audit --omit=dev` reports the two moderate production advisories:

- `postcss` XSS advisory `GHSA-qx2v-qp2m-jg93`;
- `next`, affected through its nested `postcss` dependency.

npm reports the available production fix as `next@9.3.3` and marks it as a
semver-major change from the current Next 15 app. That is not an appropriate
automatic fix for this codebase, so v1.3 does not run `npm audit fix --force`.

`npm audit fix` was reviewed without `--force`, but it did not resolve the
current advisories. The project keeps the lockfile stable and documents the
remaining warnings for a future dependency maintenance pass.

## FastAPI/TestClient Warning

The Python test suite may emit a Starlette/FastAPI TestClient deprecation warning
related to `httpx`/future `httpx2` support. v1.3 keeps the existing stable test
client setup and does not change test tooling until the replacement path is
clearer.
