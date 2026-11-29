"""🗺️ Locations: map and directory of 37 locations in all 16 regions."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from data.locations import LOCATIONS, REGIONS, ZONES
from modules import charts, ui


def _set_location(name: str) -> None:
    st.session_state["location"] = name


def render() -> None:
    active = ui.active_location()
    ui.header("Locations", f"{len(LOCATIONS)} locations in all {len(REGIONS)} regions of Ghana")

    df = pd.DataFrame(
        [
            {
                "Location": l.name, "Region": l.region, "Zone": l.zone, "Rainfall pattern": l.rainfall_pattern,
                "Latitude": l.latitude, "Longitude": l.longitude,
            }
            for l in LOCATIONS
        ]
    )
    f1, f2, f3 = st.columns(3)
    regions = f1.multiselect("Region", REGIONS)
    zones = f2.multiselect("Zone", ZONES)
    patterns = f3.multiselect("Rainfall pattern", ["Bimodal", "Unimodal"])
    view = df
    if regions:
        view = view[view["Region"].isin(regions)]
    if zones:
        view = view[view["Zone"].isin(zones)]
    if patterns:
        view = view[view["Rainfall pattern"].isin(patterns)]

    st.plotly_chart(charts.locations_map(view, active.name), width="stretch")
    st.caption("Map © OpenStreetMap contributors. The active location is shown with a larger dot.")

    st.subheader("Set active location")
    options = list(view["Location"]) or [active.name]
    pick_col, btn_col = st.columns([3, 1])
    pick = pick_col.selectbox("Location", options, index=options.index(active.name) if active.name in options else 0,
                              label_visibility="collapsed")
    btn_col.button("📍 Make active", on_click=_set_location, args=(pick,), width="stretch")
    st.caption(f"Currently active: **{active.label}**")

    st.dataframe(view, hide_index=True, width="stretch")
    ui.csv_download(view, "gci_locations.csv")
    ui.footer()
