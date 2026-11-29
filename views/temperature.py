"""🌡️ Temperature: daily max/min/mean and feels-like, trend, heat-risk bands and comparison."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data.locations import location_names
from modules import charts, ui
from modules.api import WeatherServiceError
from modules.data_service import get_forecast, get_forecasts
from modules.temperature import HEAT_BANDS, heat_band, temperature_stats, temperature_table


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Temperature · {loc.name}", "Daily temperatures and heat risk for the next 7 days")
    try:
        days = get_forecast(loc.name)["daily"]
    except WeatherServiceError as err:
        ui.show_error(err)
        return

    s = temperature_stats(days)
    c = st.columns(5)
    c[0].metric(f"Highest · {ui.day_label(s['highest_date'])}", f"{s['highest']:.1f} °C")
    c[1].metric(f"Lowest · {ui.day_label(s['lowest_date'])}", f"{s['lowest']:.1f} °C")
    c[2].metric("Weekly mean", f"{s['mean']:.1f} °C")
    c[3].metric("Max feels-like", f"{s['feels_max']:.1f} °C")
    c[4].metric("Trend (max, day 1→7)", f"{s['trend']:+.1f} °C")

    st.plotly_chart(charts.temperature_lines(days), width="stretch")

    st.subheader("Heat risk")
    bands = [heat_band(t) for t in days["temp_max"]]
    ref = pd.DataFrame(HEAT_BANDS)
    ref.insert(1, "Days this week", [bands.count(b["Band"]) for b in HEAT_BANDS])
    st.dataframe(ref, hide_index=True, width="stretch")

    table = temperature_table(days)
    st.dataframe(table, hide_index=True, width="stretch")
    ui.csv_download(table, f"gci_temperature_{loc.name.lower().replace(' ', '_')}.csv")

    st.subheader("Compare locations")
    names = location_names()
    default = [loc.name] + [n for n in ("Kumasi", "Tamale", "Bolgatanga") if n != loc.name][:3]
    chosen = st.multiselect("Choose up to 8 locations", names, default=default, max_selections=8, key="temp_compare")
    if chosen:
        try:
            forecasts = get_forecasts(tuple(chosen))
        except WeatherServiceError as err:
            ui.show_error(err)
        else:
            st.markdown("**Daily maximum temperature**")
            st.plotly_chart(charts.compare_lines(forecasts, "temp_max", "°C"), width="stretch")
            comp = pd.DataFrame(
                [
                    {
                        "Location": n,
                        "Highest (°C)": round(d["temp_max"].max(), 1),
                        "Lowest (°C)": round(d["temp_min"].min(), 1),
                        "Mean (°C)": round(d["temp_mean"].mean(), 1),
                        "Hot days (≥ 35 °C)": int((d["temp_max"] >= 35).sum()),
                    }
                    for n, d in forecasts.items()
                ]
            ).sort_values("Highest (°C)", ascending=False)
            st.dataframe(comp, hide_index=True, width="stretch")
            ui.csv_download(comp, "gci_temperature_comparison.csv", "⬇️ Download comparison CSV")
    ui.footer()
