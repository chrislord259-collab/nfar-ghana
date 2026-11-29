"""Historical climate analysis (Open-Meteo ERA5). Uses history only, never forecasts."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from data.locations import MONTHS, is_rainy_season
from modules.analytics import cv, linear_trend, longest_dry_spell, mean, std

BASELINE = (1991, 2020)


@dataclass
class ClimateSummary:
    years: pd.DataFrame
    months: pd.DataFrame
    baseline_rain: float
    baseline_temp: float
    rain_trend_per_decade: float
    temp_trend_per_decade: float
    rain_cv: float
    rain_std: float
    wettest_year: dict
    driest_year: dict
    warmest_year: dict
    first_year: int
    last_year: int


def rain_category(z: float) -> str:
    if z <= -1.5:
        return "Very dry"
    if z <= -0.75:
        return "Dry"
    if z >= 1.5:
        return "Very wet"
    if z >= 0.75:
        return "Wet"
    return "Normal"


def analyze_climate(history: pd.DataFrame, pattern: str) -> ClimateSummary:
    df = history.copy()
    dates = pd.to_datetime(df["date"])
    df["year"] = dates.dt.year
    df["month"] = dates.dt.month - 1

    rows = []
    for year, ds in df.groupby("year"):
        if len(ds) < 360:
            continue  # skip incomplete years
        rain = ds["rain"].dropna()
        rainy = ds[[is_rainy_season(pattern, int(m)) for m in ds["month"]]]["rain"].fillna(0)
        rows.append(
            {
                "year": int(year),
                "rain": float(rain.sum()),
                "temp_mean": float(ds["temp_mean"].mean()),
                "temp_max": float(ds["temp_max"].max()),
                "heavy_days": int((rain >= 50).sum()),
                "wettest_day": float(rain.max()) if len(rain) else 0.0,
                "longest_rainy_season_dry_spell": longest_dry_spell(rainy),
            }
        )
    years = pd.DataFrame(rows)
    if years.empty:
        raise ValueError("Not enough historical data to analyse the climate.")
    years = years.sort_values("year").reset_index(drop=True)

    base = years[(years["year"] >= BASELINE[0]) & (years["year"] <= BASELINE[1])]
    base_set = base if len(base) >= 10 else years
    baseline_rain = mean(base_set["rain"])
    baseline_temp = mean(base_set["temp_mean"])
    rain_sd = std(base_set["rain"])

    years["rain_anomaly"] = years["rain"] - baseline_rain
    years["rain_anomaly_pct"] = (years["rain_anomaly"] / baseline_rain * 100) if baseline_rain else 0.0
    years["temp_anomaly"] = years["temp_mean"] - baseline_temp
    years["category"] = [rain_category((r - baseline_rain) / rain_sd if rain_sd else 0.0) for r in years["rain"]]

    monthly_rain = df.groupby(["year", "month"])["rain"].sum(min_count=1).groupby("month").mean()
    month_rows = []
    for m, label in enumerate(MONTHS):
        md = df[df["month"] == m]
        month_rows.append(
            {
                "month": label,
                "rain": float(monthly_rain.get(m, 0.0)),
                "temp_mean": float(md["temp_mean"].mean()),
                "temp_max": float(md["temp_max"].mean()),
                "temp_min": float(md["temp_min"].mean()),
            }
        )
    months = pd.DataFrame(month_rows)

    xs = list(years["year"].astype(float))
    return ClimateSummary(
        years=years,
        months=months,
        baseline_rain=baseline_rain,
        baseline_temp=baseline_temp,
        rain_trend_per_decade=linear_trend(xs, list(years["rain"]))[0] * 10,
        temp_trend_per_decade=linear_trend(xs, list(years["temp_mean"]))[0] * 10,
        rain_cv=cv(years["rain"]),
        rain_std=std(years["rain"]),
        wettest_year=years.loc[years["rain"].idxmax()].to_dict(),
        driest_year=years.loc[years["rain"].idxmin()].to_dict(),
        warmest_year=years.loc[years["temp_mean"].idxmax()].to_dict(),
        first_year=int(years["year"].iloc[0]),
        last_year=int(years["year"].iloc[-1]),
    )
