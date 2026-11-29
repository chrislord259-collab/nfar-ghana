"""📝 Farmer registration: sign up for weekly farm advice by SMS and voice call in the local language."""

from __future__ import annotations

import streamlit as st

from data.locations import get_location, location_names
from modules import farmers_db, ui
from modules.agriculture import CROPS
from modules.languages import language_for_region, normalise_ghana_phone


def render() -> None:
    ui.header(
        "Farmer registration",
        "Free weekly farm weather advice by SMS and voice call, in your local language. Extension officers can register farmers here too.",
    )
    done = st.session_state.pop("registered_msg", None)
    if done:
        st.success(f"🎉 Akwaaba! {done}")
        st.balloons()

    form = st.session_state.setdefault("reg_form", 0)  # bump to clear the form
    names = location_names()
    active = ui.active_location().name

    c1, c2 = st.columns(2)
    name = c1.text_input("Full name", max_chars=80, placeholder="Kwame Mensah", key=f"reg_name_{form}")
    phone = c2.text_input("Mobile number", placeholder="024 123 4567", key=f"reg_phone_{form}")

    c3, c4 = st.columns(2)
    town = c3.selectbox("Nearest town", names, index=names.index(active), format_func=lambda n: get_location(n).label,
                        key=f"reg_town_{form}")
    loc = get_location(town)
    with c4:
        language = ui.language_picker("Message language", language_for_region(loc.region), key=f"reg_lang_{form}_{town}")
        st.caption("Set automatically from the region; change it if you prefer.")

    crops = st.multiselect("Crops you grow", [c.name for c in CROPS],
                           format_func=lambda n: next(f"{c.icon} {c.name}" for c in CROPS if c.name == n), key=f"reg_crops_{form}")
    c5, c6 = st.columns(2)
    sms = c5.toggle("📱 SMS messages — short weekly advice", value=True, key=f"reg_sms_{form}")
    voice = c6.toggle("📞 Voice calls — advice read aloud in your language", value=False, key=f"reg_voice_{form}")
    consent = st.checkbox(
        "I agree to receive farm weather messages on this number and understand they are advice only, "
        "not official GMet warnings. I can ask to be removed at any time.",
        key=f"reg_consent_{form}",
    )

    if st.button("Register", type="primary"):
        full_name = name.strip()
        number = normalise_ghana_phone(phone)
        error = None
        if len(full_name) < 2:
            error = "Please enter your name."
        elif not number:
            error = "Please enter a valid Ghana mobile number, e.g. 024 123 4567."
        elif not sms and not voice:
            error = "Choose SMS, voice calls, or both."
        elif not consent:
            error = "Please agree to receive messages."
        if error:
            st.error(error)
        else:
            try:
                farmers_db.add_farmer(full_name, number, loc.name, loc.region, crops, language, sms, voice)
            except farmers_db.DuplicatePhoneError as err:
                st.error(str(err))
            else:
                st.session_state["registered_msg"] = (
                    f"{full_name.split()[0]}, you're registered for {loc.name} in {language}. "
                    "Messages go out every Monday morning once sending is switched on."
                )
                st.session_state["reg_form"] = form + 1
                st.rerun()

    st.caption("🔒 Registrations are saved only on this computer (data/farmers.db). Keep that file private.")
    ui.footer()
