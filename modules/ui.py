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
/* ===== PROFESSIONAL FONT: INTER ===== */

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], button, input, textarea {
    font-family: 'Inter', sans-serif !important;
}
/* ===== N-FAR GLOBAL THEME ===== */

:root {
    --gci-forest: #123D2B;
    --gci-green: #16834A;
    --gci-gold: #E9B83F;
    --gci-background: #F5F8F5;
    --gci-text: #26372E;
    --gci-muted: #66766B;
    --gci-border: #DCE7DE;
}

.stApp {
    background: var(--gci-background);
    color: var(--gci-text);
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

/* ===== SIDEBAR ===== */

[data-testid="stSidebar"] {
    background: var(--gci-forest);
    border-right: 1px solid #28543E;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #E5F0E8;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 8px;
}

/* ===== BRAND ===== */

.gci-brand {
    padding: .4rem 0 .8rem 0;
}

.gci-brand-title {
    font-weight: 800;
    font-size: 1.3rem;
    line-height: 1.25;
    color: var(--gci-forest);
}

.gci-brand-sub {
    font-size: .72rem;
    letter-spacing: .16em;
    text-transform: uppercase;
    color: var(--gci-muted);
    margin-top: .2rem;
}

.gci-stripe {
    height: 6px;
    width: 100px;
    border-radius: 99px;
    margin-bottom: .8rem;
    background: linear-gradient(
        90deg,
        #CE1126 0 33%,
        #FCD116 33% 66%,
        #16834A 66% 100%
    );
}

/* ===== PAGE HEADERS ===== */

.gci-header {
    margin-bottom: 1.4rem;
}

.gci-header h1 {
    font-size: 2.1rem;
    font-weight: 800;
    margin: 0;
    color: var(--gci-forest);
    letter-spacing: -.035em;
}

.gci-header p {
    color: var(--gci-muted);
    margin: .4rem 0 0 0;
    font-size: 1rem;
}

/* ===== CARDS ===== */

.gci-card {
    border: 1px solid var(--gci-border);
    border-radius: 16px;
    padding: 1.2rem;
    background: #FFFFFF;
    height: 100%;
    box-shadow: 0 3px 12px rgba(18, 61, 43, .05);
    transition: all .2s ease;
}

.gci-card:hover {
    border-color: #A8CBB3;
    box-shadow: 0 7px 20px rgba(18, 61, 43, .10);
    transform: translateY(-2px);
}

.gci-card h4 {
    margin: 0 0 .5rem 0;
    font-size: 1.05rem;
    color: var(--gci-forest);
}

.gci-card p {
    margin: 0;
    color: var(--gci-text);
    font-size: .93rem;
    line-height: 1.6;
}

/* ===== BADGES ===== */

.gci-badge {
    display: inline-block;
    padding: .2rem .7rem;
    border-radius: 99px;
    font-size: .78rem;
    font-weight: 700;
}

/* ===== ALERTS ===== */

.gci-alert {
    border-radius: 12px;
    padding: 1rem 1.1rem;
    margin-bottom: .8rem;
    border-left: 5px solid;
    box-shadow: 0 2px 8px rgba(0, 0, 0, .04);
}

.gci-alert b {
    font-size: 1rem;
}

.gci-alert small {
    color: var(--gci-muted);
}

/* ===== FORECAST DAYS ===== */

.gci-day {
    border: 1px solid var(--gci-border);
    border-radius: 14px;
    padding: .85rem .5rem;
    text-align: center;
    background: #FFFFFF;
    box-shadow: 0 2px 8px rgba(18, 61, 43, .04);
}

.gci-day .icon {
    font-size: 1.9rem;
}

.gci-day .name {
    font-weight: 700;
    color: var(--gci-forest);
}

.gci-day .t {
    font-variant-numeric: tabular-nums;
    color: var(--gci-text);
}

/* ===== BUTTONS ===== */

.stButton > button,
.stDownloadButton > button {
    background: var(--gci-green);
    color: #FFFFFF;
    border: 1px solid var(--gci-green);
    border-radius: 9px;
    font-weight: 650;
    padding: .45rem 1rem;
    transition: all .2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--gci-forest);
    color: #FFFFFF;
    border-color: var(--gci-forest);
}

/* ===== INPUTS ===== */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] > div,
.stNumberInput input {
    border-radius: 9px;
    border-color: var(--gci-border);
}

/* ===== TABS ===== */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: var(--gci-green);
}

/* ===== METRICS ===== */

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--gci-border);
    border-radius: 14px;
    padding: 1rem;
    box-shadow: 0 2px 8px rgba(18, 61, 43, .04);
}

[data-testid="stMetricLabel"] {
    color: var(--gci-muted);
}

[data-testid="stMetricValue"] {
    color: var(--gci-forest);
    font-weight: 800;
}

/* ===== EXPANDERS ===== */

[data-testid="stExpander"] {
    border: 1px solid var(--gci-border);
    border-radius: 12px;
    background: #FFFFFF;
}

/* ===== FOOTER ===== */

.gci-footer {
    margin-top: 2.5rem;
    padding-top: 1.2rem;
    border-top: 1px solid var(--gci-border);
    color: var(--gci-muted);
    font-size: .82rem;
    line-height: 1.6;
}

.gci-footer a {
    color: var(--gci-green);
    font-weight: 600;
}

/* ===== RESPONSIVE ===== */

@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
    }

    .gci-header h1 {
        font-size: 1.65rem;
    }
}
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
