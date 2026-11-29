"""🏠 Overview: current weather, 7-day outlook, alerts, season and farming insights."""

from __future__ import annotations

import streamlit as st

from data.locations import is_rainy_season, season_for
from modules import ui
from modules.agriculture import advisories, summarize_week
from modules.alerts import evaluate_alerts, overall_level
from modules.api import WeatherServiceError
from modules.data_service import get_forecast
from modules.weather import current_summary, describe_weather


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Overview · {loc.name}", f"{loc.region} Region · {loc.zone} zone · {loc.rainfall_pattern} rainfall")
    try:
        fc = get_forecast(loc.name)
    except WeatherServiceError as err:
        ui.show_error(err)
        return

    cur, days = fc["current"], fc["daily"]
    month = ui.accra_month()
    rainy = is_rainy_season(loc.rainfall_pattern, month)
    alerts = evaluate_alerts(days, rainy)
    level = overall_level(alerts)
    label, icon = describe_weather(cur["weather_code"])

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric(f"{icon} Now · {label}", f"{cur['temperature']:.1f} °C")
    c2.metric("🌧️ 7-day rain", f"{days['rain'].sum():.0f} mm")
    c3.metric("🔺 Highest", f"{days['temp_max'].max():.1f} °C")
    c4.metric("🔻 Lowest", f"{days['temp_min'].min():.1f} °C")
    c5.metric("☔ Avg rain chance", f"{days['rain_probability'].mean():.0f}%")
    c6.metric(f"⚠️ Alert level · {len(alerts)} alert(s)", level)
    st.caption(f"Right now: {current_summary(cur)} (model estimate for this grid point)")

    st.subheader("7-day forecast")
    ui.forecast_strip(days)

    st.write("")
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Alerts")
        ui.alerts_section(alerts)
    with right:
        season = season_for(loc.rainfall_pattern, month)
        st.subheader("Season")
        ui.card(season.name, season.description)
        st.write("")
        st.subheader("Farming insights")
        for tip in advisories(days, summarize_week(days), rainy)[:3]:
            st.markdown(f"- {tip}")
    ui.footer()
