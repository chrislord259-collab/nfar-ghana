import pandas as pd

from modules.analytics import cv, linear_trend, longest_dry_spell
from modules.api import parse_forecast
from modules.climate import analyze_climate
from modules.temperature import heat_band


def test_longest_dry_spell():
    assert longest_dry_spell([0, 0, 2, 0, 0, 0, 0.5]) == 4
    assert longest_dry_spell([]) == 0


def test_linear_trend_and_cv():
    slope, intercept = linear_trend([1, 2, 3], [2, 4, 6])
    assert round(slope, 6) == 2 and round(intercept, 6) == 0
    assert cv([5, 5, 5]) == 0


def test_heat_bands():
    assert heat_band(31.9) == "Comfortable"
    assert heat_band(32) == "Warm"
    assert heat_band(35) == "Hot"
    assert heat_band(38) == "Very hot"


def test_analyze_climate_trend():
    dates = pd.date_range("1991-01-01", "2020-12-31", freq="D")
    df = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "temp_mean": [26 + (d.year - 1991) * 0.02 for d in dates],
        "temp_max": 31.0,
        "temp_min": 22.0,
        "rain": 3.0,
    })
    cs = analyze_climate(df, "Bimodal")
    assert cs.first_year == 1991 and cs.last_year == 2020
    assert round(cs.temp_trend_per_decade, 3) == 0.2
    assert abs(cs.rain_trend_per_decade) < 5


def test_parse_forecast():
    raw = {
        "current": {"time": "2026-06-01T12:00", "temperature_2m": 30.5, "weather_code": 3, "is_day": 1},
        "daily": {
            "time": ["2026-06-01", "2026-06-02"],
            "temperature_2m_max": [32, 33],
            "temperature_2m_min": [24, 23],
            "precipitation_sum": [1.2, None],
            "weather_code": [61, 95],
        },
    }
    out = parse_forecast(raw)
    assert out["current"]["temperature"] == 30.5
    assert out["daily"]["rain"].tolist() == [1.2, 0.0]
    assert out["daily"]["temp_mean"].tolist() == [28.0, 28.0]
