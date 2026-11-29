"""Open-Meteo client: timeouts, retries, validation and friendly error messages (no API key needed)."""

from __future__ import annotations

import datetime as dt
import math
import time
from typing import Any

import pandas as pd
import requests

from data.locations import Location

FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
TIMEZONE = "Africa/Accra"
HISTORY_START = "1991-01-01"

CURRENT_VARS = [
    "temperature_2m", "relative_humidity_2m", "apparent_temperature", "precipitation", "weather_code",
    "cloud_cover", "wind_speed_10m", "wind_direction_10m", "wind_gusts_10m", "is_day",
]
DAILY_VARS = [
    "weather_code", "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
    "apparent_temperature_max", "apparent_temperature_min", "precipitation_sum",
    "precipitation_probability_max", "precipitation_hours", "wind_speed_10m_max", "wind_gusts_10m_max",
    "uv_index_max", "et0_fao_evapotranspiration", "sunrise", "sunset",
]

# Open-Meteo name -> column name used throughout the app
DAILY_COLUMNS = {
    "weather_code": "weather_code",
    "temperature_2m_max": "temp_max",
    "temperature_2m_min": "temp_min",
    "temperature_2m_mean": "temp_mean",
    "apparent_temperature_max": "feels_max",
    "apparent_temperature_min": "feels_min",
    "precipitation_sum": "rain",
    "precipitation_probability_max": "rain_probability",
    "precipitation_hours": "rain_hours",
    "wind_speed_10m_max": "wind_max",
    "wind_gusts_10m_max": "gust_max",
    "uv_index_max": "uv_max",
    "et0_fao_evapotranspiration": "et0",
}


class WeatherServiceError(Exception):
    """A problem with the weather service, with a message that is safe to show to users."""


def _get_json(url: str, params: dict[str, Any], timeout: float = 20, retries: int = 2) -> Any:
    last_error: Exception | None = None
    for attempt in range(retries + 1):
        try:
            res = requests.get(url, params=params, timeout=timeout)
            if res.status_code == 429:
                raise WeatherServiceError(
                    "The request limit has been reached for the free weather service. "
                    "Please wait a few minutes and try again."
                )
            if res.status_code == 400:
                try:
                    reason = res.json().get("reason", "invalid request")
                except ValueError:
                    reason = "invalid request"
                raise WeatherServiceError(f"The weather service rejected the request: {reason}.")
            res.raise_for_status()
            return res.json()
        except WeatherServiceError:
            raise
        except (requests.RequestException, ValueError) as err:
            last_error = err
            if attempt < retries:
                time.sleep(0.8 * 2 ** attempt)
    if isinstance(last_error, requests.Timeout):
        raise WeatherServiceError(
            "The weather service took too long to respond. Check your connection and click Refresh data."
        )
    raise WeatherServiceError(
        "Could not connect to the Open-Meteo weather service. "
        "Check your internet connection, then click Refresh data."
    )


def _num(v: Any, fallback: float = 0.0) -> float:
    if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
        return float(v)
    return fallback


def parse_forecast(raw: Any) -> dict[str, Any]:
    """Turn an Open-Meteo forecast response into {"current": dict, "daily": DataFrame}."""
    if not isinstance(raw, dict) or "current" not in raw or "daily" not in raw:
        raise WeatherServiceError("The weather service returned incomplete data. Please refresh.")
    daily_raw = raw["daily"] or {}
    times = daily_raw.get("time")
    if not isinstance(times, list) or not times:
        raise WeatherServiceError("The weather service returned incomplete data. Please refresh.")

    def col(key: str) -> list:
        v = daily_raw.get(key)
        return v if isinstance(v, list) else []

    rows = []
    for i, date in enumerate(times):
        row: dict[str, Any] = {"date": str(date)}
        for api_key, name in DAILY_COLUMNS.items():
            values = col(api_key)
            row[name] = _num(values[i] if i < len(values) else None, math.nan)
        if math.isnan(row["temp_mean"]):
            row["temp_mean"] = (_num(row["temp_max"]) + _num(row["temp_min"])) / 2
        for k in list(row):
            if k != "date" and isinstance(row[k], float) and math.isnan(row[k]):
                row[k] = 0.0
        row["weather_code"] = int(row["weather_code"])
        sunrise, sunset = col("sunrise"), col("sunset")
        row["sunrise"] = str(sunrise[i]) if i < len(sunrise) and sunrise[i] else ""
        row["sunset"] = str(sunset[i]) if i < len(sunset) and sunset[i] else ""
        rows.append(row)

    c = raw["current"] or {}
    current = {
        "time": str(c.get("time", "")),
        "temperature": _num(c.get("temperature_2m")),
        "humidity": _num(c.get("relative_humidity_2m")),
        "feels_like": _num(c.get("apparent_temperature")),
        "precipitation": _num(c.get("precipitation")),
        "weather_code": int(_num(c.get("weather_code"))),
        "cloud_cover": _num(c.get("cloud_cover")),
        "wind_speed": _num(c.get("wind_speed_10m")),
        "wind_direction": _num(c.get("wind_direction_10m")),
        "wind_gusts": _num(c.get("wind_gusts_10m")),
        "is_day": _num(c.get("is_day")) == 1,
    }
    return {"current": current, "daily": pd.DataFrame(rows)}


def _forecast_params(locs: list[Location]) -> dict[str, str]:
    return {
        "latitude": ",".join(str(l.latitude) for l in locs),
        "longitude": ",".join(str(l.longitude) for l in locs),
        "current": ",".join(CURRENT_VARS),
        "daily": ",".join(DAILY_VARS),
        "timezone": TIMEZONE,
        "forecast_days": "7",
    }


def fetch_forecast(loc: Location) -> dict[str, Any]:
    return parse_forecast(_get_json(FORECAST_URL, _forecast_params([loc])))


def fetch_forecasts(locs: list[Location]) -> list[dict[str, Any]]:
    """One request for several locations (used by the comparison charts)."""
    if not locs:
        return []
    raw = _get_json(FORECAST_URL, _forecast_params(locs))
    items = raw if isinstance(raw, list) else [raw]
    return [parse_forecast(r) for r in items]


def history_end_date(today: dt.date | None = None) -> str:
    today = today or dt.date.today()
    return f"{today.year - 1}-12-31"


def parse_history(raw: Any) -> pd.DataFrame:
    daily = raw.get("daily") if isinstance(raw, dict) else None
    if not isinstance(daily, dict) or not isinstance(daily.get("time"), list):
        raise WeatherServiceError("The historical climate service returned incomplete data. Please refresh.")
    df = pd.DataFrame(
        {
            "date": daily["time"],
            "temp_mean": daily.get("temperature_2m_mean"),
            "temp_max": daily.get("temperature_2m_max"),
            "temp_min": daily.get("temperature_2m_min"),
            "rain": daily.get("precipitation_sum"),
        }
    )
    for c in ("temp_mean", "temp_max", "temp_min", "rain"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def fetch_history(loc: Location) -> pd.DataFrame:
    params = {
        "latitude": str(loc.latitude),
        "longitude": str(loc.longitude),
        "start_date": HISTORY_START,
        "end_date": history_end_date(),
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": TIMEZONE,
    }
    return parse_history(_get_json(ARCHIVE_URL, params, timeout=60))
