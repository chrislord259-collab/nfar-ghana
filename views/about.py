"""ℹ️ About & Methods: data sources, alert thresholds, crop reference values and limitations."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data.locations import MONTHS, SEASONAL_CALENDAR
from modules import ui
from modules.agriculture import CROPS
from modules.alerts import THRESHOLD_ROWS
from modules.temperature import HEAT_BANDS


def render() -> None:
    ui.header("About & Methods", "How Ghana Climate Intelligence works, and what it cannot do")

    st.subheader("Data sources")
    st.markdown(
        "- **Forecast and current conditions:** [Open-Meteo Forecast API](https://open-meteo.com/en/docs) "
        "(7 days, Africa/Accra time).\n"
        "- **Historical weather:** [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) "
        "(ERA5 / ERA5-Land reanalysis, ECMWF / Copernicus), from 1991 to the end of last year.\n"
        "- **Map tiles:** © OpenStreetMap contributors.\n"
        "- Open-Meteo data are licensed under CC BY 4.0 and are free for non-commercial use (about 10,000 requests a day).\n"
        "- Forecasts are cached for 30 minutes and history for 24 hours. **Refresh data** in the sidebar clears the cache."
    )

    st.subheader("Alert thresholds")
    st.caption("Indicative screening thresholds. They are not official Ghana Meteorological Agency (GMet) warning criteria.")
    st.dataframe(pd.DataFrame(THRESHOLD_ROWS), hide_index=True, width="stretch")

    st.subheader("Heat-risk bands")
    st.dataframe(pd.DataFrame(HEAT_BANDS), hide_index=True, width="stretch")

    st.subheader("Crop reference values")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Crop": f"{c.icon} {c.name}",
                    "Zones": ", ".join(c.zones),
                    "Comfortable max (°C)": f"{c.temp_range[0]}–{c.temp_range[1]}",
                    "Heat stress (°C)": c.heat_stress,
                    "Weekly water (mm)": f"{c.weekly_water[0]}–{c.weekly_water[1]}",
                    "Planting (south, bimodal)": ", ".join(MONTHS[m] for m in c.planting_months["Bimodal"]) or "—",
                    "Planting (north, unimodal)": ", ".join(MONTHS[m] for m in c.planting_months["Unimodal"]) or "—",
                }
                for c in CROPS
            ]
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Seasonal calendar")
    st.dataframe(
        pd.DataFrame({p: [s.name for s in seasons] for p, seasons in SEASONAL_CALENDAR.items()}, index=MONTHS),
        width="stretch",
    )

    st.subheader("Methods")
    st.markdown(
        "- **Dry spell:** consecutive days with less than 1 mm of rain.\n"
        "- **Water balance:** 7-day rain minus FAO reference evapotranspiration (ET₀).\n"
        "- **Planting outlook:** compares the week's rain and temperatures with each crop's needs, "
        "its usual zones and planting months for the local rainfall pattern.\n"
        "- **Climate anomalies:** compared with the 1991–2020 average. Years are classed dry/wet using "
        "standard deviations from that average (±0.75 and ±1.5).\n"
        "- **Trends:** least-squares linear trend over complete years."
    )

    st.subheader("Important limitations")
    st.warning(
        "Alerts are indicative and are **not official warnings**. Official forecasts and warnings come from the "
        "Ghana Meteorological Agency (GMet), and disaster information from NADMO."
    )
    st.markdown(
        "- Agricultural advice interprets the weather only and does not guarantee crop outcomes. "
        "Confirm decisions with agricultural extension officers.\n"
        "- \"Current conditions\" are model estimates for a grid point, not station observations.\n"
        "- Climate Insights uses historical data only; 7-day forecasts are never used to describe climate trends. "
        "ERA5 can differ from individual station records."
    )
    ui.footer()
