"""Rainfall statistics, tables and location comparison."""

from __future__ import annotations

import pandas as pd

from modules.analytics import longest_dry_spell


def rainfall_stats(days: pd.DataFrame) -> dict:
    rain = days["rain"]
    wettest_idx = rain.idxmax() if len(rain) else None
    return {
        "total": float(rain.sum()),
        "highest": float(rain.max()) if len(rain) else 0.0,
        "wettest_day": str(days.loc[wettest_idx, "date"]) if wettest_idx is not None else "",
        "average": float(rain.mean()) if len(rain) else 0.0,
        "rainy_days": int((rain >= 1).sum()),
        "avg_probability": float(days["rain_probability"].mean()) if len(rain) else 0.0,
        "dry_spell": longest_dry_spell(rain),
    }


def rainfall_table(days: pd.DataFrame) -> pd.DataFrame:
    total = float(days["rain"].sum())
    out = pd.DataFrame(
        {
            "Date": days["date"],
            "Rain (mm)": days["rain"].round(1),
            "Cumulative (mm)": days["rain"].cumsum().round(1),
            "Share of week (%)": (days["rain"] / total * 100).round(1) if total > 0 else 0.0,
            "Rain probability (%)": days["rain_probability"].round(0),
            "Rain hours": days["rain_hours"].round(1),
        }
    )
    return out.reset_index(drop=True)


def comparison_table(forecasts: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for name, days in forecasts.items():
        s = rainfall_stats(days)
        rows.append(
            {
                "Location": name,
                "7-day total (mm)": round(s["total"], 1),
                "Wettest day (mm)": round(s["highest"], 1),
                "Rainy days": s["rainy_days"],
                "Avg probability (%)": round(s["avg_probability"]),
                "Longest dry spell (days)": s["dry_spell"],
            }
        )
    return pd.DataFrame(rows).sort_values("7-day total (mm)", ascending=False).reset_index(drop=True)
