"""🌾 Agriculture: advisories, planting outlook for 11 crops, risk assessment and farmer messages."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data.locations import is_rainy_season, season_for
from modules import ui
from modules.agriculture import CROPS, advisories, assess_risks, farmer_messages, planting_outlook, summarize_week
from modules.api import WeatherServiceError
from modules.data_service import get_forecast

ORDER = {"Favourable": 0, "Caution": 1, "Unfavourable": 2, "Out of season": 3}


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Agriculture · {loc.name}", f"{loc.zone} zone · {season_for(loc.rainfall_pattern, ui.accra_month()).name}")
    try:
        days = get_forecast(loc.name)["daily"]
    except WeatherServiceError as err:
        ui.show_error(err)
        return

    month = ui.accra_month()
    rainy = is_rainy_season(loc.rainfall_pattern, month)
    week = summarize_week(days)

    c = st.columns(5)
    c[0].metric("Rain this week", f"{week.total_rain:.0f} mm")
    c[1].metric("Rainy days", f"{week.rainy_days} of 7")
    c[2].metric("Longest dry spell", f"{week.dry_spell} days")
    c[3].metric("Evaporation (ET₀)", f"{week.et0:.0f} mm")
    c[4].metric("Water balance", f"{week.water_balance:+.0f} mm")

    st.subheader("Weather advisories")
    for tip in advisories(days, week, rainy):
        st.markdown(f"- {tip}")

    st.subheader("Risk assessment")
    cols = st.columns(4)
    for col, risk in zip(cols, assess_risks(week, rainy)):
        with col:
            ui.card(risk.name, risk.detail, risk.level)

    st.subheader("Planting outlook")
    only_suited = st.toggle("Show only crops commonly grown in this zone", value=True)
    outlooks = [planting_outlook(crop, loc, week, month) for crop in CROPS]
    if only_suited:
        outlooks = [o for o in outlooks if o.suited_to_zone]
    outlooks.sort(key=lambda o: ORDER[o.outlook])
    for o in outlooks:
        with st.expander(f"{o.crop.icon} {o.crop.name} — {o.outlook}"):
            st.markdown(ui.badge(o.outlook, ui.OUTLOOK_COLORS), unsafe_allow_html=True)
            for r in o.reasons:
                st.markdown(f"- {r}")

    st.subheader("Messages for farmers")
    st.caption("Short messages you can copy and share by SMS or WhatsApp.")
    for msg in farmer_messages(loc, week, rainy):
        st.code(msg, language=None)

    with st.expander("Crop reference values"):
        ref = pd.DataFrame(
            [
                {
                    "Crop": f"{c.icon} {c.name}",
                    "Zones": ", ".join(c.zones),
                    "Comfortable max (°C)": f"{c.temp_range[0]}–{c.temp_range[1]}",
                    "Heat stress (°C)": c.heat_stress,
                    "Weekly water (mm)": f"{c.weekly_water[0]}–{c.weekly_water[1]}",
                    "Drought tolerance": c.drought_tolerance,
                    "Waterlogging tolerance": c.waterlogging_tolerance,
                }
                for c in CROPS
            ]
        )
        st.dataframe(ref, hide_index=True, width="stretch")
    st.info("Advice interprets the weather only and does not guarantee crop outcomes. Confirm decisions with your agricultural extension officer.")
    ui.footer()
