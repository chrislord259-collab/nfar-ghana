"""🌦️ Weather: current conditions, 7-day forecast, charts, daily table, alerts and CSV export."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data.locations import is_rainy_season
from modules import charts, ui
from modules.alerts import THRESHOLD_ROWS, evaluate_alerts
from modules.api import WeatherServiceError
from modules.data_service import get_forecast
from modules.weather import describe_weather, wind_direction


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Weather · {loc.name}", "Current conditions and the 7-day forecast from Open-Meteo")
    try:
        fc = get_forecast(loc.name)
    except WeatherServiceError as err:
        ui.show_error(err)
        return
    cur, days = fc["current"], fc["daily"]
    label, icon = describe_weather(cur["weather_code"])

    st.subheader(f"{icon} Current conditions: {label}")
    c = st.columns(4)
    c[0].metric("Temperature", f"{cur['temperature']:.1f} °C")
    c[1].metric("Feels like", f"{cur['feels_like']:.1f} °C")
    c[2].metric("Humidity", f"{cur['humidity']:.0f}%")
    c[3].metric("Cloud cover", f"{cur['cloud_cover']:.0f}%")
    c = st.columns(4)
    c[0].metric(f"Wind (from {wind_direction(cur['wind_direction'])})", f"{cur['wind_speed']:.0f} km/h")
    c[1].metric("Gusts", f"{cur['wind_gusts']:.0f} km/h")
    c[2].metric("Rain now", f"{cur['precipitation']:.1f} mm")
    st.caption(f"Updated {cur['time'].replace('T', ' ')} Ghana time · {'Day' if cur['is_day'] else 'Night'}")

    st.subheader("7-day forecast")
    ui.forecast_strip(days)

    t1, t2 = st.tabs(["🌧️ Rainfall", "🌡️ Temperature"])
    with t1:
        st.plotly_chart(charts.daily_rain(days), width="stretch")
    with t2:
        st.plotly_chart(charts.temperature_lines(days), width="stretch")

    st.subheader("Daily details")
    table = pd.DataFrame(
        {
            "Date": [ui.day_label(d) for d in days["date"]],
            "Weather": [" ".join(reversed(describe_weather(c))) for c in days["weather_code"]],
            "Max (°C)": days["temp_max"].round(1),
            "Min (°C)": days["temp_min"].round(1),
            "Rain (mm)": days["rain"].round(1),
            "Rain chance (%)": days["rain_probability"].round(0),
            "Wind max (km/h)": days["wind_max"].round(0),
            "Gusts (km/h)": days["gust_max"].round(0),
            "UV max": days["uv_max"].round(1),
            "Sunrise": [s[-5:] for s in days["sunrise"]],
            "Sunset": [s[-5:] for s in days["sunset"]],
        }
    )
    st.dataframe(table, hide_index=True, width="stretch")
    ui.csv_download(days, f"gci_forecast_{loc.name.lower().replace(' ', '_')}.csv")

    st.subheader("Alerts")
    ui.alerts_section(evaluate_alerts(days, is_rainy_season(loc.rainfall_pattern, ui.accra_month())))
    with st.expander("Alert thresholds used (indicative, not official GMet criteria)"):
        st.dataframe(pd.DataFrame(THRESHOLD_ROWS), hide_index=True, width="stretch")
    ui.footer()
