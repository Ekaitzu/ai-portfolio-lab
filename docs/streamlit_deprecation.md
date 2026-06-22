# Streamlit Deprecation Plan

Streamlit remains available in v1.4 as a legacy UI. It is not removed.

## Current Status

- Primary product UI: `frontend/ + backend/api/`.
- Legacy UI: `app/`.
- Streamlit can still be started with:

```bash
uv run streamlit run app/streamlit_app.py
```

## Support Policy

The legacy Streamlit UI should remain runnable while the web migration settles.
Bug fixes that keep it working are acceptable. New product polish should target
the Next.js web app first.

## Removal Policy

Do not delete `app/` without explicit approval in a future version. A future
removal should happen only after docs, smoke checks, and user workflows have
fully moved to the web app.
