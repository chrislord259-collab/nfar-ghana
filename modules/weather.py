"""WMO weather codes, descriptions and short summaries."""

from __future__ import annotations

CODES: dict[int, tuple[str, str]] = {
    0: ("Clear sky", "☀️"), 1: ("Mainly clear", "🌤️"), 2: ("Partly cloudy", "⛅"), 3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"), 48: ("Rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"), 53: ("Drizzle", "🌦️"), 55: ("Heavy drizzle", "🌧️"),
    56: ("Freezing drizzle", "🌧️"), 57: ("Freezing drizzle", "🌧️"),
    61: ("Light rain", "🌦️"), 63: ("Moderate rain", "🌧️"), 65: ("Heavy rain", "🌧️"),
    66: ("Freezing rain", "🌧️"), 67: ("Freezing rain", "🌧️"),
    71: ("Light snow", "🌨️"), 73: ("Snow", "🌨️"), 75: ("Heavy snow", "🌨️"), 77: ("Snow grains", "🌨️"),
    80: ("Light showers", "🌦️"), 81: ("Showers", "🌧️"), 82: ("Violent showers", "⛈️"),
    85: ("Snow showers", "🌨️"), 86: ("Snow showers", "🌨️"),
    95: ("Thunderstorm", "⛈️"), 96: ("Thunderstorm with hail", "⛈️"), 99: ("Severe thunderstorm with hail", "⛈️"),
}


def describe_weather(code: int | float | None) -> tuple[str, str]:
    """Return (label, icon) for a WMO weather code."""
    if code is None:
        return "Unknown", "❔"
    c = int(code)
    return CODES.get(c, (f"Code {c}", "❔"))


def is_thunderstorm(code: int | float) -> bool:
    return int(code) >= 95


def is_hail(code: int | float) -> bool:
    return int(code) in (96, 99)


def wind_direction(deg: float) -> str:
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[round((deg % 360) / 45) % 8]


def current_summary(current: dict) -> str:
    label, _ = describe_weather(current.get("weather_code"))
    return (
        f"{label}, {current.get('temperature', 0):.1f} °C (feels like {current.get('feels_like', 0):.0f} °C), "
        f"humidity {current.get('humidity', 0):.0f}%, wind {current.get('wind_speed', 0):.0f} km/h "
        f"from the {wind_direction(current.get('wind_direction', 0))}."
    )
