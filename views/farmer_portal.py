"""Farmer account sign-up, sign-in and personal dashboard."""
from __future__ import annotations
import streamlit as st
from data.locations import location_names, get_location
from modules import portal_db, ui
from modules.agriculture import CROPS
from modules.languages import normalise_ghana_phone

def render():
    ui.header("Farmer Portal", "Create an account to report farm problems, request services and follow updates.")
    user = st.session_state.get("portal_user")
    if user:
        st.success(f"Welcome, {user['full_name']}!")
        c=st.columns(3)
        c[0].metric("Account","Active")
        c[1].metric("Location",user.get("location") or "Not set")
        c[2].metric("Crops",len([x for x in user.get("crops","").split(",") if x]))
        st.markdown("### Your farmer dashboard")
        st.write("Use the pages under **Farmer Services** to submit a report, check crop health, read fertilizer guidance or request farm equipment.")
        st.info("Important updates: check weather and rainfall alerts on the N-FAR Overview page. For urgent local crop problems, contact your MOFA extension officer.")
        st.markdown("### Your submitted reports")
        reports=portal_db.list_user_reports(user["id"])
        if reports:
            for report in reports[:8]:
                with st.expander(f"Report #{report['id']} · {report['category']} · {report['status']}"):
                    st.write(report["description"] or "Media-only report")
                    st.caption(f"{report['location']} · {report['created_at']}")
                    if report["admin_response"]:
                        st.info(f"N-FAR response: {report['admin_response']}")
        else:
            st.caption("You have not submitted a farm report yet.")
        if st.button("Sign out"):
            st.session_state.pop("portal_user",None)
            st.rerun()
        return
    tab1,tab2=st.tabs(["Sign in","Create farmer account"])
    with tab1:
        with st.form("farmer_login"):
            email=st.text_input("Email address")
            password=st.text_input("Password",type="password")
            go=st.form_submit_button("Sign in",type="primary")
        if go:
            found=portal_db.authenticate(email,password,"farmer")
            if found:
                st.session_state["portal_user"]=found
                st.rerun()
            else:
                st.error("We could not sign you in. Check your details or create an account.")
    with tab2:
        with st.form("farmer_signup"):
            name=st.text_input("Full name")
            email=st.text_input("Email address")
            phone=st.text_input("Phone number (e.g. 024 123 4567)")
            towns=location_names()
            town=st.selectbox("Nearest town",towns,format_func=lambda n:get_location(n).label)
            loc=get_location(town)
            crops=st.multiselect("Crops you grow",[c.name for c in CROPS])
            pw=st.text_input("Create password (minimum 10 characters)",type="password")
            confirm=st.text_input("Confirm password",type="password")
            consent=st.checkbox("I agree that N-FAR may store these details to provide the farmer portal services.")
            submit=st.form_submit_button("Create account",type="primary")
        if submit:
            if len(name.strip())<2 or "@" not in email or not consent:
                st.error("Enter your name and valid email, and accept the data-use notice.")
            elif pw!=confirm:
                st.error("The passwords do not match.")
            else:
                try:
                    portal_db.create_user(name,email,pw,normalise_ghana_phone(phone) or phone,loc.name,loc.region,", ".join(crops))
                    portal_db.log_action(email,"farmer_account_created")
                    st.success("Account created. Sign in using the Sign in tab.")
                except ValueError as exc:
                    st.error(str(exc))
    st.caption("Your password is stored as a salted hash. Do not reuse a password you use for banking or email.")
    ui.footer()
