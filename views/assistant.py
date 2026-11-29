"""🤖 Akuafo AI: chat assistant for farm and weather questions, in English or a Ghanaian language."""

from __future__ import annotations

import streamlit as st

from modules import ai, ui
from modules.languages import language_for_region

SUGGESTIONS = [
    "When should I plant maize this season?",
    "How do I control fall armyworm cheaply?",
    "Heavy rain is coming. How do I protect my farm?",
    "How can I store my harvest so it does not spoil?",
]


def render() -> None:
    loc = ui.active_location()
    ui.header("Akuafo AI — farm assistant", f"Ask about crops, pests, planting and weather in {loc.name}")
    if not ai.is_configured():
        ui.ai_setup_notice()

    ctx, _ = ui.farm_context(loc)
    top = st.columns([2, 1])
    with top[0]:
        language = ui.language_picker("Answer language", language_for_region(loc.region), key=f"asst_lang_{loc.name}")
    with top[1]:
        st.write("")
        if st.button("🧹 Clear chat", width="stretch"):
            st.session_state["chat"] = []
            st.rerun()
    st.caption(f"The assistant knows your location ({loc.label}), the season ({ctx.season}) and this week's forecast.")

    chat: list[dict] = st.session_state.setdefault("chat", [])
    if not chat:
        st.markdown("**Try asking:**")
        cols = st.columns(2)
        for i, s in enumerate(SUGGESTIONS):
            if cols[i % 2].button(s, key=f"sugg_{i}", width="stretch"):
                st.session_state["pending_question"] = s
                st.rerun()

    for i, m in enumerate(chat):
        with st.chat_message(m["role"], avatar="🧑🏾‍🌾" if m["role"] == "user" else "🌱"):
            st.markdown(m["content"])
            if m["role"] == "assistant":
                ui.listen_button(m["content"], m.get("language", language), key=f"chat_{i}", label="🔊 Listen")

    question = st.chat_input("Ask Akuafo AI about your farm…", max_chars=2000)
    question = question or st.session_state.pop("pending_question", None)
    if question:
        chat.append({"role": "user", "content": question})
        with st.spinner("Akuafo AI is thinking…"):
            try:
                reply = ai.ask_assistant([{"role": m["role"], "content": m["content"]} for m in chat], ctx, language)
                chat.append({"role": "assistant", "content": reply, "language": language})
            except ai.AIError as err:
                chat.pop()
                st.error(str(err))
                return
        st.rerun()

    st.info("Advice only. For official weather warnings follow GMet and NADMO; confirm big decisions with your MOFA extension officer.")
    ui.footer()
