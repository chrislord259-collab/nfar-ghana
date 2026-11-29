"""Indicative alert thresholds and Low / Moderate / High levels.

These are screening thresholds only, NOT official Ghana Meteorological Agency (GMet) warning criteria.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from modules.analytics import longest_dry_spell
from modules.weather import is_hail, is_thunderstorm

LEVEL_RANK = {"Low": 0, "Moderate": 1, "High": 2}

THRESHOLDS = {
    "heavy_rain_day": {"moderate": 30, "high": 50, "unit": "mm/day"},
    "rain_week": {"moderate": 100, "high": 150, "unit": "mm/7 days"},
    "heat": {"moderate": 35, "high": 38, "unit": "°C max"},
    "feels_like": {"moderate": 40, "high": 45, "unit": "°C feels-like"},
    "gusts": {"moderate": 40, "high": 60, "unit": "km/h gusts"},
    "uv": {"moderate": 8, "high": 11, "unit": "UV index"},
    "dry_spell": {"moderate": 5, "high": 7, "unit": "days < 1 mm (rainy season)"},
}

THRESHOLD_ROWS = [
    {"Hazard": "Heavy rainfall (one day)", "Moderate": "≥ 30 mm", "High": "≥ 50 mm", "Why it matters": "Flash-flood and erosion risk"},
    {"Hazard": "Rainfall (7-day total)", "Moderate": "≥ 100 mm", "High": "≥ 150 mm", "Why it matters": "Waterlogging and flooding"},
    {"Hazard": "Thunderstorm", "Moderate": "Thunderstorm code", "High": "Thunderstorm with hail", "Why it matters": "Lightning, gusts, hail"},
    {"Hazard": "Heat (max temperature)", "Moderate": "≥ 35 °C", "High": "≥ 38 °C", "Why it matters": "Heat stress for people, crops, livestock"},
    {"Hazard": "Heat (feels-like)", "Moderate": "≥ 40 °C", "High": "≥ 45 °C", "Why it matters": "Humid heat"},
    {"Hazard": "Strong wind gusts", "Moderate": "≥ 40 km/h", "High": "≥ 60 km/h", "Why it matters": "Lodging of crops, roof damage"},
    {"Hazard": "UV index", "Moderate": "≥ 8", "High": "≥ 11", "Why it matters": "Sunburn risk outdoors"},
    {"Hazard": "Dry spell (rainy season)", "Moderate": "≥ 5 days < 1 mm", "High": "≥ 7 days < 1 mm", "Why it matters": "Moisture stress for young crops"},
]


@dataclass
class Alert:
    id: str
    hazard: str
    level: str  # "Moderate" or "High"
    message: str
    dates: list[str] = field(default_factory=list)
    threshold: str = ""


def grade(value: float, t: dict) -> str:
    if value >= t["high"]:
        return "High"
    if value >= t["moderate"]:
        return "Moderate"
    return "Low"


def max_level(levels: list[str]) -> str:
    best = "Low"
    for lvl in levels:
        if LEVEL_RANK[lvl] > LEVEL_RANK[best]:
            best = lvl
    return best


def _daily_alert(days: pd.DataFrame, id_: str, hazard: str, column: str, t: dict, describe) -> Alert | None:
    hits = days[[grade(v, t) != "Low" for v in days[column]]]
    if hits.empty:
        return None
    peak = float(hits[column].max())
    return Alert(
        id=id_,
        hazard=hazard,
        level=grade(peak, t),
        message=describe(peak),
        dates=list(hits["date"]),
        threshold=f"Moderate ≥ {t['moderate']}, High ≥ {t['high']} {t['unit']}",
    )


def evaluate_alerts(days: pd.DataFrame, rainy_season: bool) -> list[Alert]:
    """Evaluate all alerts for a 7-day forecast (DataFrame from modules.api.parse_forecast)."""
    alerts: list[Alert | None] = []
    T = THRESHOLDS
    alerts.append(_daily_alert(days, "heavy-rain", "Heavy rainfall", "rain", T["heavy_rain_day"], lambda p:
        f"Up to {p:.0f} mm of rain in a day. Watch for flash floods, clear drains and avoid flooded roads."))

    week_rain = float(days["rain"].sum())
    week_level = grade(week_rain, T["rain_week"])
    if week_level != "Low":
        alerts.append(Alert(
            "rain-week", "High weekly rainfall", week_level,
            f"{week_rain:.0f} mm expected over 7 days. Risk of waterlogging in low-lying fields.",
            list(days["date"]),
            f"Moderate ≥ {T['rain_week']['moderate']}, High ≥ {T['rain_week']['high']} mm/7 days",
        ))

    storms = days[[is_thunderstorm(c) for c in days["weather_code"]]]
    if not storms.empty:
        hail = any(is_hail(c) for c in storms["weather_code"])
        alerts.append(Alert(
            "thunderstorm",
            "Thunderstorm with hail" if hail else "Thunderstorm",
            "High" if hail else "Moderate",
            "Thunderstorms with possible hail. Secure loose items and shelter livestock." if hail
            else "Thunderstorms likely. Stay indoors during lightning and unplug electrical equipment.",
            list(storms["date"]),
            "Moderate: thunderstorm, High: thunderstorm with hail",
        ))

    alerts.append(_daily_alert(days, "heat", "Heat", "temp_max", T["heat"], lambda p:
        f"Maximum temperature up to {p:.1f} °C. Drink water often and avoid heavy work at midday."))
    alerts.append(_daily_alert(days, "feels-like", "Humid heat", "feels_max", T["feels_like"], lambda p:
        f"It may feel like {p:.0f} °C. Rest in the shade; check on children and the elderly."))
    alerts.append(_daily_alert(days, "wind", "Strong wind gusts", "gust_max", T["gusts"], lambda p:
        f"Gusts up to {p:.0f} km/h. Tall crops may lodge; secure roofs and structures."))
    alerts.append(_daily_alert(days, "uv", "High UV", "uv_max", T["uv"], lambda p:
        f"UV index up to {p:.0f}. Cover up and use shade between 11:00 and 15:00."))

    if rainy_season:
        spell = longest_dry_spell(days["rain"])
        lvl = grade(spell, T["dry_spell"])
        if lvl != "Low":
            alerts.append(Alert(
                "dry-spell", "Dry spell", lvl,
                f"{spell} consecutive days with under 1 mm of rain during the rainy season. "
                "Young crops may suffer moisture stress.",
                list(days.loc[days["rain"] < 1, "date"]),
                f"Moderate ≥ {T['dry_spell']['moderate']}, High ≥ {T['dry_spell']['high']} days",
            ))

    found = [a for a in alerts if a is not None]
    return sorted(found, key=lambda a: -LEVEL_RANK[a.level])


def overall_level(alerts: list[Alert]) -> str:
    return max_level([a.level for a in alerts])
