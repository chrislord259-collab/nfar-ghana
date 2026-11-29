"""🌧️ Rainfall: daily, cumulative and share-of-week rainfall, statistics and location comparison."""

from __future__ import annotations

import streamlit as st

from data.locations import location_names
from modules import charts, ui
from modules.api import WeatherServiceError
from modules.data_service import get_forecast, get_forecasts
from modules.rainfall import comparison_table, rainfall_stats, rainfall_table


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Rainfall · {loc.name}", "Rain expected over the next 7 days")
    try:
        days = get_forecast(loc.name)["daily"]
    except WeatherServiceError as err:
        ui.show_error(err)
        return

    s = rainfall_stats(days)
    c = st.columns(5)
    c[0].metric("7-day total", f"{s['total']:.1f} mm")
    c[1].metric(f"Highest day · {ui.day_label(s['wettest_day'])}" if s["highest"] > 0 else "Highest day", f"{s['highest']:.1f} mm")
    c[2].metric("Daily average", f"{s['average']:.1f} mm")
    c[3].metric("Rainy days (≥ 1 mm)", f"{s['rainy_days']} of 7")
    c[4].metric("Avg probability", f"{s['avg_probability']:.0f}%")

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown("**Daily rainfall and probability**")
        st.plotly_chart(charts.daily_rain(days), width="stretch")
    with right:
        st.markdown("**Share of the week's rain**")
        if s["total"] > 0:
            st.plotly_chart(charts.rain_share(days), width="stretch")
        else:
            st.info("No rain is expected this week.")
    st.markdown("**Cumulative rainfall**")
    st.plotly_chart(charts.cumulative_rain(days), width="stretch")

    table = rainfall_table(days)
    st.dataframe(table, hide_index=True, width="stretch")
    ui.csv_download(table, f"gci_rainfall_{loc.name.lower().replace(' ', '_')}.csv")

    st.subheader("Compare locations")
    names = location_names()
    default = [loc.name] + [n for n in ("Kumasi", "Tamale", "Takoradi") if n != loc.name][:3]
    chosen = st.multiselect("Choose up to 8 locations", names, default=default, max_selections=8, key="rain_compare")
    if chosen:
        try:
            forecasts = get_forecasts(tuple(chosen))
        except WeatherServiceError as err:
            ui.show_error(err)
        else:
            comp = comparison_table(forecasts)
            st.plotly_chart(charts.compare_bars(comp, "Location", "7-day total (mm)", unit="mm"), width="stretch")
            st.dataframe(comp, hide_index=True, width="stretch")
            ui.csv_download(comp, "gci_rainfall_comparison.csv", "⬇️ Download comparison CSV")
    ui.footer()
