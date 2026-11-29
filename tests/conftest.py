import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def make_days(rain=None, tmax=None, codes=None, gusts=None, uv=None, feels=None):
    n = 7
    rain = rain or [0.0] * n
    tmax = tmax or [31.0] * n
    return pd.DataFrame(
        {
            "date": [f"2026-06-0{i + 1}" for i in range(n)],
            "weather_code": codes or [2] * n,
            "temp_max": tmax,
            "temp_min": [23.0] * n,
            "temp_mean": [27.0] * n,
            "feels_max": feels or [34.0] * n,
            "feels_min": [25.0] * n,
            "rain": rain,
            "rain_probability": [20.0] * n,
            "rain_hours": [0.0] * n,
            "wind_max": [10.0] * n,
            "gust_max": gusts or [20.0] * n,
            "uv_max": uv or [6.0] * n,
            "et0": [4.0] * n,
            "sunrise": ["2026-06-01T05:50"] * n,
            "sunset": ["2026-06-01T18:20"] * n,
        }
    )


@pytest.fixture
def days_factory():
    return make_days
