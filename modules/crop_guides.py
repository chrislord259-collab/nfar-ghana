"""General agronomy guidance per crop for Ghanaian smallholders. Indicative only; confirm with extension officers."""
from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class CropGuide:
    crop: str
    summary: str
    land_prep: str
    planting: str
    spacing: str
    fertiliser: str
    weeding: str
    pests: str
    harvest: str
    storage: str
    weather_tips: tuple[str, ...]

CROP_GUIDES: list[CropGuide] = [
    CropGuide(
        crop="Maize",
        summary="Ghana's main cereal. Grows in every zone; most sensitive to water stress at tasselling and silking.",
        land_prep="Clear and plough or use minimum tillage with a burndown herbicide 1–2 weeks before planting.",
        planting="Plant 2 seeds per hole, 3–5 cm deep, once the soil is moist after 2–3 good rains.",
        spacing="75–80 cm between rows, 40 cm between holes (thin to 2 plants) or 25 cm with 1 plant.",
        fertiliser="NPK 15-15-15 at planting or within 2 weeks (about 4 bags/ha); top-dress with urea or sulphate of ammonia 4–6 weeks after planting.",
        weeding="Keep fields weed-free for the first 6 weeks: weed at 3 and 6 weeks after planting.",
        pests="Scout weekly for fall armyworm (ragged leaves, frass in the whorl); spray early in the morning when larvae are small. Watch for streak virus and stem borers.",
        harvest="Harvest when husks dry and a black layer forms at the kernel base (about 90–120 days).",
        storage="Dry grain to 13% moisture, store in hermetic (PICS) bags or treated cribs off the ground.",
        weather_tips=(
            "Do not apply urea just before heavy rain; it washes away.",
            "A dry spell at flowering cuts yield the most; irrigate or mulch if possible.",
            "Stake or earth-up plants before stormy weeks to prevent lodging.",
        ),
    ),
    CropGuide(
        crop="Rice",
        summary="Grown in lowland valleys and irrigated schemes; needs steady water, tolerates waterlogging.",
        land_prep="Bund and level the field so water stands evenly; puddle lowland soils.",
        planting="Transplant 21-day-old seedlings from the nursery, or dibble/drill seed in rows on upland fields.",
        spacing="20 × 20 cm for transplanted rice, 2–3 seedlings per hill.",
        fertiliser="NPK at transplanting; split urea top-dressing at tillering and at panicle initiation.",
        weeding="Weed at 2–3 and 5–6 weeks; standing water helps suppress weeds.",
        pests="Watch for rice yellow mottle virus, blast and stem borers; scare birds as grain fills.",
        harvest="Harvest when 80–85% of grains are straw-coloured (about 110–130 days).",
        storage="Dry paddy quickly on tarpaulins (not bare ground) to avoid stones and mould; store at 12–14% moisture.",
        weather_tips=(
            "Keep 3–5 cm of water during tillering; drain about 2 weeks before harvest.",
            "Heavy rain at flowering can reduce grain set; there is little to do but avoid spraying then.",
            "Harvest and dry before long rainy spells to prevent sprouting.",
        ),
    ),
    CropGuide(
        crop="Sorghum",
        summary="Drought-tolerant cereal for the north and transition zone; handles heat well.",
        land_prep="Plough and harrow; ridging helps on heavy soils.",
        planting="Sow when rains are established; seed 3–4 cm deep, thin to 2 plants per hill.",
        spacing="75 cm between rows, 20–30 cm within rows.",
        fertiliser="NPK at planting (about 2–3 bags/ha) and sulphate of ammonia 4 weeks later.",
        weeding="Two weedings by 6 weeks; watch for Striga (witchweed) and hand-pull before it seeds.",
        pests="Birds at grain fill, stem borers, head bugs and grain mould in wet harvests.",
        harvest="Cut heads when grains are hard and dry (about 100–120 days).",
        storage="Thresh and dry to 12% moisture; store in hermetic bags.",
        weather_tips=(
            "Tolerates short dry spells, but good moisture at planting matters for establishment.",
            "Avoid harvesting in wet weeks; damp heads go mouldy.",
        ),
    ),
    CropGuide(
        crop="Millet",
        summary="The hardiest cereal for the Sudan and Guinea savannah; very drought tolerant.",
        land_prep="Light ploughing or ridging; millet does well on sandy soils.",
        planting="Plant early with the first established rains; 4–6 seeds per hill, thin to 3.",
        spacing="75–90 cm between rows, 30–50 cm within rows.",
        fertiliser="Small doses work well: a bottle cap of NPK per hill at planting (micro-dosing), plus manure.",
        weeding="Weed twice in the first 5 weeks.",
        pests="Downy mildew, head miners and birds; use treated seed.",
        harvest="Harvest heads when dry (about 75–100 days for early types).",
        storage="Store heads or threshed grain dry, raised off the floor.",
        weather_tips=(
            "Needs little water, but a long dry spell right after sowing may require replanting.",
            "Early planting lets the crop finish before the rains stop.",
        ),
    ),
    CropGuide(
        crop="Cassava",
        summary="Staple root crop, very drought tolerant once established; can stay in the ground for months.",
        land_prep="Clear and make mounds or ridges, especially where soil drains poorly.",
        planting="Plant 25 cm stem cuttings from healthy, mature (8–18 month) plants, angled or flat, at the start of the rains.",
        spacing="1 m × 1 m (10,000 plants/ha).",
        fertiliser="NPK 15-15-15 at 4–8 weeks after planting on poor soils; manure works well.",
        weeding="Keep weed-free for the first 3–4 months (2–3 weedings).",
        pests="Use disease-free cuttings to avoid cassava mosaic disease; watch for mealybugs and green mites in the dry season.",
        harvest="Harvest from 9–18 months depending on variety.",
        storage="Roots spoil within 2–3 days of harvest; process quickly into gari, kokonte or chips.",
        weather_tips=(
            "Cuttings need moist soil for the first 2–3 weeks to sprout.",
            "Waterlogging rots roots; use mounds in wet, low-lying fields.",
        ),
    ),
    CropGuide(
        crop="Yam",
        summary="High-value tuber of the transition and Guinea savannah; needs well-drained, fertile soil.",
        land_prep="Make large mounds (about 1 m wide, 60–80 cm high) or ridges.",
        planting="Plant setts or seed yams (200–500 g) early in the season; cover with soil and a little mulch.",
        spacing="1 m × 1 m between mounds.",
        fertiliser="Respond well to manure; NPK about 6–8 weeks after sprouting on poorer soils.",
        weeding="Weed 2–3 times; avoid damaging tubers.",
        pests="Nematodes, yam beetles and anthracnose; select clean seed yams.",
        harvest="Harvest 7–9 months after planting when vines yellow and dry.",
        storage="Store in a shaded, airy yam barn; handle gently to avoid bruising.",
        weather_tips=(
            "Stake vines before strong winds.",
            "A dry spell soon after sprouting stresses young vines; mulch mounds.",
        ),
    ),
    CropGuide(
        crop="Cocoa",
        summary="Ghana's key export tree crop of the forest zones; seedlings need shade and steady moisture.",
        land_prep="Plant shade (plantain, cocoyam or shade trees) a season before cocoa seedlings.",
        planting="Transplant 4–6 month-old seedlings at the start of the rainy season.",
        spacing="3 m × 3 m (about 1,100 trees/ha).",
        fertiliser="Follow COCOBOD recommendations for cocoa fertiliser on bearing trees.",
        weeding="Slash weeds 3–4 times a year in young farms.",
        pests="Black pod disease in wet weather, capsids (mirids) and swollen shoot virus; remove infected pods regularly.",
        harvest="Harvest ripe pods every 2–3 weeks in the main crop (Oct–Feb) and light crop (May–Aug).",
        storage="Ferment beans 6 days under plantain leaves, then sun-dry 7–10 days to 7% moisture.",
        weather_tips=(
            "Wet, humid weeks raise black pod risk; remove diseased pods and spray as advised.",
            "Long dry spells and hot dry harmattan winds stress seedlings; keep shade and mulch.",
        ),
    ),
    CropGuide(
        crop="Groundnut",
        summary="Important legume and cash crop of the north and coast; fixes nitrogen.",
        land_prep="Plough and ridge or flat-plant on light, well-drained soils.",
        planting="Shell just before planting; sow 1–2 seeds per hole, 3–5 cm deep.",
        spacing="50–60 cm between rows, 10–20 cm within rows.",
        fertiliser="Single superphosphate at planting; gypsum at flowering helps pod filling.",
        weeding="Weed at 3 and 6 weeks; avoid disturbing pegs after flowering.",
        pests="Rosette virus (plant early and densely), leaf spot, and termites.",
        harvest="Lift when most pods have dark inner shells (about 90–120 days).",
        storage="Dry quickly to avoid aflatoxin moulds; store clean, dry pods in bags off the ground.",
        weather_tips=(
            "Needs moisture at flowering and pegging.",
            "Harvesting in a dry week reduces aflatoxin risk.",
        ),
    ),
    CropGuide(
        crop="Cowpea",
        summary="Fast, drought-tolerant legume; good for food and soil improvement.",
        land_prep="Light ploughing; plant on flat or ridges.",
        planting="Sow 2–3 seeds per hill when rains are steady; later planting avoids pod rot.",
        spacing="60 cm between rows, 20 cm within rows.",
        fertiliser="Little nitrogen needed; single superphosphate at planting helps.",
        weeding="Two weedings by 5 weeks.",
        pests="Aphids, thrips at flowering and pod borers (Maruca); spray at flower bud and podding stages if needed.",
        harvest="Pick dry pods as they mature (60–90 days).",
        storage="Store in hermetic (PICS) bags to stop bruchid weevils.",
        weather_tips=(
            "Wet weather at podding causes rot; time planting so pods mature in drier weeks.",
            "Spraying needs a dry, calm day.",
        ),
    ),
    CropGuide(
        crop="Soybean",
        summary="Legume grown mainly in the north and transition zone; valuable cash crop.",
        land_prep="Plough and harrow to a fine seedbed.",
        planting="Sow 2–3 cm deep in moist soil; inoculate seed with rhizobium where available.",
        spacing="60 cm between rows, 5–10 cm within rows.",
        fertiliser="Phosphorus (e.g. TSP) at planting; little nitrogen needed when inoculated.",
        weeding="Weed at 2–3 and 5–6 weeks.",
        pests="Rust in humid weather, pod-sucking bugs.",
        harvest="Harvest when leaves fall and pods turn brown (about 100–120 days); don't wait, pods shatter.",
        storage="Dry beans to 12% moisture before bagging.",
        weather_tips=(
            "Needs good moisture at planting and pod filling.",
            "Harvest in dry weather to avoid seed damage.",
        ),
    ),
    CropGuide(
        crop="Tomato",
        summary="High-value vegetable; best in the cooler, drier months with irrigation.",
        land_prep="Prepare raised beds with plenty of manure.",
        planting="Raise seedlings in a nursery and transplant at 4–5 weeks, in the evening.",
        spacing="60–75 cm between rows, 45–50 cm within rows.",
        fertiliser="Manure plus NPK at transplanting; potassium-rich top-dressing at fruiting.",
        weeding="Keep beds weed-free; mulch to save water and reduce disease.",
        pests="Tuta absoluta (leaf miner), whiteflies, bacterial wilt and blight in wet weather; rotate fields.",
        harvest="Pick at the pink-to-red stage, from about 70–90 days.",
        storage="Pack in ventilated crates in shade; sell or process quickly.",
        weather_tips=(
            "Heat above 32 °C causes flower drop; water in the evening and use shade.",
            "Heavy rain spreads blight; avoid overhead watering and improve drainage.",
        ),
    ),
]

# Section headings shown on the Crop Guides page, in order.
SECTIONS: list[tuple[str, str, str]] = [
    ("🚜", "Land preparation", "land_prep"),
    ("🌱", "Planting", "planting"),
    ("📏", "Spacing", "spacing"),
    ("🧪", "Fertiliser", "fertiliser"),
    ("🌿", "Weeding", "weeding"),
    ("🐛", "Pests & diseases", "pests"),
    ("🧺", "Harvest", "harvest"),
    ("🏚️", "Storage", "storage"),
]


def guide_for(crop: str) -> CropGuide | None:
    return next((g for g in CROP_GUIDES if g.crop == crop), None)
