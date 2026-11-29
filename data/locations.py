"""37 locations in all 16 regions of Ghana, agro-ecological zones, rainfall regimes and seasons."""

from __future__ import annotations

from dataclasses import dataclass

REGIONS: list[str] = [
    "Greater Accra", "Central", "Western", "Western North", "Eastern", "Volta", "Oti", "Ashanti",
    "Ahafo", "Bono", "Bono East", "Northern", "Savannah", "North East", "Upper East", "Upper West",
]

ZONES: list[str] = [
    "Coastal Savannah", "Rainforest", "Deciduous Forest", "Transition", "Guinea Savannah", "Sudan Savannah",
]


@dataclass(frozen=True)
class Location:
    name: str
    region: str
    zone: str
    rainfall_pattern: str  # "Bimodal" or "Unimodal"
    latitude: float
    longitude: float

    @property
    def label(self) -> str:
        return f"{self.name} ({self.region})"


_RAW = [
    ("Accra", "Greater Accra", "Coastal Savannah", "Bimodal", 5.6037, -0.187),
    ("Tema", "Greater Accra", "Coastal Savannah", "Bimodal", 5.6698, -0.0166),
    ("Ada Foah", "Greater Accra", "Coastal Savannah", "Bimodal", 5.7833, 0.6333),
    ("Cape Coast", "Central", "Coastal Savannah", "Bimodal", 5.1053, -1.2466),
    ("Winneba", "Central", "Coastal Savannah", "Bimodal", 5.3511, -0.6231),
    ("Assin Fosu", "Central", "Deciduous Forest", "Bimodal", 5.7, -1.2833),
    ("Takoradi", "Western", "Rainforest", "Bimodal", 4.8845, -1.7554),
    ("Tarkwa", "Western", "Rainforest", "Bimodal", 5.3, -1.9833),
    ("Axim", "Western", "Rainforest", "Bimodal", 4.8667, -2.2333),
    ("Sefwi Wiawso", "Western North", "Rainforest", "Bimodal", 6.2, -2.4833),
    ("Bibiani", "Western North", "Deciduous Forest", "Bimodal", 6.4667, -2.3167),
    ("Koforidua", "Eastern", "Deciduous Forest", "Bimodal", 6.094, -0.2591),
    ("Nkawkaw", "Eastern", "Deciduous Forest", "Bimodal", 6.55, -0.7667),
    ("Akosombo", "Eastern", "Transition", "Bimodal", 6.3, 0.05),
    ("Ho", "Volta", "Deciduous Forest", "Bimodal", 6.6008, 0.4713),
    ("Keta", "Volta", "Coastal Savannah", "Bimodal", 5.9178, 0.9879),
    ("Hohoe", "Volta", "Deciduous Forest", "Bimodal", 7.1519, 0.4736),
    ("Dambai", "Oti", "Guinea Savannah", "Unimodal", 8.07, 0.18),
    ("Nkwanta", "Oti", "Transition", "Bimodal", 8.2667, 0.5167),
    ("Kumasi", "Ashanti", "Deciduous Forest", "Bimodal", 6.6885, -1.6244),
    ("Obuasi", "Ashanti", "Deciduous Forest", "Bimodal", 6.206, -1.663),
    ("Ejura", "Ashanti", "Transition", "Bimodal", 7.3833, -1.3667),
    ("Goaso", "Ahafo", "Deciduous Forest", "Bimodal", 6.8036, -2.5172),
    ("Sunyani", "Bono", "Deciduous Forest", "Bimodal", 7.3399, -2.3268),
    ("Berekum", "Bono", "Transition", "Bimodal", 7.45, -2.5833),
    ("Techiman", "Bono East", "Transition", "Bimodal", 7.5833, -1.9333),
    ("Kintampo", "Bono East", "Transition", "Bimodal", 8.0563, -1.7306),
    ("Tamale", "Northern", "Guinea Savannah", "Unimodal", 9.4008, -0.8393),
    ("Yendi", "Northern", "Guinea Savannah", "Unimodal", 9.4427, -0.0099),
    ("Damongo", "Savannah", "Guinea Savannah", "Unimodal", 9.0833, -1.8167),
    ("Bole", "Savannah", "Guinea Savannah", "Unimodal", 9.0333, -2.4833),
    ("Nalerigu", "North East", "Guinea Savannah", "Unimodal", 10.5272, -0.3698),
    ("Walewale", "North East", "Guinea Savannah", "Unimodal", 10.35, -0.8),
    ("Bolgatanga", "Upper East", "Sudan Savannah", "Unimodal", 10.7856, -0.8514),
    ("Navrongo", "Upper East", "Sudan Savannah", "Unimodal", 10.8956, -1.0921),
    ("Wa", "Upper West", "Guinea Savannah", "Unimodal", 10.0601, -2.5099),
    ("Tumu", "Upper West", "Sudan Savannah", "Unimodal", 10.8833, -1.9833),
]

LOCATIONS: list[Location] = [Location(*row) for row in _RAW]
_BY_NAME: dict[str, Location] = {loc.name: loc for loc in LOCATIONS}

DEFAULT_LOCATION = "Accra"


def location_names() -> list[str]:
    """Names ordered by region (north-south order of REGIONS), then as listed."""
    return [loc.name for region in REGIONS for loc in LOCATIONS if loc.region == region]


def get_location(name: str | None) -> Location:
    return _BY_NAME.get(name or "", _BY_NAME[DEFAULT_LOCATION])


# ---------------------------------------------------------------------------
# Seasons (index 0 = January)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Season:
    kind: str  # dry | major | minor | break | rainy
    name: str
    description: str


_B_DRY = Season("dry", "Main dry season (Harmattan)",
                "Dry, dusty north-east trade winds. Little rain, hazy skies and cool nights. Land preparation time.")
_B_MAJOR = Season("major", "Major rainy season",
                  "Main planting season in the south. Rains build from March and peak in May–June.")
_B_BREAK = Season("break", "Little dry season (August break)",
                  "A short, cooler and drier spell between the two rainy seasons. Good for harvesting and drying.")
_B_MINOR = Season("minor", "Minor rainy season",
                  "Second, shorter rainy season. Planting of quick-maturing crops and second-season maize.")
_U_DRY = Season("dry", "Dry season (Harmattan)",
                "Long hot, dry season with dusty Harmattan winds. Very low humidity; water and fodder become scarce.")
_U_RAINY = Season("rainy", "Rainy season",
                  "Single rainy season in the north. Rains start around May and peak in August–September.")

SEASONAL_CALENDAR: dict[str, list[Season]] = {
    "Bimodal": [_B_DRY, _B_DRY, _B_MAJOR, _B_MAJOR, _B_MAJOR, _B_MAJOR, _B_MAJOR, _B_BREAK,
                _B_MINOR, _B_MINOR, _B_MINOR, _B_DRY],
    "Unimodal": [_U_DRY, _U_DRY, _U_DRY, _U_DRY, _U_RAINY, _U_RAINY, _U_RAINY, _U_RAINY,
                 _U_RAINY, _U_RAINY, _U_DRY, _U_DRY],
}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def season_for(pattern: str, month_index: int) -> Season:
    """month_index: 0 = January."""
    return SEASONAL_CALENDAR[pattern][month_index % 12]


def is_rainy_season(pattern: str, month_index: int) -> bool:
    return season_for(pattern, month_index).kind in ("major", "minor", "rainy")
