from data.locations import get_location
from modules.agriculture import CROPS, assess_risks, planting_outlook, summarize_week


def crop(name):
    return next(c for c in CROPS if c.name == name)


def test_11_crops():
    assert len(CROPS) == 11


def test_maize_favourable_in_kumasi_in_april(days_factory):
    week = summarize_week(days_factory(rain=[6] * 7))  # 42 mm
    o = planting_outlook(crop("Maize"), get_location("Kumasi"), week, 3)
    assert o.outlook == "Favourable"


def test_out_of_season(days_factory):
    week = summarize_week(days_factory(rain=[6] * 7))
    assert planting_outlook(crop("Maize"), get_location("Kumasi"), week, 0).outlook == "Out of season"


def test_cocoa_not_suited_to_tamale(days_factory):
    week = summarize_week(days_factory(rain=[6] * 7))
    o = planting_outlook(crop("Cocoa"), get_location("Tamale"), week, 5)
    assert not o.suited_to_zone


def test_risks(days_factory):
    week = summarize_week(days_factory(rain=[0] * 7, tmax=[38] + [30] * 6))
    risks = {r.name: r.level for r in assess_risks(week, True)}
    assert risks["Drought"] == "High"
    assert risks["Heat"] == "High"
    assert risks["Excess rain"] == "Low"
