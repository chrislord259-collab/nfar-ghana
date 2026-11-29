"""N-FAR Ghana harvest traceability and QR verification page."""
from __future__ import annotations

from datetime import date
from io import BytesIO
import json

import pandas as pd
import streamlit as st

from modules import harvest_traceability as trace


def _make_qr(payload: str):
    try:
        import qrcode
        from PIL import Image
        qr = qrcode.QRCode(version=None, box_size=8, border=3)
        qr.add_data(payload)
        qr.make(fit=True)
        image = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
    except Exception:
        return None


def _clean(value):
    return value if value not in (None, "") else "Not recorded"


def _show_batch(batch):
    st.subheader(f"Harvest batch: {batch['batch_id']}")
    st.caption("Verified against the N-FAR harvest traceability register.")
    col1, col2, col3 = st.columns(3)
    col1.metric("Crop", batch["crop"])
    col2.metric("Quantity", f"{batch['quantity']:g} {batch['unit']}")
    col3.metric("Harvest date", batch["harvest_date"])
    left, right = st.columns(2)
    with left:
        st.write("**Farmer / producer:**", _clean(batch["farmer_name"]))
        st.write("**Farm location:**", _clean(batch["farm_location"]))
        st.write("**Crop variety:**", _clean(batch["variety"]))
        st.write("**Production method:**", _clean(batch["production_method"]))
    with right:
        st.write("**Pesticide / crop protection information:**", _clean(batch["pesticide_used"]))
        st.write("**Storage condition:**", _clean(batch["storage_condition"]))
        st.write("**Intended destination:**", _clean(batch["destination"]))
        st.write("**Additional information:**", _clean(batch["notes"]))
    st.caption("Producer phone numbers are kept out of the public verification view.")
    events = trace.get_events(batch["batch_id"])
    st.markdown("**Handling and movement history**")
    if events:
        st.dataframe(pd.DataFrame(events), use_container_width=True, hide_index=True)
    else:
        st.info("No handling or movement events have been recorded for this batch yet.")


def render():
    trace.init_db()
    st.title("Harvest Traceability & QR Verification")
    st.write(
        "Register harvested produce, record its journey and give buyers a way to "
        "check basic origin and handling information using a unique batch code."
    )
    st.info(
        "Each harvest batch receives a unique N-FAR code. The QR code contains that "
        "code; a buyer can scan it, open the N-FAR website and enter the code in "
        "the Verify Batch section. For public web verification, deploy N-FAR online."
    )

    tab_register, tab_verify, tab_events, tab_records = st.tabs(
        ["Register Harvest", "Verify Batch", "Record Movement", "Batch Register"]
    )

    with tab_register:
        st.subheader("Register a new harvest batch")
        with st.form("nfar_harvest_register_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                farmer_name = st.text_input("Farmer / producer name *")
                farmer_phone = st.text_input("Producer phone (kept private)")
                farm_location = st.text_input("Farm location / community *")
                crop = st.selectbox(
                    "Crop *",
                    ["Maize", "Rice", "Soybean", "Groundnut", "Tomato", "Pepper",
                     "Onion", "Cassava", "Yam", "Cowpea", "Sorghum", "Millet",
                     "Plantain", "Other"]
                )
                variety = st.text_input("Crop variety")
            with c2:
                quantity = st.number_input("Harvest quantity *", min_value=0.01, value=1.0, step=1.0)
                unit = st.selectbox("Unit", ["kg", "tonnes", "bags", "crates", " baskets", "pieces"])
                harvest_date = st.date_input("Harvest date", value=date.today(), max_value=date.today())
                production_method = st.selectbox(
                    "Production method",
                    ["Conventional", "Organic (farmer-reported)", "Integrated pest management",
                     "Agroecological", "Not specified"]
                )
                pesticide_used = st.text_input("Pesticide / crop protection used (if any)")
            storage_condition = st.selectbox(
                "Current storage condition",
                ["Field / not yet stored", "Dry and ventilated store", "Cold storage",
                 "Warehouse", "Refrigerated", "Other / not specified"]
            )
            destination = st.text_input("Expected buyer / market / destination")
            notes = st.text_area("Other harvest information")
            submitted = st.form_submit_button("Register harvest batch", type="primary")
        if submitted:
            if not farmer_name.strip() or not farm_location.strip():
                st.error("Please enter the farmer name and farm location.")
            else:
                data = {
                    "farmer_name": farmer_name, "farmer_phone": farmer_phone,
                    "farm_location": farm_location, "crop": crop, "variety": variety,
                    "quantity": quantity, "unit": unit.strip(), "harvest_date": harvest_date.isoformat(),
                    "production_method": production_method, "pesticide_used": pesticide_used,
                    "storage_condition": storage_condition, "destination": destination, "notes": notes
                }
                new_id = trace.create_batch(data)
                st.success(f"Harvest batch registered successfully: {new_id}")
                st.session_state["nfar_last_harvest_batch"] = new_id

        last_id = st.session_state.get("nfar_last_harvest_batch")
        if last_id:
            batch = trace.get_batch(last_id)
            if batch:
                st.markdown("---")
                st.subheader("Your new batch QR code")
                qr = _make_qr(f"NFAR-TRACE:{last_id}")
                if qr:
                    st.image(qr, width=220)
                    st.download_button(
                        "Download batch QR code",
                        data=qr.getvalue(),
                        file_name=f"{last_id}_QR.png",
                        mime="image/png"
                    )
                else:
                    st.warning("QR image support is not installed. Install it using: `pip install qrcode[pil]`")
                st.code(last_id)
                st.caption("Keep this batch code with the produce and its packaging.")

    with tab_verify:
        st.subheader("Verify a harvest batch")
        default_code = st.query_params.get("batch", "")
        code = st.text_input("Enter or paste the N-FAR batch code", value=default_code, placeholder="e.g. NFAR-A1B2C3D4")
        if st.button("Verify batch", key="nfar_verify_batch"):
            batch = trace.get_batch(code)
            if batch:
                st.session_state["nfar_verified_batch"] = batch["batch_id"]
            else:
                st.session_state.pop("nfar_verified_batch", None)
                st.error("No harvest batch matches that code. Check the code and try again.")
        verified_id = st.session_state.get("nfar_verified_batch")
        if verified_id:
            batch = trace.get_batch(verified_id)
            if batch:
                _show_batch(batch)

    with tab_events:
        st.subheader("Record storage, handling or movement")
        batches = trace.list_batches()
        if not batches:
            st.info("Register a harvest batch before recording movement.")
        else:
            batch_options = {f"{b['batch_id']} — {b['crop']} ({b['farm_location']})": b["batch_id"] for b in batches}
            selected_label = st.selectbox("Select harvest batch", list(batch_options.keys()))
            with st.form("nfar_harvest_event_form", clear_on_submit=True):
                event_date = st.date_input("Date of activity", value=date.today(), key="nfar_event_date")
                event_type = st.selectbox(
                    "Activity",
                    ["Harvested", "Sorted / graded", "Packaged", "Stored", "Transported",
                     "Received by buyer", "Marketed / sold", "Other"]
                )
                location = st.text_input("Location of activity")
                details = st.text_area("Details (e.g. storage temperature, condition, quantity moved)")
                recorded_by = st.text_input("Recorded by")
                event_submit = st.form_submit_button("Save movement record")
            if event_submit:
                try:
                    trace.add_event(
                        batch_options[selected_label], event_date.isoformat(),
                        event_type, location, details, recorded_by
                    )
                    st.success("Movement record saved.")
                except Exception as exc:
                    st.error(f"Could not save the movement record: {exc}")

    with tab_records:
        st.subheader("Harvest batch register")
        records = trace.list_batches()
        if records:
            public_rows = [{
                "Batch code": b["batch_id"], "Crop": b["crop"], "Quantity": b["quantity"],
                "Unit": b["unit"], "Harvest date": b["harvest_date"],
                "Farmer": b["farmer_name"], "Location": b["farm_location"],
                "Storage": b["storage_condition"]
            } for b in records]
            st.dataframe(pd.DataFrame(public_rows), use_container_width=True, hide_index=True)
            csv = pd.DataFrame(public_rows).to_csv(index=False).encode("utf-8")
            st.download_button("Download batch register (CSV)", csv, "nfar_harvest_batches.csv", "text/csv")
        else:
            st.info("No harvest batches have been registered yet.")
