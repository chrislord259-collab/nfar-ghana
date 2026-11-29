"""🔐 Farmers & sending: registered farmers, this week's messages, preview and send (owner only)."""

from __future__ import annotations

import datetime as dt
import hmac
import os

import streamlit as st

from modules import ai, farmers_db, messaging, ui
from modules.weekly_messages import SEND_HOUR_ACCRA, week_start_accra


def _unlocked() -> bool:
    password = os.getenv("ADMIN_PASSWORD", "").strip()
    if not password:
        st.error("🔒 This page is locked because ADMIN_PASSWORD is not configured. Add a strong ADMIN_PASSWORD to your private .env file and restart the app.")
        return False
    if st.session_state.get("admin_ok"):
        return True
    typed = st.text_input("Owner password", type="password")
    if typed and hmac.compare_digest(typed, password):
        st.session_state["admin_ok"] = True
        st.rerun()
    if typed:
        st.error("Wrong password.")
    return False


def _run(send: bool) -> None:
    lines: list[str] = []
    box = st.empty()

    def log(msg: str) -> None:
        lines.append(msg)
        box.code("\n".join(lines[-40:]), language=None, wrap_lines=True)

    with st.spinner("Working… translating and recording can take a minute per town."):
        try:
            result = messaging.run_weekly(send=send, force=True, log=log)
        except messaging.TwilioError as err:
            st.error(str(err))
            return
    st.success(f"Finished: {result['sent']} sent, {result['failed']} failed, {result['pending']} still to send.")


def render() -> None:
    ui.header("Farmers & sending", "Registered farmers and this week's automatic SMS and voice calls")
    if not _unlocked():
        return

    farmers = farmers_db.farmers_table()
    active = farmers[farmers["active"] == 1] if not farmers.empty else farmers
    c = st.columns(4)
    c[0].metric("Registered farmers", len(farmers))
    c[1].metric("Active", len(active))
    c[2].metric("SMS", int(active["sms"].sum()) if not active.empty else 0)
    c[3].metric("Voice calls", int(active["voice"].sum()) if not active.empty else 0)

    st.subheader("Registered farmers")
    if farmers.empty:
        st.info("No farmers registered yet. Use **Farmer Registration** in the sidebar.")
    else:
        st.dataframe(farmers, hide_index=True, width="stretch")
        ui.csv_download(farmers, "registered_farmers.csv", "⬇️ Download farmer list (CSV)")
        with st.expander("Pause or remove a farmer"):
            ids = farmers["id"].tolist()
            label = {r.id: f"{r.name} · {r.phone} · {r.location}" for r in farmers.itertuples()}
            pick = st.selectbox("Farmer", ids, format_func=lambda i: label[i])
            row = farmers[farmers["id"] == pick].iloc[0]
            b = st.columns(2)
            if b[0].button("▶️ Resume messages" if not row["active"] else "⏸️ Pause messages"):
                farmers_db.set_active(int(pick), not bool(row["active"]))
                st.rerun()
            if b[1].button("🗑️ Remove farmer", type="secondary"):
                farmers_db.delete_farmer(int(pick))
                st.rerun()

    st.subheader("This week's messages")
    week = week_start_accra(dt.datetime.now(dt.timezone.utc))
    s = st.columns(3)
    s[0].markdown(f"**AI (translation & voice):** {'✅ ready' if ai.is_configured() else '⚠️ not set up'}")
    s[1].markdown(f"**Twilio (SMS & calls):** {'✅ ready' if messaging.twilio_configured() else '⚠️ not set up'}")
    s[2].markdown(f"**Call audio link:** {'✅ set' if os.getenv('PUBLIC_AUDIO_BASE_URL') else 'English voice fallback'}")
    st.caption(
        f"Week starting Monday {week}. Automatic sending runs every Monday from {SEND_HOUR_ACCRA}:00 Ghana time when you "
        "schedule `run_weekly_job.bat` (see README). Each farmer gets each message only once per week."
    )

    a, b = st.columns(2)
    with a:
        if st.button("👀 Preview this week (sends nothing)", width="stretch"):
            _run(send=False)
    with b:
        confirm = st.checkbox("Yes, text and call the farmers now (Twilio charges apply)")
        if st.button("📤 Send this week's messages now", type="primary", disabled=not confirm, width="stretch"):
            _run(send=True)

    broadcasts = farmers_db.get_broadcasts(week)
    if broadcasts:
        st.markdown("**Prepared messages**")
        for br in broadcasts:
            with st.expander(f"{br.location} · {br.language}"):
                st.code(br.text, language=None, wrap_lines=True)
                if br.audio_file and (messaging.AUDIO_DIR / br.audio_file).exists():
                    st.audio(str(messaging.AUDIO_DIR / br.audio_file))

    log = farmers_db.deliveries_table(week)
    if not log.empty:
        st.markdown("**Delivery log**")
        st.dataframe(log, hide_index=True, width="stretch")
        if (log["status"] == "failed").any() and st.button("🔁 Allow failed messages to be retried"):
            st.toast(f"{farmers_db.clear_failed(week)} failed message(s) will be retried on the next send.")
            st.rerun()
    ui.footer()
