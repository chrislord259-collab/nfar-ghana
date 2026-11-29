"""🌱 Crop guides: practical advice for each of the 11 crops, plus AI advice for this week's weather."""

from __future__ import annotations

import streamlit as st

from modules import ai, ui
from modules.agriculture import CROPS
from modules.crop_guides import SECTIONS, guide_for
from modules.languages import language_for_region

ZONE_BADGE = {"Grown in this zone": ("#E7F4EC", "#006B3F"), "Not common here": ("#EEF1EF", "#55625A")}


def render() -> None:
    loc = ui.active_location()
    ui.header("Crop guides", f"Practical advice for Ghana's main crops · this week's tips for {loc.name}")
    crops = {c.name: c for c in CROPS}
    name = st.selectbox("Crop", list(crops), format_func=lambda n: f"{crops[n].icon} {n}", key="guide_crop")
    crop, guide = crops[name], guide_for(name)
    if guide is None:
        st.error("No guide for this crop yet.")
        return

    st.markdown(f"### {crop.icon} {guide.crop}")
    st.write(guide.summary)
    suited = loc.zone in crop.zones
    st.markdown(
        ui.badge("Grown in this zone" if suited else "Not common here", ZONE_BADGE)
        + f" &nbsp;<small>{loc.zone} zone · suited zones: {', '.join(crop.zones)}</small>",
        unsafe_allow_html=True,
    )
    st.write("")

    cols = st.columns(2)
    for i, (icon, title, attr) in enumerate(SECTIONS):
        with cols[i % 2]:
            ui.card(f"{icon} {title}", getattr(guide, attr))
            st.write("")

    st.subheader("🌦️ Weather tips")
    for tip in guide.weather_tips:
        st.markdown(f"- {tip}")

    st.subheader(f"🤖 This week's advice for {name} in {loc.name}")
    if not ai.is_configured():
        ui.ai_setup_notice()
    ctx, _ = ui.farm_context(loc)
    language = ui.language_picker("Advice language", language_for_region(loc.region), key=f"guide_lang_{loc.name}")
    store = "crop_advice"
    if st.button(f"Get AI advice for {name}", type="primary"):
        with st.spinner("Preparing advice from this week's forecast…"):
            try:
                st.session_state[store] = (name, loc.name, language, ai.crop_advice(name, ctx, language))
            except ai.AIError as err:
                st.error(str(err))
    saved = st.session_state.get(store)
    if saved and saved[:3] == (name, loc.name, language):
        st.success(saved[3])
        ui.listen_button(saved[3], language, key="crop_advice")

    st.info("General guidance only. Varieties, soils and inputs differ: confirm with your MOFA extension officer and follow product labels.")
    ui.footer()
