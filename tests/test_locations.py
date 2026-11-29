from data.locations import LOCATIONS, REGIONS, get_location, is_rainy_season, location_names


def test_37_locations_in_16_regions():
    assert len(LOCATIONS) == 37
    assert len(REGIONS) == 16
    assert {l.region for l in LOCATIONS} == set(REGIONS)


def test_unknown_location_falls_back_to_accra():
    assert get_location("Nowhere").name == "Accra"
    assert len(location_names()) == 37


def test_seasons():
    assert is_rainy_season("Bimodal", 5)  # June, major season
    assert not is_rainy_season("Bimodal", 7)  # August break
    assert not is_rainy_season("Unimodal", 1)  # February, Harmattan
    assert is_rainy_season("Unimodal", 7)  # August
