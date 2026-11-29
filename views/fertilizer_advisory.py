"""Crop-aware fertilizer and soil-fertility guidance for Ghana."""
from __future__ import annotations
import streamlit as st
from modules import ui
from modules.agriculture import CROPS

GUIDES={
"Maize":("A balanced NPK fertilizer is commonly used at establishment, followed by a nitrogen top-dressing when the crop is actively growing. Split nitrogen rather than applying all at once. Keep fertilizer away from direct contact with seed or the stem.",
         "Use well-decomposed manure or compost where available; consider a soil test to guide lime, phosphorus and potassium. Avoid applying urea immediately before heavy rain."),
"Rice":("Fertilizer needs depend strongly on whether the field is rainfed lowland, irrigated lowland or upland. Nitrogen is often split across crop growth stages; phosphorus and potassium should be guided by soil and field history.",
       "Do not use the same schedule for every rice field. Avoid fertilizer application into flowing water and follow local extension guidance for water management."),
"Soybean":("Soybean can fix atmospheric nitrogen when effective root-nodule bacteria are present. Use suitable inoculant where recommended; phosphorus and potassium may be important depending on soil test.",
          "Avoid assuming soybean needs the same high nitrogen programme as maize. Use clean, viable seed and follow inoculant storage and application instructions."),
"Groundnut":("Groundnut is a legume. Calcium availability around pegging and adequate phosphorus and potassium can matter, depending on soil conditions.",
            "Do not apply high nitrogen automatically. Ask an extension officer about gypsum or other calcium sources where local soils and symptoms indicate a need."),
"Sorghum":("Use a balanced nutrient plan based on soil fertility and expected rainfall. Split nitrogen where recommended and avoid applying immediately before intense rainfall.",
            "Match variety and fertilizer investment to the length of the rainy season and local soil conditions."),
"Millet":("Millet often grows in drier environments, so fertilizer investment should be matched to rainfall reliability and soil condition. Use soil-test-based nutrient recommendations.",
           "Apply inputs when moisture is adequate; avoid large applications when the crop is under severe drought stress."),
"Cowpea":("Cowpea is a legume and may benefit from effective nodulation. Phosphorus can support root development and nodulation where soils are deficient.",
           "Avoid excessive nitrogen unless an extension officer identifies a specific need. Use certified seed and suitable inoculant where recommended."),
"Yam":("Yam responds to fertile, well-drained soil and organic matter. Nutrient needs vary by variety, mound/ridge system and soil history.",
       "Incorporate mature compost or well-rotted manure before planting where available. Avoid fresh manure touching seed setts."),
"Cocoa":("Cocoa nutrient needs depend on tree age, shade, soil fertility and farm management. Use soil testing and local cocoa extension guidance to plan organic matter and balanced nutrient inputs.",
         "Avoid applying fertilizer against the trunk or using a blanket rate for every cocoa farm. Follow approved cocoa extension recommendations and product labels."),
"Tomato":("Tomato is nutrient-demanding, but its fertilizer plan depends on soil, variety, irrigation and whether it is grown in the field or under protected conditions. Split nutrient applications where recommended.",
          "Avoid excessive nitrogen, which can encourage leafy growth at the expense of fruiting. Maintain even watering and follow product labels."),
"Cassava":("Cassava removes substantial potassium from soil, especially when roots and stems are harvested. Balanced nutrient replacement should consider potassium and soil condition.",
             "Return suitable crop residues or organic matter where safe. Avoid burning residues and do not apply fertilizer in direct contact with planting stakes."),
"Vegetables":("Vegetable nutrient needs differ greatly by crop and harvest cycle. Use compost and a soil-test-based balanced fertilizer plan; split nutrient applications for longer-season crops.",
              "Avoid over-applying nitrogen, which can produce soft leafy growth and increase some pest and disease problems. Observe pre-harvest intervals on any crop-protection product."),
}

def render():
    ui.header("Fertilizer & Soil Advisory","Understand fertilizer options and safer nutrient management before buying or applying inputs.")
    crop=st.selectbox("Choose your crop",[c.name for c in CROPS])
    default=GUIDES.get(crop,("Use a soil-test-based balanced nutrient plan suited to the crop and local production system.",
                              "Ask a MOFA extension officer for a field-specific recommendation before purchasing inputs."))
    st.markdown(f"### 🌱 {crop}")
    st.markdown("**Nutrient planning**")
    st.write(default[0])
    st.markdown("**Good practices and things to avoid**")
    st.write(default[1])
    st.markdown("### Common input groups")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("**Possible useful inputs (depending on soil test)**")
        st.markdown("- Compost and well-decomposed manure\n- Balanced NPK fertilizers\n- Nitrogen sources such as urea, where recommended\n- Phosphorus and potassium sources where deficient\n- Lime or gypsum only when soil/extension advice indicates a need\n- Legume inoculants for suitable soybean/cowpea systems")
    with c2:
        st.markdown("**Avoid these mistakes**")
        st.markdown("- Applying fertilizer without considering crop, soil and rainfall\n- Mixing products without label guidance\n- Putting fertilizer directly against seed or plant stems\n- Applying before intense rain or into waterways\n- Using unlabelled, counterfeit, expired or damaged products\n- Increasing the rate because the crop looks weak without checking the cause")
    st.info("N-FAR does not prescribe a universal fertilizer rate. Exact product, formulation, timing and quantity must be based on soil testing, crop variety, field conditions and current MOFA extension recommendations.")
    st.caption("For a field-specific recommendation, contact your district MOFA Agriculture Extension Agent or a qualified soil-testing service. Always read and follow the fertilizer label.")
    ui.footer()
