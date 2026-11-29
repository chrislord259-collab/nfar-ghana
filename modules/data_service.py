"""Streamlit caching around the Open-Meteo client (forecast 30 min, history 24 h)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from data.locations import get_location
from modules import api


@st.cache_data(ttl=1800, show_spinner="Loading the 7-day forecast from Open-Meteo…")
def get_forecast(name: str) -> dict[str, Any]:
    return api.fetch_forecast(get_location(name))


@st.cache_data(ttl=1800, show_spinner="Loading forecasts for the selected locations…")
def get_forecasts(names: tuple[str, ...]) -> dict[str, pd.DataFrame]:
    results = api.fetch_forecasts([get_location(n) for n in names])
    return {n: r["daily"] for n, r in zip(names, results)}


@st.cache_data(ttl=86400, show_spinner="Loading historical climate data since 1991 (ERA5)… this can take a little while.")
def get_history(name: str) -> pd.DataFrame:
    return api.fetch_history(get_location(name))
