"""Plotly figures in the GCI style."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

GREEN = "#006B3F"
GOLD = "#FCD116"
RED = "#CE1126"
RAIN = "#1F6FB2"
RAIN_SOFT = "#9CC3E6"
HEAT = "#E4572E"
COOL = "#2A9D8F"
GREY = "#6B7A72"


def _style(fig: go.Figure, height: int = 340, y_title: str = "", x_title: str = "") -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(family="Segoe UI, Arial, sans-serif", size=13, color="#1B2A22"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, title=x_title, linecolor="#D5DED8")
    fig.update_yaxes(gridcolor="#E8EEEA", title=y_title, zeroline=False)
    return fig


def _labels(dates) -> list[str]:
    return [pd.Timestamp(d).strftime("%a %d") for d in dates]


def daily_rain(days: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_bar(x=_labels(days["date"]), y=days["rain"], name="Rain (mm)", marker_color=RAIN,
                hovertemplate="%{y:.1f} mm")
    fig.add_scatter(x=_labels(days["date"]), y=days["rain_probability"], name="Probability (%)", yaxis="y2",
                    mode="lines+markers", line=dict(color=GOLD, width=2), hovertemplate="%{y:.0f}%")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 100], title="%", showgrid=False))
    return _style(fig, y_title="mm")


def cumulative_rain(days: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_scatter(x=_labels(days["date"]), y=days["rain"].cumsum(), fill="tozeroy", mode="lines+markers",
                    line=dict(color=RAIN), fillcolor="rgba(31,111,178,0.18)", name="Cumulative rain",
                    hovertemplate="%{y:.1f} mm")
    return _style(fig, y_title="mm")


def rain_share(days: pd.DataFrame) -> go.Figure:
    d = days[days["rain"] > 0]
    fig = go.Figure(go.Pie(labels=_labels(d["date"]), values=d["rain"], hole=0.55,
                           marker=dict(colors=[RAIN, RAIN_SOFT, GREEN, COOL, GOLD, HEAT, GREY])))
    fig.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10), showlegend=True)
    return fig


def temperature_lines(days: pd.DataFrame, feels: bool = True) -> go.Figure:
    x = _labels(days["date"])
    fig = go.Figure()
    fig.add_scatter(x=x, y=days["temp_max"], name="Max", mode="lines+markers", line=dict(color=HEAT, width=3))
    fig.add_scatter(x=x, y=days["temp_mean"], name="Mean", mode="lines", line=dict(color=GREEN, dash="dot"))
    fig.add_scatter(x=x, y=days["temp_min"], name="Min", mode="lines+markers", line=dict(color=COOL, width=3))
    if feels:
        fig.add_scatter(x=x, y=days["feels_max"], name="Feels-like max", mode="lines",
                        line=dict(color=RED, dash="dash"))
    fig.update_traces(hovertemplate="%{y:.1f} °C")
    return _style(fig, y_title="°C")


def compare_bars(df: pd.DataFrame, x: str, y: str, color: str = RAIN, unit: str = "") -> go.Figure:
    fig = go.Figure(go.Bar(x=df[x], y=df[y], marker_color=color, hovertemplate=f"%{{y:.1f}} {unit}<extra></extra>"))
    fig.update_layout(hovermode="closest")
    return _style(fig, y_title=unit)


def compare_lines(forecasts: dict[str, pd.DataFrame], column: str, unit: str) -> go.Figure:
    palette = [GREEN, RAIN, HEAT, GOLD, COOL, RED, GREY, "#8E5BA8"]
    fig = go.Figure()
    for i, (name, days) in enumerate(forecasts.items()):
        fig.add_scatter(x=_labels(days["date"]), y=days[column], name=name, mode="lines+markers",
                        line=dict(color=palette[i % len(palette)], width=2),
                        hovertemplate=f"{name}: %{{y:.1f}} {unit}<extra></extra>")
    return _style(fig, y_title=unit)


def seasonal_cycle(months: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_bar(x=months["month"], y=months["rain"], name="Average rain (mm)", marker_color=RAIN,
                hovertemplate="%{y:.0f} mm")
    fig.add_scatter(x=months["month"], y=months["temp_max"], name="Avg max (°C)", yaxis="y2",
                    mode="lines+markers", line=dict(color=HEAT, width=3), hovertemplate="%{y:.1f} °C")
    fig.add_scatter(x=months["month"], y=months["temp_min"], name="Avg min (°C)", yaxis="y2",
                    mode="lines+markers", line=dict(color=COOL, width=3), hovertemplate="%{y:.1f} °C")
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", title="°C", showgrid=False))
    return _style(fig, height=380, y_title="mm")


def annual_rain(years: pd.DataFrame, baseline: float, trend: tuple[float, float]) -> go.Figure:
    colors = {"Very dry": RED, "Dry": HEAT, "Normal": RAIN_SOFT, "Wet": RAIN, "Very wet": GREEN}
    fig = go.Figure()
    fig.add_bar(x=years["year"], y=years["rain"], name="Annual rain",
                marker_color=[colors[c] for c in years["category"]],
                customdata=years["category"], hovertemplate="%{y:.0f} mm (%{customdata})<extra></extra>")
    fig.add_hline(y=baseline, line_dash="dash", line_color=GREY,
                  annotation_text=f"1991–2020 average {baseline:.0f} mm", annotation_position="top left")
    slope, intercept = trend
    fig.add_scatter(x=years["year"], y=[slope * y + intercept for y in years["year"]], name="Trend",
                    mode="lines", line=dict(color="#1B2A22", width=2), hoverinfo="skip")
    fig.update_layout(hovermode="closest")
    return _style(fig, height=380, y_title="mm per year")


def annual_temperature(years: pd.DataFrame, trend: tuple[float, float]) -> go.Figure:
    fig = go.Figure()
    fig.add_scatter(x=years["year"], y=years["temp_mean"], name="Annual mean", mode="lines+markers",
                    line=dict(color=HEAT, width=2), hovertemplate="%{y:.2f} °C<extra></extra>")
    slope, intercept = trend
    fig.add_scatter(x=years["year"], y=[slope * y + intercept for y in years["year"]], name="Trend",
                    mode="lines", line=dict(color="#1B2A22", dash="dash"), hoverinfo="skip")
    fig.update_layout(hovermode="closest")
    return _style(fig, height=340, y_title="°C")


def anomalies(years: pd.DataFrame, column: str, unit: str) -> go.Figure:
    values = years[column]
    positive_color = RAIN if "rain" in column else HEAT
    negative_color = HEAT if "rain" in column else COOL
    fig = go.Figure(go.Bar(x=years["year"], y=values,
                           marker_color=[positive_color if v >= 0 else negative_color for v in values],
                           hovertemplate=f"%{{y:+.1f}} {unit}<extra></extra>"))
    fig.update_layout(hovermode="closest")
    return _style(fig, height=320, y_title=unit)


def locations_map(df: pd.DataFrame, active: str) -> go.Figure:
    zone_colors = {
        "Coastal Savannah": GOLD, "Rainforest": GREEN, "Deciduous Forest": "#3C8D5A",
        "Transition": COOL, "Guinea Savannah": HEAT, "Sudan Savannah": RED,
    }
    fig = go.Figure()
    for zone, color in zone_colors.items():
        d = df[df["Zone"] == zone]
        if d.empty:
            continue
        fig.add_trace(go.Scattermap(
            lat=d["Latitude"], lon=d["Longitude"], mode="markers", name=zone,
            marker=dict(size=[18 if n == active else 11 for n in d["Location"]], color=color),
            text=d["Location"], customdata=d[["Region", "Rainfall pattern"]],
            hovertemplate="<b>%{text}</b><br>%{customdata[0]} · %{customdata[1]}<extra></extra>",
        ))
    fig.update_layout(
        map=dict(style="open-street-map", center=dict(lat=7.9, lon=-1.0), zoom=5.4),
        height=560, margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=0.01, x=0.01, bgcolor="rgba(255,255,255,0.85)"),
    )
    return fig
