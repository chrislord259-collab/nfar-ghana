"""Temperature statistics and heat-risk bands."""

from __future__ import annotations

import pandas as pd

HEAT_BANDS = [
    {"Band": "Comfortable", "Max temperature": "below 32 °C", "Advice": "Normal outdoor activity."},
    {"Band": "Warm", "Max temperature": "32–34.9 °C", "Advice": "Drink water regularly; take breaks in the shade."},
    {"Band": "Hot", "Max temperature": "35–37.9 °C", "Advice": "Limit heavy work at midday; watch for heat exhaustion."},
    {"Band": "Very hot", "Max temperature": "38 °C and above", "Advice": "Avoid strenuous work 11:00–16:00; protect children, elderly and livestock."},
]


def heat_band(temp_max: float) -> str:
    if temp_max >= 38:
        return "Very hot"
    if temp_max >= 35:
        return "Hot"
    if temp_max >= 32:
        return "Warm"
    return "Comfortable"


def temperature_stats(days: pd.DataFrame) -> dict:
    hottest = days["temp_max"].idxmax()
    coolest = days["temp_min"].idxmin()
    return {
        "highest": float(days["temp_max"].max()),
        "highest_date": str(days.loc[hottest, "date"]),
        "lowest": float(days["temp_min"].min()),
        "lowest_date": str(days.loc[coolest, "date"]),
        "mean": float(days["temp_mean"].mean()),
        "feels_max": float(days["feels_max"].max()),
        "range": float((days["temp_max"] - days["temp_min"]).mean()),
        "trend": float(days["temp_max"].iloc[-1] - days["temp_max"].iloc[0]),
    }


def temperature_table(days: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Date": days["date"],
            "Max (°C)": days["temp_max"].round(1),
            "Min (°C)": days["temp_min"].round(1),
            "Mean (°C)": days["temp_mean"].round(1),
            "Feels-like max (°C)": days["feels_max"].round(1),
            "Feels-like min (°C)": days["feels_min"].round(1),
            "Heat band": [heat_band(t) for t in days["temp_max"]],
        }
    ).reset_index(drop=True)
