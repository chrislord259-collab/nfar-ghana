"""AI crop health screening using a captured or uploaded plant image."""
from __future__ import annotations
import streamlit as st
from modules import ui
from modules.vision import diagnose_crop_image, VisionError
from modules.agriculture import CROPS

def render():
    ui.header("AI Crop Doctor","Upload a clear crop photo for an AI-supported first screening.")
    user=st.session_state.get("portal_user")
    if not user:
        st.info("You can try the crop screening without signing in. Sign in to use the Farmer Portal reporting and service-request features.")
    crops=["Not sure"]+[c.name for c in CROPS]
    crop=st.selectbox("Select the crop (if known)",crops)
    location=st.text_input("Farm location",value=(user or {}).get("location",""))
    photo=st.camera_input("Take a clear photo of the affected plant")
    if photo is None:
        photo=st.file_uploader("Or upload a crop photo",type=["jpg","jpeg","png","webp"])
    if photo:
        st.image(photo,caption="Image selected for screening",width=420)
        st.caption("For better results, photograph the affected leaf, stem or fruit in natural light. Avoid blurry images.")
    if st.button("Analyse crop photo",type="primary",disabled=photo is None):
        try:
            with st.spinner("AI is examining the image…"):
                result=diagnose_crop_image(photo.getvalue(),photo.type or "image/jpeg",crop,location)
            st.markdown("### Crop health screening")
            st.markdown(result)
            st.warning("This is an AI screening, not a confirmed diagnosis. Similar symptoms can have different causes. Confirm with a MOFA extension officer before applying chemicals.")
        except VisionError as exc:
            st.error(str(exc))
    if not photo:
        st.info("No image selected yet. Image diagnosis requires a working Gemini vision API key; the existing text-only AI model is not used to pretend it can inspect images.")
    ui.footer()
