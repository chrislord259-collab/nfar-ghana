"""Protected N-FAR operations dashboard for administrators."""
from __future__ import annotations
import os
import streamlit as st
from modules import portal_db, ui

def _login():
    portal_db.bootstrap_admin()
    with st.form("nfar_admin_login"):
        email=st.text_input("Administrator email")
        password=st.text_input("Administrator password",type="password")
        submit=st.form_submit_button("Sign in",type="primary")
    if submit:
        user=portal_db.authenticate(email,password,"admin")
        if user:
            st.session_state["nfar_admin"]=user
            portal_db.log_action(user["email"],"admin_login")
            st.rerun()
        st.error("Invalid administrator credentials.")

def render():
    ui.header("N-FAR Admin Dashboard","Review farmer reports, manage directory listings and monitor service requests.")
    admin=st.session_state.get("nfar_admin")
    if not admin:
        st.info("Administrator access is separate from the farmer account.")
        if not os.getenv("NFAR_ADMIN_EMAIL") or not os.getenv("NFAR_ADMIN_PASSWORD"):
            st.warning("Admin account is not configured. Add NFAR_ADMIN_EMAIL and NFAR_ADMIN_PASSWORD to your private .env file, then restart. Use a unique password of at least 10 characters.")
        _login()
        return
    top=st.columns([4,1])
    top[0].success(f"Signed in as {admin['full_name']}")
    if top[1].button("Sign out"):
        st.session_state.pop("nfar_admin",None)
        st.rerun()
    stats=portal_db.stats()
    cols=st.columns(5)
    for col,(label,key) in zip(cols,[("Farmers","farmers"),("Reports","reports"),("Open reports","open_reports"),("Approved services","services"),("Requests","requests")]):
        col.metric(label,stats[key])
    tabs=st.tabs(["Farmer reports","Service listings","Service requests","Farmer accounts"])
    with tabs[0]:
        reports=portal_db.list_reports()
        if not reports: st.info("No farmer reports submitted yet.")
        for r in reports:
            with st.expander(f"#{r['id']} · {r['category']} · {r['reporter_name']} · {r['status']}"):
                st.write(f"**Location:** {r['location']} · **Phone:** {r['phone']} · **Submitted:** {r['created_at']}")
                st.write(r["description"] or "No written description.")
                if r["photo_path"]:
                    path=portal_db.ROOT/r["photo_path"]
                    if path.is_file(): st.image(str(path),caption="Farmer's photo",width=420)
                if r["audio_path"]:
                    path=portal_db.ROOT/r["audio_path"]
                    if path.is_file(): st.audio(str(path))
                with st.form(f"report_update_{r['id']}"):
                    status=st.selectbox("Update status",["Received","Under review","Referred to extension officer","Resolved"],
                                        index=["Received","Under review","Referred to extension officer","Resolved"].index(r["status"]))
                    response=st.text_area("Response / action taken",value=r["admin_response"])
                    save=st.form_submit_button("Save report update")
                if save:
                    portal_db.update_report(r["id"],status,response)
                    portal_db.log_action(admin["email"],"report_updated",f"id={r['id']};status={status}")
                    st.success("Report updated.")
                    st.rerun()
    with tabs[1]:
        services=portal_db.list_services(active_only=False)
        if not services: st.info("No service listings submitted yet.")
        for item in services:
            with st.container(border=True):
                st.markdown(f"**{item['title']}** · {item['category']} · {item['location']}")
                st.write(f"{item['provider_name']} · {item['phone']} · {item['price_info']}")
                st.write(item["description"])
                c=st.columns(2)
                if c[0].button("Approve / publish" if not item["active"] else "Unpublish",key=f"service_toggle_{item['id']}"):
                    portal_db.set_service_active(item["id"],not bool(item["active"]))
                    portal_db.log_action(admin["email"],"service_visibility_changed",f"id={item['id']}")
                    st.rerun()
    with tabs[2]:
        requests=portal_db.list_service_requests()
        if not requests: st.info("No service requests yet.")
        for req in requests:
            with st.expander(f"Request #{req['id']} · {req['service_title']} · {req['status']}"):
                st.write(f"{req['requester_name']} · {req['phone']} · {req['location']}")
                st.write(req["details"])
                status=st.selectbox("Status",["New","Contacted","In progress","Completed","Cancelled"],
                                    index=["New","Contacted","In progress","Completed","Cancelled"].index(req["status"]),
                                    key=f"req_status_{req['id']}")
                if st.button("Update request",key=f"req_update_{req['id']}"):
                    portal_db.set_request_status(req["id"],status)
                    portal_db.log_action(admin["email"],"service_request_updated",f"id={req['id']};status={status}")
                    st.rerun()
    with tabs[3]:
        users=portal_db.list_users()
        if not users: st.info("No farmer portal accounts yet.")
        else:
            import pandas as pd
            frame=pd.DataFrame(users)
            st.dataframe(frame.drop(columns=["password_hash"],errors="ignore"),hide_index=True,width="stretch")
            for u in users:
                if u["role"]=="farmer":
                    label="Deactivate" if u["active"] else "Reactivate"
                    if st.button(f"{label}: {u['full_name']} ({u['email']})",key=f"user_active_{u['id']}"):
                        portal_db.set_user_active(u["id"],not bool(u["active"]))
                        portal_db.log_action(admin["email"],"farmer_account_status_changed",f"id={u['id']}")
                        st.rerun()
    st.caption("Administrator actions are recorded in the local audit log. Protect this computer and database; use HTTPS and a managed database before public deployment.")
    ui.footer()
