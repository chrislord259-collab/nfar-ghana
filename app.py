"""
Ghana Climate Intelligence (GCI)
Climate, weather and agricultural intelligence for Ghana.

Run with:  streamlit run app.py
"""

from __future__ import annotations

import streamlit as st
from dotenv import load_dotenv

load_dotenv()  # reads AI and Twilio settings from .env (see .env.example)

st.set_page_config(
    page_title="Ghana Climate Intelligence",
    page_icon="🇬🇭",
    layout="wide",
    initial_sidebar_state="auto",
)

from data.locations import DEFAULT_LOCATION, get_location, location_names  # noqa: E402
from modules import ui  # noqa: E402
from modules import ai  # noqa: E402
from views import (  # noqa: E402
    about,
    agriculture,
    admin_dashboard,
    assistant,
    crop_doctor,
    climate,
    climate_smart,
    crop_guides,
    farmers_admin,
    farm_services,
    marketplace,
    farm_business,
    farmer_portal,
    fertilizer_advisory,
    reporting,
    locations,
    messages,
    overview,
    rainfall,
    register,
    temperature,
    weather,
    harvest_traceability,
)


def _refresh_data() -> None:
    st.cache_data.clear()


def sidebar() -> None:
    with st.sidebar:
        st.markdown(
            '<div class="gci-brand"><div class="gci-brand-title">🇬🇭 Ghana Climate Intelligence</div>'
            '<div class="gci-brand-sub">Weather · Climate · Agriculture · Farmers</div></div>',
            unsafe_allow_html=True,
        )
        names = location_names()
        st.selectbox(
            "📍 Active location",
            names,
            key="location",
            format_func=lambda n: get_location(n).label,
            help="Controls the weather, rainfall, temperature, agriculture and climate pages.",
        )
        loc = get_location(st.session_state["location"])
        st.caption(f"{loc.zone} · {loc.rainfall_pattern} rainfall · {loc.latitude:.3f}°, {loc.longitude:.3f}°")
        st.button("🔄 Refresh data", on_click=_refresh_data, help="Clear cached data and fetch the latest from Open-Meteo.")
        st.caption(f"Ghana time: {ui.now_accra():%a %d %b %Y, %H:%M}")
        st.caption("🤖 AI: ready" if ai.is_configured() else "🤖 AI: not set up (add AI_API_KEY to .env)")
        st.divider()
        st.caption("Data: Open-Meteo (CC BY 4.0). Alerts are indicative, not official GMet warnings.")


def main() -> None:
    if "location" not in st.session_state:
        st.session_state["location"] = DEFAULT_LOCATION
    ui.inject_css()

    pages = {
        "Dashboard": [
            st.Page(overview.render, title="Overview", icon="🏠", url_path="overview", default=True),
            st.Page(weather.render, title="Weather", icon="🌦️", url_path="weather"),
            st.Page(agriculture.render, title="Agriculture", icon="🌾", url_path="agriculture"),
        ],
        "Farmers": [
            st.Page(farmer_portal.render, title="Farmer Portal", icon="👨🏾‍🌾", url_path="farmer-portal"),
            st.Page(assistant.render, title="AI Farm Assistant", icon="🤖", url_path="assistant"),
            st.Page(crop_guides.render, title="Crop Guides", icon="🌱", url_path="crops"),
            st.Page(register.render, title="Farmer Registration", icon="📝", url_path="register"),
            st.Page(messages.render, title="SMS & Voice Messages", icon="📲", url_path="messages"),
            st.Page(farmers_admin.render, title="Farmers & Sending", icon="🔐", url_path="farmers"),
        ],
        "Farmer Services": [
            st.Page(reporting.render, title="Report a Farm Problem", icon="📢", url_path="report-problem"),
            st.Page(crop_doctor.render, title="AI Crop Doctor", icon="🩺", url_path="crop-doctor"),
            st.Page(fertilizer_advisory.render, title="Fertilizer Advisory", icon="🧪", url_path="fertilizer-advisory"),
            st.Page(farm_services.render, title="Farm Services & Equipment", icon="🚜", url_path="farm-services"),
        ],
        "Administration": [
            st.Page(admin_dashboard.render, title="N-FAR Admin Dashboard", icon="🛡️", url_path="nfar-admin"),
        ],
        "Farm Management": [
            st.Page(farm_business.render, title="Farm Business & Profitability", icon="💰", url_path="farm-business"),
        ],
        "Marketplace": [
        st.Page(marketplace.render, title="Farmer-to-Buyer Marketplace", icon="🛒", url_path="marketplace"),
    ],
    "Food Traceability": [
        st.Page(harvest_traceability.render, title="Harvest Traceability", icon=":material/search:", url_path="harvest-traceability"),
    ],
    "Climate-Smart Food Systems": [
            st.Page(climate_smart.render, title="Climate-Smart Agriculture & Food Systems", icon="🌍", url_path="climate-smart-food"),
        ],
        "Analysis": [
            st.Page(rainfall.render, title="Rainfall", icon="🌧️", url_path="rainfall"),
            st.Page(temperature.render, title="Temperature", icon="🌡️", url_path="temperature"),
            st.Page(climate.render, title="Climate Insights", icon="📈", url_path="climate"),
        ],
        "Reference": [
            st.Page(locations.render, title="Locations", icon="🗺️", url_path="locations"),
            st.Page(about.render, title="About & Methods", icon="ℹ️", url_path="about"),
        ],
    }
    page = st.navigation(pages, position="sidebar", expanded=True)
    sidebar()
    page.run()


main()
