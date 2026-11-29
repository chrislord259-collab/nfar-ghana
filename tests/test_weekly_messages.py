import datetime as dt

from modules.weekly_messages import (
    OFFICIAL_NOTE,
    SMS_MAX_CHARS,
    Broadcast,
    Farmer,
    broadcast_keys,
    pending_deliveries,
    say_twiml,
    sending_open,
    sms_body,
    voice_twiml,
    week_start_accra,
    with_official_note,
)

UTC = dt.timezone.utc


def f(id_, loc="Kumasi", lang="Twi", sms=True, voice=False):
    return Farmer(id_, f"Farmer {id_}", f"+23324000000{id_}", loc, lang, sms, voice)


def test_week_starts_on_monday_ghana_time():
    assert week_start_accra(dt.datetime(2026, 11, 22, 11, 0, tzinfo=UTC)) == "2026-11-16"  # Sunday
    assert week_start_accra(dt.datetime(2026, 11, 23, 6, 0, tzinfo=UTC)) == "2026-11-23"  # Monday


def test_sending_opens_monday_from_six_am():
    assert not sending_open(dt.datetime(2026, 11, 23, 5, 59, tzinfo=UTC))
    assert sending_open(dt.datetime(2026, 11, 23, 6, 0, tzinfo=UTC))
    assert not sending_open(dt.datetime(2026, 11, 24, 9, 0, tzinfo=UTC))


def test_one_message_per_town_and_language_with_audio_only_for_voice():
    groups = broadcast_keys([f(1), f(2, voice=True), f(3, loc="Tamale", lang="Dagbani"), f(4, sms=False)])
    assert len(groups) == 2
    kumasi = next(g for g in groups if g["location"] == "Kumasi")
    assert kumasi["needs_audio"] is True
    assert next(g for g in groups if g["location"] == "Tamale")["needs_audio"] is False


def test_pending_never_repeats_and_waits_for_ready():
    farmers = [f(1, voice=True), f(2, loc="Tamale", lang="Dagbani")]
    ready = Broadcast("Kumasi", "Twi", "en", "tw", None, True)
    not_ready = Broadcast("Tamale", "Dagbani", "en", "dg", None, False)
    todo = pending_deliveries(farmers, [ready, not_ready], done={"1|sms"})
    assert [(x[0].id, x[2]) for x in todo] == [(1, "voice")]


def test_message_ends_with_official_note_and_fits_sms():
    assert with_official_note("Rain this week.").endswith(OFFICIAL_NOTE)
    assert len(sms_body("x" * 2000)) == SMS_MAX_CHARS


def test_twiml_is_escaped():
    assert "&amp;" in voice_twiml("https://a.b/x.wav?a=1&b=2")
    assert "<Play" in voice_twiml("https://a.b/x.wav")
    assert "&lt;b&gt;" in say_twiml("<b>")
