"""📲 Farmer messages: this week's SMS text, AI translation and audio in the region's local language."""

from __future__ import annotations

import streamlit as st

from data.locations import is_rainy_season
from modules import ai, ui
from modules.agriculture import farmer_messages, summarize_week
from modules.api import WeatherServiceError
from modules.data_service import get_forecast
from modules.languages import language_for_region, sms_segments
from modules.weekly_messages import with_official_note


def render() -> None:
    loc = ui.active_location()
    local = language_for_region(loc.region)
    ui.header("SMS & voice messages", f"This week's farm message for {loc.name} · local language for {loc.region}: {local}")
    try:
        days = get_forecast(loc.name)["daily"]
    except WeatherServiceError as err:
        ui.show_error(err)
        return
    english = with_official_note(
        " ".join(farmer_messages(loc, summarize_week(days), is_rainy_season(loc.rainfall_pattern, ui.accra_month())))
    )

    left, right = st.columns(2)
    with left:
        st.subheader("English message")
        st.caption("Generated from the 7-day forecast")
        st.code(english, language=None, wrap_lines=True)
        st.caption(f"{len(english)} characters · {sms_segments(english)} SMS")
        ui.listen_button(english, "English", key="msg_en", label="🔊 Listen in English")

    with right:
        st.subheader("Local language")
        st.caption("AI translation and voice")
        if not ai.is_configured():
            ui.ai_setup_notice()
        language = ui.language_picker("Language", local, key=f"msg_lang_{loc.name}")
        store = "msg_translation"
        label = "Translate again" if st.session_state.get(store, (None,))[:3] == (english, language, loc.name) else f"Translate into {language}"
        if st.button(label, type="primary"):
            with st.spinner(f"Translating into {language}…"):
                try:
                    st.session_state[store] = (english, language, loc.name, ai.translate(english, language))
                except ai.AIError as err:
                    st.error(str(err))
        saved = st.session_state.get(store)
        if saved and saved[:3] == (english, language, loc.name):
            st.code(saved[3], language=None, wrap_lines=True)
            st.caption(f"{len(saved[3])} characters · {sms_segments(saved[3])} SMS")
            ui.listen_button(saved[3], language, key="msg_local")
        st.caption("Machine translations for Ghanaian languages can contain mistakes. Have a native speaker check before sending widely.")

    st.subheader("Automatic messages to registered farmers")
    c = st.columns(3)
    with c[0]:
        ui.card("🗓️ Weekly, Monday morning", "From 6:00 am Ghana time, each farmer gets the message for their own town and language.")
    with c[1]:
        ui.card("📱 SMS", "Sent through Twilio in each farmer's chosen language, once Twilio is set up in .env.")
    with c[2]:
        ui.card("📞 Voice call", "Farmers who chose voice get a phone call that plays the message aloud. It also plays on this page.")
    st.write("")
    st.caption("Register farmers on **Farmer Registration**; preview and send on **Farmers & Sending** (sidebar).")
    ui.footer()
