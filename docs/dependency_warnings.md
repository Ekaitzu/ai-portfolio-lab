# Dependency Warning Review

Reviewed for v1.0.

## npm audit

`npm audit` and `npm audit --omit=dev` report two moderate advisories:

- `postcss` XSS advisory `GHSA-qx2v-qp2m-jg93`;
- `next`, affected through its nested `postcss` dependency.

npm reports the available fix as `next@9.3.3` and marks it as a semver-major
change from the current Next 15 app. That is not an appropriate automatic fix
for this codebase, so v1.0 does not run `npm audit fix --force`.

## FastAPI/TestClient Warning

The Python test suite may emit a Starlette/FastAPI TestClient deprecation warning
related to `httpx`/future `httpx2` support. v1.0 keeps the existing stable test
client setup and does not change test tooling until the replacement path is
clearer.
