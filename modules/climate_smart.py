"""Practical climate-smart agriculture helpers for N-FAR Ghana.
Guidance is educational and should be localized with extension officers and soil tests.
"""

CROP_CALENDAR = {
    "Maize": {"north": [("Land preparation", "March–April", "Prepare fields before dependable rains; conserve soil moisture."), ("Planting", "April–May", "Plant after effective rains begin; avoid planting into a false start."), ("Weeding", "2–3 and 5–6 weeks after emergence", "Control weeds early to reduce competition."), ("Harvest", "August–October", "Harvest at maturity and dry promptly to safe storage moisture.")], "south": [("Land preparation", "February–March", "Prepare fields and manage residues."), ("Planting", "March–April", "Use local rainfall onset and forecast, not the calendar alone."), ("Weeding", "2–3 and 5–6 weeks after emergence", "Keep the crop weed-free during early growth."), ("Harvest", "July–August", "Dry properly before storage.")]},
    "Rice": {"north": [("Land preparation", "April–May", "Prepare bunds and drainage before planting."), ("Planting", "May–June", "Coordinate planting with reliable water availability."), ("Weed and water management", "First 6 weeks", "Manage weeds and avoid water stress."), ("Harvest", "September–November", "Harvest mature grain and dry promptly.")], "south": [("Land preparation", "March–April", "Prepare fields and water control."), ("Planting", "April–May", "Follow local rainfall and irrigation availability."), ("Weed management", "First 6 weeks", "Control weeds early."), ("Harvest", "August–October", "Dry and store grain safely.")]},
    "Groundnut": {"north": [("Planting", "May–June", "Plant with dependable rains and well-drained soil."), ("Weeding", "2–4 weeks after planting", "Avoid damaging pegs during later weeding."), ("Harvest", "September–October", "Harvest at maturity and dry pods thoroughly.")], "south": [("Planting", "March–April or August", "Use the locally suitable season and rainfall onset."), ("Weeding", "2–4 weeks after planting", "Keep early growth free of weeds."), ("Harvest", "July–August or November", "Dry thoroughly and sort damaged pods.")]},
    "Cowpea": {"north": [("Planting", "June–July", "Plant after effective rains; select locally adapted varieties."), ("Pest scouting", "From flowering", "Scout regularly for pod borers and other pests."), ("Harvest", "September–October", "Harvest mature pods and dry before storage.")], "south": [("Planting", "March–April or August", "Match planting to the season and local rainfall."), ("Pest scouting", "From flowering", "Monitor pests and use integrated pest management."), ("Harvest", "July–August or November", "Dry pods well before storage.")]}
}

PRACTICES = {
 "Water conservation": "Use mulching, tied ridges or contour structures where suitable; harvest runoff safely and avoid wasting irrigation water.",
 "Soil health": "Retain suitable crop residues, add mature compost or manure, rotate crops and avoid burning fields.",
 "Climate information": "Check short-range forecasts and local extension advice before planting, spraying or applying fertilizer.",
 "Crop diversity": "Consider suitable rotations or intercrops such as cereals with legumes, based on local agronomic advice.",
 "Post-harvest safety": "Dry produce thoroughly, store off the floor in clean dry containers and inspect regularly for insects or mould."
}

def crop_calendar(crop, zone):
    return CROP_CALENDAR.get(crop, {}).get(zone, [])

def practice_recommendation(area):
    return PRACTICES.get(area, "Consult a local agricultural extension officer for advice suited to your farm.")
