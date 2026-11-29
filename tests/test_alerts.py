from modules.alerts import evaluate_alerts, overall_level


def _ids(alerts):
    return {a.id: a.level for a in alerts}


def test_heavy_rain_levels(days_factory):
    assert "heavy-rain" not in _ids(evaluate_alerts(days_factory(rain=[29, 0, 0, 0, 0, 0, 0]), False))
    assert _ids(evaluate_alerts(days_factory(rain=[30, 0, 0, 0, 0, 0, 0]), False))["heavy-rain"] == "Moderate"
    assert _ids(evaluate_alerts(days_factory(rain=[50, 0, 0, 0, 0, 0, 0]), False))["heavy-rain"] == "High"


def test_weekly_rain(days_factory):
    assert _ids(evaluate_alerts(days_factory(rain=[20] * 5 + [0, 0]), False))["rain-week"] == "Moderate"
    assert _ids(evaluate_alerts(days_factory(rain=[25] * 6 + [0]), False))["rain-week"] == "High"


def test_heat_levels(days_factory):
    assert _ids(evaluate_alerts(days_factory(tmax=[35] + [30] * 6), False))["heat"] == "Moderate"
    assert _ids(evaluate_alerts(days_factory(tmax=[38] + [30] * 6), False))["heat"] == "High"


def test_thunderstorm_and_hail(days_factory):
    assert _ids(evaluate_alerts(days_factory(codes=[95, 2, 2, 2, 2, 2, 2]), False))["thunderstorm"] == "Moderate"
    assert _ids(evaluate_alerts(days_factory(codes=[96, 2, 2, 2, 2, 2, 2]), False))["thunderstorm"] == "High"


def test_dry_spell_only_in_rainy_season(days_factory):
    dry = days_factory(rain=[0] * 7)
    assert "dry-spell" not in _ids(evaluate_alerts(dry, False))
    assert _ids(evaluate_alerts(dry, True))["dry-spell"] == "High"
    five = days_factory(rain=[5, 0, 0, 0, 0, 0, 5])
    assert _ids(evaluate_alerts(five, True))["dry-spell"] == "Moderate"


def test_overall_level_is_highest(days_factory):
    alerts = evaluate_alerts(days_factory(rain=[30, 0, 0, 0, 0, 0, 0], tmax=[38] + [30] * 6), False)
    assert overall_level(alerts) == "High"
    assert overall_level([]) == "Low"
