"""Farm equipment, inputs and service directory with request/enquiry workflow."""
from __future__ import annotations
import streamlit as st
from modules import portal_db, ui

CATEGORIES=["Tractor hire","Ploughing and harrowing","Planter or seeder","Harvester or sheller","Irrigation and water pump","Sprayer","Seeds and planting materials","Fertilizer and soil inputs","Farm tools and equipment","Soil testing","Extension support","Farm labour","Transport and storage","Other"]

def render():
    ui.header("Farm Services & Equipment","Find farm services and equipment, or submit a request to be contacted by a provider.")
    services=portal_db.list_services()
    a,b=st.tabs(["Find a service","List a service"])
    with a:
        c1,c2=st.columns(2)
        category=c1.selectbox("Service category",["All"]+CATEGORIES)
        query=c2.text_input("Search by service or location")
        filtered=[x for x in services if (category=="All" or x["category"]==category)
                  and (not query or query.lower() in " ".join(str(x.get(k,"")) for k in ("title","description","location","category")).lower())]
        if not filtered:
            st.info("No approved listings match this search yet. You can submit a request below or invite a local provider to list their service.")
        for item in filtered:
            with st.container(border=True):
                st.subheader(item["title"])
                st.caption(f"{item['category']} · {item['location']} · {item['price_info'] or 'Contact provider for price'}")
                st.write(item["description"])
                st.write(f"Provider: {item['provider_name']} · {item['phone']}")
                user=st.session_state.get("portal_user")
                with st.expander(f"Request / enquire about {item['title']}"):
                    name=st.text_input("Your name",value=(user or {}).get("full_name",""),key=f"req_name_{item['id']}")
                    phone=st.text_input("Your phone",value=(user or {}).get("phone",""),key=f"req_phone_{item['id']}")
                    loc=st.text_input("Your farm location",value=(user or {}).get("location",""),key=f"req_loc_{item['id']}")
                    details=st.text_area("What do you need?",key=f"req_detail_{item['id']}")
                    if st.button("Send service request",key=f"req_send_{item['id']}",type="primary"):
                        if not name.strip() or not phone.strip() or not loc.strip():
                            st.error("Enter your name, phone number and location.")
                        else:
                            portal_db.add_service_request(user,name,phone,item,loc,details)
                            st.success("Your enquiry has been recorded. This prototype does not confirm a booking or payment.")
    with b:
        st.write("Service providers can submit a listing. An administrator must approve it before it appears in the directory.")
        with st.form("service_listing"):
            provider=st.text_input("Provider / business name")
            phone=st.text_input("Contact phone")
            cat=st.selectbox("Category",CATEGORIES)
            title=st.text_input("Service or equipment title")
            description=st.text_area("Description: capacity, availability, area served, conditions")
            location=st.text_input("Town / district / region")
            price=st.text_input("Indicative price (optional)",placeholder="e.g. Contact for current price")
            submit=st.form_submit_button("Submit listing for review",type="primary")
        if submit:
            if not all(x.strip() for x in (provider,phone,title,description,location)):
                st.error("Complete the provider, phone, title, description and location.")
            else:
                portal_db.add_service(provider,phone,cat,title,description,location,price)
                portal_db.log_action(provider,"service_listing_submitted",title)
                st.success("Listing submitted for administrator review. It will not appear publicly until approved.")
    st.caption("N-FAR is a directory and enquiry prototype. Verify provider identity, prices, equipment condition and terms before paying. A request is not a confirmed booking.")
    ui.footer()
