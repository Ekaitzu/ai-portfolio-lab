"""Minimal Streamlit entrypoint for AI Portfolio Lab."""

import streamlit as st

from ai_portfolio_lab.core import get_app_metadata


def main() -> None:
    """Render the v0.1 placeholder application."""
    metadata = get_app_metadata()

    st.set_page_config(page_title=metadata.name, layout="wide")
    st.title(metadata.name)
    st.caption(f"Version {metadata.version}")
    st.write(metadata.summary)
    st.info(
        "Version 0.1 is a project skeleton only. Portfolio analysis features "
        "will be added in later versions."
    )

    st.subheader("Current scope")
    st.markdown(
        """
        - Python package skeleton with a `src/` layout.
        - Streamlit placeholder app.
        - Ruff, mypy, pytest, and GitHub Actions CI.
        - Concise documentation for project direction and limits.
        """
    )


if __name__ == "__main__":
    main()
