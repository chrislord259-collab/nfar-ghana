from __future__ import annotations
import streamlit as st
import pandas as pd
from modules import climate_smart as cs


def render():
    st.title("🌍 Climate-Smart Agriculture & Food Systems")
    st.caption("Practical tools to help farmers adapt to climate variability, protect soil and water, reduce food losses and make informed decisions.")
    st.info("Planning guidance only: planting windows vary by district, variety, soil and actual rainfall. Confirm important decisions with local extension officers and current forecasts.")
    tabs = st.tabs(["🌱 Crop Calendar", "💧 Climate Adaptation", "🌾 Post-Harvest", "📊 Farm Practice Score", "🥗 Food Supply Watch"])

    with tabs[0]:
        st.subheader("Seasonal crop activity planner")
        c1,c2=st.columns(2)
        crop=c1.selectbox("Select crop", list(cs.CROP_CALENDAR.keys()))
        zone=c2.selectbox("Agro-ecological zone", ["north","south"], format_func=lambda x: "Northern Ghana / Guinea savannah" if x=="north" else "Southern Ghana / forest and coastal zones")
        rows=cs.crop_calendar(crop,zone)
        if rows:
            st.dataframe(pd.DataFrame(rows,columns=["Farm activity","Indicative period","Practical guidance"]),use_container_width=True,hide_index=True)
        st.caption("These are indicative seasonal windows, not a district-specific planting alert.")
        st.download_button("Download crop plan (CSV)",pd.DataFrame(rows,columns=["Farm activity","Indicative period","Practical guidance"]).to_csv(index=False).encode(),file_name=f"nfar_{crop.lower()}_crop_plan.csv",mime="text/csv")

    with tabs[1]:
        st.subheader("Climate adaptation action guide")
        area=st.selectbox("What do you want to improve?",list(cs.PRACTICES.keys()))
        st.success(cs.practice_recommendation(area))
        st.markdown("**Other useful actions**")
        st.markdown("- Diversify crops and avoid relying on one crop or one planting date.\n- Keep field drains clear before heavy rainfall.\n- Use locally recommended drought-tolerant or early-maturing varieties where suitable.\n- Avoid burning crop residues; manage them safely to protect soil organic matter.")
        st.warning("Do not apply pesticides or fertilizer solely because of a generic app recommendation. Follow product labels, soil-test results and extension guidance.")

    with tabs[2]:
        st.subheader("Post-harvest loss prevention checklist")
        items=["Harvest at the right maturity and avoid leaving produce exposed to rain.","Sort out mouldy, damaged or insect-infested produce.","Dry grain adequately on a clean surface or suitable drying equipment.","Cool produce before sealing in storage containers.","Use clean, dry, pest-resistant storage and keep bags off floors and walls.","Inspect stored produce regularly and use first-in, first-out stock rotation.","Keep food and chemicals separate; never store pesticides with food."]
        done=[]
        for i,item in enumerate(items):
            if st.checkbox(item,key=f"postharvest_{i}"): done.append(item)
        st.progress(len(done)/len(items))
        st.caption(f"{len(done)} of {len(items)} practices checked")
        st.info("For maize and groundnut, poor drying and storage can increase mould and aflatoxin risks. When mould is visible or suspected, do not mix affected produce with good food or feed.")

    with tabs[3]:
        st.subheader("My Climate-Smart Farming Self-Assessment")
        st.caption("A simple educational self-check, not a certified sustainability audit or scientific farm rating.")
        questions={"Water conservation": "Do you use a suitable water-saving or soil-moisture conservation practice?", "Soil health":"Do you use crop rotation, compost, manure or residue management?", "Climate information":"Do you check weather or climate information before key farm decisions?", "Crop diversity":"Do you rotate or diversify crops where practical?", "Post-harvest safety":"Do you dry, sort and store produce safely?"}
        scores=[]
        for k,q in questions.items():
            v=st.radio(q,["Not yet","Sometimes","Usually"],horizontal=True,key="score_"+k)
            scores.append({"Not yet":0,"Sometimes":1,"Usually":2}[v])
        score=round(sum(scores)/10*100)
        st.metric("Illustrative practice score",f"{score}/100")
        st.progress(score/100)
        if score<40: st.warning("Start with two practical improvements: soil moisture conservation and safe drying/storage.")
        elif score<75: st.info("Good progress. Choose one weak area and set a measurable improvement for this season.")
        else: st.success("Strong self-reported adoption. Keep records and review practices each season.")

    with tabs[4]:
        st.subheader("Community food availability observation")
        st.caption("This is a farmer/community reporting tool. It does not claim to measure Ghana's official food security status.")
        with st.form("food_watch_form"):
            district=st.text_input("Community / district")
            commodity=st.selectbox("Food crop",["Maize","Rice","Yam","Cassava","Groundnut","Tomato","Onion","Other"])
            availability=st.selectbox("Current local availability",["Plenty","Available","Limited","Not available"])
            price=st.text_input("Observed market price (optional; include unit and currency)")
            notes=st.text_area("Additional observation (optional)")
            submitted=st.form_submit_button("Record observation")
        if submitted:
            if not district.strip(): st.error("Enter the community or district.")
            else:
                import csv, os
                from pathlib import Path
                path=Path("data")/"food_supply_observations.csv"
                path.parent.mkdir(parents=True,exist_ok=True)
                new=not path.exists()
                with path.open("a",newline="",encoding="utf-8") as f:
                    w=csv.writer(f)
                    if new: w.writerow(["timestamp_utc","community","commodity","availability","observed_price","notes"])
                    from datetime import datetime,timezone
                    w.writerow([datetime.now(timezone.utc).isoformat(),district.strip(),commodity,availability,price.strip(),notes.strip()])
                st.success("Observation saved locally on this app installation.")
        st.caption("Local records are useful for demonstrations. They are not automatically verified or shared with government food-security systems.")
