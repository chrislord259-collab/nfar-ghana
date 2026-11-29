"""📈 Climate Insights: historical (ERA5) seasonal cycle, annual totals, anomalies, trends and variability.

Uses historical data only; forecasts are never used to describe climate trends.
"""

from __future__ import annotations

import streamlit as st

from modules import charts, ui
from modules.analytics import linear_trend
from modules.api import WeatherServiceError
from modules.climate import analyze_climate
from modules.data_service import get_history


def render() -> None:
    loc = ui.active_location()
    ui.header(f"Climate Insights · {loc.name}", "Historical climate since 1991 from the ERA5 reanalysis (no forecasts used)")
    try:
        history = get_history(loc.name)
        cs = analyze_climate(history, loc.rainfall_pattern)
    except (WeatherServiceError, ValueError) as err:
        ui.show_error(err)
        return
    years = cs.years

    c = st.columns(5)
    c[0].metric("Avg annual rain (1991–2020)", f"{cs.baseline_rain:.0f} mm")
    c[1].metric("Rain trend (mm per decade)", f"{cs.rain_trend_per_decade:+.0f} mm")
    c[2].metric("Avg temperature (1991–2020)", f"{cs.baseline_temp:.1f} °C")
    c[3].metric("Warming trend (per decade)", f"{cs.temp_trend_per_decade:+.2f} °C")
    c[4].metric("Rain variability (CV)", f"{cs.rain_cv:.0f}%")
    st.caption(f"Analysis covers {cs.first_year}–{cs.last_year} ({len(years)} complete years).")

    st.subheader("Seasonal cycle")
    st.plotly_chart(charts.seasonal_cycle(cs.months), width="stretch")

    st.subheader("Annual rainfall")
    xs = list(years["year"].astype(float))
    st.plotly_chart(charts.annual_rain(years, cs.baseline_rain, linear_trend(xs, list(years["rain"]))), width="stretch")
    st.caption("Bar colours: red = very dry, orange = dry, light blue = normal, blue = wet, green = very wet (compared with 1991–2020).")

    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("**Rainfall anomaly (% of 1991–2020 average)**")
        st.plotly_chart(charts.anomalies(years, "rain_anomaly_pct", "%"), width="stretch")
    with b:
        st.markdown("**Temperature anomaly (°C)**")
        st.plotly_chart(charts.anomalies(years, "temp_anomaly", "°C"), width="stretch")

    st.subheader("Annual mean temperature")
    st.plotly_chart(charts.annual_temperature(years, linear_trend(xs, list(years["temp_mean"]))), width="stretch")

    st.subheader("Drought and flood context")
    d1, d2, d3 = st.columns(3)
    with d1:
        ui.card("Wettest year", f"{int(cs.wettest_year['year'])}: {cs.wettest_year['rain']:.0f} mm "
                f"({cs.wettest_year['rain_anomaly_pct']:+.0f}%)")
    with d2:
        ui.card("Driest year", f"{int(cs.driest_year['year'])}: {cs.driest_year['rain']:.0f} mm "
                f"({cs.driest_year['rain_anomaly_pct']:+.0f}%)")
    with d3:
        ui.card("Warmest year", f"{int(cs.warmest_year['year'])}: {cs.warmest_year['temp_mean']:.2f} °C "
                f"({cs.warmest_year['temp_anomaly']:+.2f} °C)")
    st.write("")
    dry = years[years["category"].isin(["Dry", "Very dry"])]["year"].tolist()
    wet = years[years["category"].isin(["Wet", "Very wet"])]["year"].tolist()
    st.markdown(f"- **Dry years:** {', '.join(map(str, dry)) or 'none'}")
    st.markdown(f"- **Wet years:** {', '.join(map(str, wet)) or 'none'}")
    st.markdown(f"- **Days with ≥ 50 mm of rain:** {int(years['heavy_days'].sum())} in total, "
                f"most in {int(years.loc[years['heavy_days'].idxmax(), 'year'])} ({int(years['heavy_days'].max())} days).")
    st.markdown(f"- **Longest rainy-season dry spell:** {int(years['longest_rainy_season_dry_spell'].max())} days "
                f"({int(years.loc[years['longest_rainy_season_dry_spell'].idxmax(), 'year'])}).")

    with st.expander("Yearly table"):
        table = years.rename(columns={
            "year": "Year", "rain": "Rain (mm)", "temp_mean": "Mean temp (°C)", "temp_max": "Hottest day (°C)",
            "heavy_days": "Days ≥ 50 mm", "wettest_day": "Wettest day (mm)",
            "longest_rainy_season_dry_spell": "Longest rainy-season dry spell (days)",
            "rain_anomaly": "Rain anomaly (mm)", "rain_anomaly_pct": "Rain anomaly (%)",
            "temp_anomaly": "Temp anomaly (°C)", "category": "Category",
        }).round(2)
        st.dataframe(table, hide_index=True, width="stretch")
        ui.csv_download(table, f"gci_climate_{loc.name.lower().replace(' ', '_')}.csv")
    st.info("ERA5 is a reanalysis on a ~9–31 km grid and can differ from individual GMet station records.")
    ui.footer()
