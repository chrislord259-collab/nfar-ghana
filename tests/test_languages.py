from modules.languages import LANGUAGE_IDS, REGION_LANGUAGE, language_for_region, normalise_ghana_phone, sms_segments
from data.locations import REGIONS


def test_every_region_has_a_supported_language():
    assert set(REGION_LANGUAGE) == set(REGIONS)
    assert all(lang in LANGUAGE_IDS for lang in REGION_LANGUAGE.values())


def test_region_language_examples():
    assert language_for_region("Ashanti") == "Twi"
    assert language_for_region("Greater Accra") == "Ga"
    assert language_for_region("Volta") == "Ewe"
    assert language_for_region("Northern") == "Dagbani"
    assert language_for_region("Unknown") == "English"


def test_phone_normalisation():
    assert normalise_ghana_phone("024 123 4567") == "+233241234567"
    assert normalise_ghana_phone("241234567") == "+233241234567"
    assert normalise_ghana_phone("+233 24 123 4567") == "+233241234567"
    assert normalise_ghana_phone("233241234567") == "+233241234567"
    assert normalise_ghana_phone("00233241234567") == "+233241234567"
    assert normalise_ghana_phone("12345") is None
    assert normalise_ghana_phone("0911234567") is None


def test_sms_segments():
    assert sms_segments("") == 0
    assert sms_segments("a" * 160) == 1
    assert sms_segments("a" * 161) == 2
    assert sms_segments("ɛ" * 70) == 1  # Twi/Ewe letters force the 70-character limit
    assert sms_segments("ɛ" * 71) == 2
