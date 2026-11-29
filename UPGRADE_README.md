# N-FAR Climate-Smart Agriculture & Food Systems Upgrade

## What's added
- **Seasonal Crop Calendar:** indicative activity windows for maize, rice, groundnut and cowpea, with separate broad northern/southern Ghana guidance.
- **Climate Adaptation Guide:** practical soil, water, crop-diversification and climate-information actions.
- **Post-Harvest Loss Prevention:** interactive drying, sorting, storage and food-safety checklist.
- **Climate-Smart Farming Self-Assessment:** illustrative self-reported practice score with improvement suggestions (not a certified metric).
- **Community Food Availability Watch:** saves locally entered commodity availability observations to `data/food_supply_observations.csv`.

## Installation
1. Stop Streamlit with `Ctrl + C`.
2. Extract this ZIP into your existing `ghana-climate-intelligence` project folder.
3. When Windows asks about replacing `app.py`, choose **Replace**. The updated app.py is based on the previous N-FAR bulk upgrade and retains its existing pages.
4. The ZIP adds `modules/climate_smart.py` and `views/climate_smart.py`.
5. Do not replace or delete your private `.env`, `data/nfar_portal.db`, `data/farmers.db`, uploads, or other existing data.
6. Start the app:
   `python -m streamlit run app.py`

## Notes
- This is an additive feature patch; it does not overwrite farmer databases or credentials.
- Crop calendar periods are broad indicative planning windows, not real-time rainfall-triggered planting alerts. Farmers should use local forecasts and extension advice.
- Food availability observations are saved locally and are not verified official food-security statistics.
- The practice score is a self-assessment, not a scientifically validated certification.
- The app should be tested in the user's actual environment after extraction. No live end-to-end deployment test is claimed.
