"""Crops, weather advisories, planting outlook, risk assessment and farmer messages."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

import pandas as pd

from data.locations import Location, is_rainy_season
from modules.alerts import THRESHOLDS
from modules.analytics import longest_dry_spell, maximum, mean, total
from modules.weather import is_hail, is_thunderstorm

SOUTH = ["Coastal Savannah", "Rainforest", "Deciduous Forest", "Transition"]
NORTH = ["Guinea Savannah", "Sudan Savannah"]
ALL = SOUTH + NORTH


@dataclass(frozen=True)
class Crop:
    name: str
    icon: str
    zones: tuple[str, ...]
    temp_range: tuple[float, float]  # comfortable daily max (°C)
    heat_stress: float  # daily max above which heat stress is likely (°C)
    weekly_water: tuple[float, float]  # indicative weekly water need during establishment (mm)
    planting_months: dict  # {"Bimodal": [0-11], "Unimodal": [0-11]}
    waterlogging_tolerance: str  # Low | Medium | High
    drought_tolerance: str  # Low | Medium | High


def _c(name, icon, zones, tr, hs, ww, bi, uni, wl, dr) -> Crop:
    return Crop(name, icon, tuple(zones), tr, hs, ww, {"Bimodal": bi, "Unimodal": uni}, wl, dr)


CROPS: list[Crop] = [
    _c("Maize", "🌽", ALL, (25, 33), 35, (25, 50), [2, 3, 4, 7, 8], [4, 5, 6], "Low", "Medium"),
    _c("Rice", "🌾", ALL, (25, 34), 36, (40, 80), [3, 4, 5], [5, 6, 7], "High", "Low"),
    _c("Sorghum", "🌾", NORTH + ["Transition"], (26, 36), 39, (15, 40), [3, 4], [5, 6], "Low", "High"),
    _c("Millet", "🌾", NORTH, (27, 37), 40, (12, 35), [3, 4], [4, 5, 6], "Low", "High"),
    _c("Cassava", "🥔", SOUTH + ["Guinea Savannah"], (25, 34), 37, (15, 40), [2, 3, 4, 8, 9], [4, 5, 6], "Low", "High"),
    _c("Yam", "🍠", ["Transition", "Deciduous Forest", "Guinea Savannah"], (25, 33), 35, (20, 40), [1, 2, 3], [2, 3, 4], "Low", "Medium"),
    _c("Cocoa", "🍫", ["Rainforest", "Deciduous Forest"], (24, 32), 33, (30, 60), [4, 5, 8, 9], [], "Medium", "Low"),
    _c("Groundnut", "🥜", NORTH + ["Transition", "Coastal Savannah"], (25, 34), 36, (15, 35), [3, 4, 7, 8], [5, 6], "Low", "Medium"),
    _c("Cowpea", "🫘", NORTH + ["Transition", "Coastal Savannah"], (25, 35), 37, (12, 30), [3, 4, 8], [6, 7], "Low", "High"),
    _c("Soybean", "🌱", NORTH + ["Transition"], (25, 33), 35, (20, 45), [4, 5, 8], [5, 6], "Low", "Medium"),
    _c("Tomato", "🍅", ALL, (21, 30), 32, (20, 40), [8, 9, 10], [9, 10], "Low", "Low"),
]


@dataclass
class WeekSummary:
    total_rain: float
    max_day_rain: float
    rainy_days: int
    dry_spell: int
    mean_max: float
    hottest: float
    hot_days: int
    max_gust: float
    storms: int
    hail: bool
    et0: float
    water_balance: float


def summarize_week(days: pd.DataFrame) -> WeekSummary:
    rain = list(days["rain"])
    et0 = total(days["et0"])
    total_rain = total(rain)
    return WeekSummary(
        total_rain=total_rain,
        max_day_rain=maximum(rain),
        rainy_days=sum(1 for r in rain if r >= 1),
        dry_spell=longest_dry_spell(rain),
        mean_max=mean(days["temp_max"]),
        hottest=maximum(days["temp_max"]),
        hot_days=int((days["temp_max"] >= THRESHOLDS["heat"]["moderate"]).sum()),
        max_gust=maximum(days["gust_max"]),
        storms=sum(1 for c in days["weather_code"] if is_thunderstorm(c)),
        hail=any(is_hail(c) for c in days["weather_code"]),
        et0=et0,
        water_balance=total_rain - et0,
    )


@dataclass
class CropOutlook:
    crop: Crop
    outlook: str  # Favourable | Caution | Unfavourable | Out of season
    reasons: list[str]
    suited_to_zone: bool
    in_window: bool


def planting_outlook(crop: Crop, loc: Location, week: WeekSummary, month: int) -> CropOutlook:
    reasons: list[str] = []
    suited = loc.zone in crop.zones
    in_window = month in crop.planting_months[loc.rainfall_pattern]
    problems = severe = 0

    if not suited:
        reasons.append(f"Not commonly grown in the {loc.zone} zone.")

    w_min, w_max = crop.weekly_water
    r = week.total_rain
    if r < w_min * 0.5 and crop.drought_tolerance != "High":
        severe += 1
        reasons.append(f"Only {r:.0f} mm of rain expected; needs about {w_min:g}–{w_max:g} mm a week.")
    elif r < w_min:
        problems += 1
        reasons.append(f"Rain ({r:.0f} mm) is below the {w_min:g}–{w_max:g} mm a week it prefers.")
    elif r > w_max * 1.8 and crop.waterlogging_tolerance == "Low":
        severe += 1
        reasons.append(f"{r:.0f} mm of rain may waterlog seedlings; it tolerates waterlogging poorly.")
    elif r > w_max * 1.3 and crop.waterlogging_tolerance != "High":
        problems += 1
        reasons.append(f"Rain ({r:.0f} mm) is above its {w_min:g}–{w_max:g} mm a week.")
    else:
        reasons.append(f"Rain ({r:.0f} mm) suits its {w_min:g}–{w_max:g} mm a week.")

    if week.hottest >= crop.heat_stress + 2:
        severe += 1
        reasons.append(f"Temperatures up to {week.hottest:.1f} °C exceed its {crop.heat_stress:g} °C heat-stress level.")
    elif week.hottest >= crop.heat_stress:
        problems += 1
        reasons.append(f"Temperatures up to {week.hottest:.1f} °C reach its heat-stress level.")
    elif crop.temp_range[0] - 2 <= week.mean_max <= crop.temp_range[1]:
        reasons.append(f"Daytime highs around {week.mean_max:.0f} °C are comfortable for it.")

    if week.dry_spell >= THRESHOLDS["dry_spell"]["moderate"] and crop.drought_tolerance == "Low":
        problems += 1
        reasons.append(f"A {week.dry_spell}-day dry spell would stress newly planted {crop.name.lower()}.")
    if week.hail:
        problems += 1
        reasons.append("Hail is possible, which can damage seedlings.")

    if not in_window:
        outlook = "Out of season"
        reasons.insert(0, "Outside the usual planting window for this rainfall pattern.")
    elif severe > 0 or not suited:
        outlook = "Unfavourable"
    elif problems > 0:
        outlook = "Caution"
    else:
        outlook = "Favourable"
    return CropOutlook(crop, outlook, reasons, suited, in_window)


@dataclass
class Risk:
    name: str
    level: str
    detail: str


def assess_risks(week: WeekSummary, rainy_season: bool) -> list[Risk]:
    if rainy_season and (week.dry_spell >= 7 or week.water_balance < -30):
        drought = "High"
    elif rainy_season and (week.dry_spell >= 5 or week.water_balance < -15):
        drought = "Moderate"
    else:
        drought = "Low"

    if week.total_rain >= 150 or week.max_day_rain >= 50:
        excess = "High"
    elif week.total_rain >= 100 or week.max_day_rain >= 30:
        excess = "Moderate"
    else:
        excess = "Low"

    heat = "High" if week.hottest >= 38 else "Moderate" if week.hottest >= 35 else "Low"

    if week.hail or week.max_gust >= 60:
        damage = "High"
    elif week.storms > 0 or week.max_gust >= 40:
        damage = "Moderate"
    else:
        damage = "Low"

    return [
        Risk("Drought", drought,
             f"Longest dry spell {week.dry_spell} days; rain minus evaporation {week.water_balance:.0f} mm."
             if rainy_season else f"Dry season: low rain is normal. Water balance {week.water_balance:.0f} mm."),
        Risk("Excess rain", excess, f"{week.total_rain:.0f} mm this week, wettest day {week.max_day_rain:.0f} mm."),
        Risk("Heat", heat, f"Hottest day {week.hottest:.1f} °C; {week.hot_days} day(s) at or above 35 °C."),
        Risk("Crop damage", damage,
             f"Strongest gust {week.max_gust:.0f} km/h; {week.storms} thunderstorm day(s)"
             + (", hail possible." if week.hail else ".")),
    ]


def _day_name(iso: str) -> str:
    return dt.date.fromisoformat(iso[:10]).strftime("%a")


def advisories(days: pd.DataFrame, week: WeekSummary, rainy_season: bool) -> list[str]:
    out: list[str] = []
    heavy = days[days["rain"] >= THRESHOLDS["heavy_rain_day"]["moderate"]]
    if not heavy.empty:
        out.append(
            f"Heavy rain expected on {', '.join(_day_name(d) for d in heavy['date'])}. "
            "Clear drains and furrows, and delay fertiliser or spraying until after the rain."
        )
    spray = days[(days["rain"] < 1) & (days["rain_probability"] < 40) & (days["wind_max"] < 15)]
    if not spray.empty:
        out.append(f"Good spraying windows (dry, light wind): {', '.join(_day_name(d) for d in spray['date'])}.")
    if rainy_season and week.dry_spell >= THRESHOLDS["dry_spell"]["moderate"]:
        out.append("A dry spell is likely. Mulch around plants, irrigate seedlings in the evening and postpone new planting.")
    if rainy_season and week.total_rain >= 25 and week.dry_spell < 5 and week.max_day_rain < 50:
        out.append("Soil moisture should be good for planting and fertiliser application this week.")
    if not rainy_season and week.total_rain < 10:
        out.append("Dry conditions favour harvesting, drying and storing grain. Prepare land and repair irrigation ahead of the rains.")
    if week.hot_days > 0:
        out.append("Hot days ahead. Water livestock often, provide shade, and do field work early morning or late afternoon.")
    if week.max_gust >= THRESHOLDS["gusts"]["moderate"] or week.storms > 0:
        out.append("Stormy weather possible. Stake tall crops such as maize and plantain, and secure poultry houses.")
    if not out:
        out.append("No significant weather concerns this week. Continue normal farm operations.")
    return out


def farmer_messages(loc: Location, week: WeekSummary, rainy_season: bool) -> list[str]:
    p = loc.name
    msgs: list[str] = []
    if week.max_day_rain >= 30:
        msgs.append(f"{p}: Heavy rain this week (up to {week.max_day_rain:.0f} mm/day). Clear drains, don't apply fertiliser before rain.")
    elif rainy_season and week.total_rain >= 25:
        msgs.append(f"{p}: Good rains expected ({week.total_rain:.0f} mm). Good time to plant and weed.")
    if rainy_season and week.dry_spell >= 5:
        msgs.append(f"{p}: Up to {week.dry_spell} dry days ahead. Mulch and water young crops; delay planting.")
    if week.hottest >= 35:
        msgs.append(f"{p}: Very hot ({week.hottest:.0f}°C). Work early, give animals water and shade.")
    if week.storms > 0:
        msgs.append(f"{p}: Thunderstorms possible. Shelter during lightning, secure roofs and animals.")
    if not rainy_season and week.total_rain < 10:
        msgs.append(f"{p}: Dry week. Good for harvesting and drying grain. Store produce off the ground.")
    if not msgs:
        msgs.append(f"{p}: Normal weather this week. Continue farm work as planned.")
    return msgs


def rainy_season_now(loc: Location, month: int) -> bool:
    return is_rainy_season(loc.rainfall_pattern, month)
