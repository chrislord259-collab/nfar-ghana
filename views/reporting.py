"""Farmer problem reporting by text, photo and voice recording."""
from __future__ import annotations
import mimetypes
import uuid
import streamlit as st
from modules import portal_db, ui

CATEGORIES=["Crop disease or pest","Weather or climate damage","Soil or fertilizer problem","Irrigation or water problem","Livestock problem","Market or post-harvest problem","Farm equipment or labour","Other"]

def _save_upload(upload, kind):
    if upload is None:
        return None
    raw=upload.getvalue()
    if not raw:
        return None
    suffix=mimetypes.guess_extension(upload.type or "") or (".jpg" if kind=="photo" else ".wav")
    if len(raw) > (10 if kind=="photo" else 15)*1024*1024:
        raise ValueError(f"{kind.title()} file is too large.")
    folder=portal_db.UPLOAD_DIR / "reports"
    folder.mkdir(parents=True,exist_ok=True)
    filename=f"{uuid.uuid4().hex}{suffix}"
    path=folder/filename
    path.write_bytes(raw)
    return str(path.relative_to(portal_db.ROOT))

def render():
    ui.header("Farmer Reporting Centre","Tell N-FAR about a problem on your farm. You can type, take a photo or record your voice.")
    user=st.session_state.get("portal_user")
    if not user:
        st.warning("Please sign in through the Farmer Portal before submitting a report.")
        st.caption("Choose **Farmer Portal** from the sidebar to sign in.")
        return
    st.caption(f"Submitting as {user['full_name']} · {user.get('location','')}")
    name=st.text_input("Your name",value=user["full_name"])
    phone=st.text_input("Phone number",value=user.get("phone",""))
    location=st.text_input("Farm location / community",value=user.get("location",""))
    category=st.selectbox("Type of problem",CATEGORIES)
    description=st.text_area("Describe what is happening",placeholder="Explain the crop, when the problem started, affected area and what you have tried.",height=130,max_chars=4000)
    st.markdown("### Add a photo")
    photo=st.camera_input("Take a photo of the problem")
    if photo is None:
        photo=st.file_uploader("Or choose a photo from your phone/computer",type=["jpg","jpeg","png","webp"])
    if photo:
        st.image(photo,caption="Photo attached",width=360)
    st.markdown("### Add a voice recording")
    audio=None
    if hasattr(st,"audio_input"):
        audio=st.audio_input("Record a voice explanation (optional)")
    else:
        audio=st.file_uploader("Upload a voice recording",type=["wav","mp3","m4a","ogg"])
    if audio:
        st.audio(audio)
    st.caption("Only attach media that helps explain the farm problem. Do not include private documents or unrelated people.")
    if st.button("Submit farm report",type="primary",use_container_width=True):
        if not description.strip() and not photo and not audio:
            st.error("Please describe the problem or attach a photo/voice recording.")
            return
        try:
            photo_path=_save_upload(photo,"photo") if photo else None
            audio_path=_save_upload(audio,"audio") if audio else None
            report_id=portal_db.add_report(user,name.strip(),phone.strip(),location.strip(),category,description.strip(),photo_path,audio_path)
            portal_db.log_action(user["email"],"farmer_report_submitted",f"report_id={report_id}")
            st.success(f"Your report #{report_id} has been submitted. The N-FAR team can now review it.")
        except (OSError,ValueError) as exc:
            st.error(f"Could not save your report: {exc}")
    ui.footer()
