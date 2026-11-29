"""Styling, header, cards, alerts, footer and CSV downloads."""

from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from data.locations import Location, get_location

ACCRA = ZoneInfo("Africa/Accra")

LEVEL_COLORS = {
    "Low": ("#E7F4EC", "#006B3F"),
    "Moderate": ("#FFF6D6", "#8A6A00"),
    "High": ("#FDE3E5", "#A50E1F"),
}
OUTLOOK_COLORS = {
    "Favourable": ("#E7F4EC", "#006B3F"),
    "Caution": ("#FFF6D6", "#8A6A00"),
    "Unfavourable": ("#FDE3E5", "#A50E1F"),
    "Out of season": ("#EEF1EF", "#55625A"),
}

_CSS = """
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem;}
.gci-brand {padding: .25rem 0 .5rem 0;}
.gci-brand-title {font-weight: 800; font-size: 1.15rem; line-height: 1.25; color: #006B3F;}
.gci-brand-sub {font-size: .72rem; letter-spacing: .16em; text-transform: uppercase; color: #55625A; margin-top: .2rem;}
.gci-stripe {height: 6px; width: 88px; border-radius: 99px; margin-bottom: .6rem;
  background: linear-gradient(90deg, #CE1126 0 33%, #FCD116 33% 66%, #006B3F 66% 100%);}
.gci-header h1 {font-size: 2rem; font-weight: 800; margin: 0; color: #1B2A22;}
.gci-header p {color: #55625A; margin: .25rem 0 0 0;}
.gci-card {border: 1px solid #DCE5DF; border-radius: 14px; padding: 1rem 1.1rem; background: #FFFFFF; height: 100%;}
.gci-card h4 {margin: 0 0 .35rem 0; font-size: 1rem;}
.gci-card p {margin: 0; color: #3B4A42; font-size: .92rem;}
.gci-badge {display: inline-block; padding: .12rem .6rem; border-radius: 99px; font-size: .78rem; font-weight: 700;}
.gci-alert {border-radius: 12px; padding: .8rem 1rem; margin-bottom: .6rem; border-left: 6px solid;}
.gci-alert b {font-size: 1rem;}
.gci-alert small {color: #55625A;}
.gci-day {border: 1px solid #DCE5DF; border-radius: 14px; padding: .7rem .5rem; text-align: center; background: #FFFFFF;}
.gci-day .icon {font-size: 1.8rem;}
.gci-day .name {font-weight: 700;}
.gci-day .t {font-variant-numeric: tabular-nums;}
.gci-footer {margin-top: 2.5rem; padding-top: 1rem; border-top: 1px solid #DCE5DF; color: #55625A; font-size: .82rem;}
</style>
"""


def inject_css() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def now_accra() -> dt.datetime:
    return dt.datetime.now(ACCRA)


def accra_month() -> int:
    """Month index 0-11 in Ghana time."""
    return now_accra().month - 1


def active_location() -> Location:
    return get_location(st.session_state.get("location"))


def header(title: str, subtitle: str = "") -> None:
    st.markdown(
        f'<div class="gci-header"><div class="gci-stripe"></div><h1>{title}</h1>'
        + (f"<p>{subtitle}</p>" if subtitle else "")
        + "</div>",
        unsafe_allow_html=True,
    )
    st.write("")


def badge(text: str, palette: dict = LEVEL_COLORS) -> str:
    bg, fg = palette.get(text, ("#EEF1EF", "#55625A"))
    return f'<span class="gci-badge" style="background:{bg};color:{fg}">{text}</span>'


def card(title: str, body: str, tag: str = "", palette: dict = LEVEL_COLORS) -> None:
    st.markdown(
        f'<div class="gci-card"><h4>{title} {badge(tag, palette) if tag else ""}</h4><p>{body}</p></div>',
        unsafe_allow_html=True,
    )


def day_label(iso: str) -> str:
    return dt.date.fromisoformat(iso[:10]).strftime("%a %d %b")


def alert_box(alert) -> None:
    bg, fg = LEVEL_COLORS[alert.level]
    dates = ", ".join(dt.date.fromisoformat(d[:10]).strftime("%a %d") for d in alert.dates[:7])
    st.markdown(
        f'<div class="gci-alert" style="background:{bg};border-color:{fg}">'
        f'<b style="color:{fg}">{alert.level}: {alert.hazard}</b><br>{alert.message}<br>'
        f"<small>Days: {dates} · Threshold: {alert.threshold}</small></div>",
        unsafe_allow_html=True,
    )


def alerts_section(alerts: list) -> None:
    if not alerts:
        st.success("No alerts for the next 7 days at the indicative thresholds.")
        return
    for a in alerts:
        alert_box(a)


def forecast_strip(days: pd.DataFrame) -> None:
    from modules.weather import describe_weather

    cols = st.columns(len(days))
    for col, (_, d) in zip(cols, days.iterrows()):
        label, icon = describe_weather(d["weather_code"])
        with col:
            st.markdown(
                f'<div class="gci-day" title="{label}"><div class="name">{dt.date.fromisoformat(d["date"]).strftime("%a")}</div>'
                f'<div class="icon">{icon}</div>'
                f'<div class="t"><b>{d["temp_max"]:.0f}°</b> / {d["temp_min"]:.0f}°</div>'
                f'<div class="t" style="color:#1F6FB2">{d["rain"]:.1f} mm</div>'
                f'<div style="font-size:.75rem;color:#55625A">{d["rain_probability"]:.0f}%</div></div>',
                unsafe_allow_html=True,
            )


def show_error(err: Exception) -> None:
    st.error(f"⚠️ {err}")
    st.caption("Tip: check your internet connection, then click **🔄 Refresh data** in the sidebar.")


def csv_download(df: pd.DataFrame, filename: str, label: str = "⬇️ Download CSV") -> None:
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), file_name=filename, mime="text/csv")


def footer() -> None:
    st.markdown(
        '<div class="gci-footer">Weather data: <a href="https://open-meteo.com/" target="_blank">Open-Meteo</a> '
        "(CC BY 4.0), historical data ERA5 / ERA5-Land (ECMWF, Copernicus). "
        "Alerts and advice are <b>indicative only</b> and are not official warnings. "
        "Always follow the Ghana Meteorological Agency (GMet) and NADMO.</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------- farmer services helpers


def ai_setup_notice() -> None:
    st.warning(
        "🤖 **AI is not set up yet.** Copy `.env.example` to `.env`, paste your free Google Gemini key "
        "(https://aistudio.google.com/apikey) into `AI_API_KEY`, then restart the app. See README → *Set up AI*."
    )


def language_picker(label: str, default: str, key: str) -> str:
    from modules.languages import LANGUAGE_IDS, language_label

    return st.selectbox(
        label,
        LANGUAGE_IDS,
        index=LANGUAGE_IDS.index(default) if default in LANGUAGE_IDS else 0,
        format_func=language_label,
        key=key,
    )


@st.cache_data(show_spinner=False, max_entries=60, ttl=86400)
def _speak(text: str, language: str) -> tuple[bytes, str]:
    from modules import ai

    return ai.speak(text, language)


def listen_button(text: str, language: str, key: str, label: str | None = None) -> None:
    """Button that reads `text` aloud in `language` with the AI voice and shows an audio player."""
    from modules import ai

    store = f"_audio_{key}"
    if st.button(label or f"🔊 Listen in {language}", key=f"btn_{key}"):
        with st.spinner(f"Recording the message in {language}…"):
            try:
                st.session_state[store] = (text, language, *_speak(text, language))
            except ai.AIError as err:
                st.session_state.pop(store, None)
                st.error(str(err))
    saved = st.session_state.get(store)
    if saved and saved[0] == text and saved[1] == language:
        st.audio(saved[2], format=saved[3])
        st.caption("AI voices for Ghanaian languages can mispronounce words. Have a native speaker check before sharing widely.")


def farm_context(loc: Location):
    """(FarmContext for AI prompts, WeekSummary or None) for the active location."""
    from data.locations import season_for
    from modules import ai
    from modules.agriculture import summarize_week
    from modules.api import WeatherServiceError
    from modules.data_service import get_forecast

    season = season_for(loc.rainfall_pattern, accra_month()).name
    try:
        week = summarize_week(get_forecast(loc.name)["daily"])
        weather = ai.weather_summary(week)
    except WeatherServiceError:
        week, weather = None, ""
    return ai.FarmContext(loc.label, loc.zone, season, weather), week
