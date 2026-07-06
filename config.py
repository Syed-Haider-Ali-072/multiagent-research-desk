"""
config.py — single source of truth for reading API keys.

Locally: values come from your .env file (via python-dotenv).
On Streamlit Cloud: .env doesn't exist, so we fall back to st.secrets,
which is populated from the "Secrets" panel in the app's settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_secret(key: str) -> str | None:
    """Return a secret from the environment, falling back to Streamlit's
    secrets manager when running on Streamlit Cloud. Safe to call even
    outside a Streamlit context (e.g. from pipeline.py on the CLI)."""
    value = os.getenv(key)
    if value:
        return value

    try:
        import streamlit as st
        return st.secrets.get(key)
    except Exception:
        return None


GROQ_API_KEY = get_secret("GROQ_API_KEY")
TAVILY_API_KEY = get_secret("TAVILY_API_KEY")