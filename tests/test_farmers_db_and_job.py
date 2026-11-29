import datetime as dt

import pytest

from modules import ai, farmers_db, messaging

MONDAY = dt.datetime(2026, 11, 23, 7, 0, tzinfo=dt.timezone.utc)


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setenv("GCI_DB_PATH", str(tmp_path / "farmers.db"))
    monkeypatch.setattr(messaging, "AUDIO_DIR", tmp_path / "audio")
    for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER", "PUBLIC_AUDIO_BASE_URL"):
        monkeypatch.delenv(k, raising=False)


def test_duplicate_phone_is_rejected():
    farmers_db.add_farmer("Ama", "+233241234567", "Kumasi", "Ashanti", ["Maize"], "Twi", True, False)
    with pytest.raises(farmers_db.DuplicatePhoneError):
        farmers_db.add_farmer("Ama 2", "+233241234567", "Kumasi", "Ashanti", [], "Twi", True, False)


def test_claim_only_once_per_week_and_channel():
    fid = farmers_db.add_farmer("Ama", "+233241234567", "Kumasi", "Ashanti", [], "Twi", True, False)
    assert farmers_db.claim("2026-11-23", fid, "sms") is True
    assert farmers_db.claim("2026-11-23", fid, "sms") is False
    assert farmers_db.claim("2026-11-30", fid, "sms") is True


def test_job_does_not_run_outside_monday_morning():
    farmers_db.add_farmer("Ama", "+233241234567", "Kumasi", "Ashanti", [], "Twi", True, False)
    res = messaging.run_weekly(send=True, now=dt.datetime(2026, 11, 24, 9, 0, tzinfo=dt.timezone.utc), log=lambda m: None)
    assert res["status"] == "closed"


def test_preview_sends_nothing_and_translation_falls_back_to_english(monkeypatch):
    farmers_db.add_farmer("Ama", "+233241234567", "Kumasi", "Ashanti", [], "Twi", True, False)

    def broken(text, lang):
        raise ai.AIError("no key")

    monkeypatch.setattr(ai, "translate", broken)
    monkeypatch.setattr(messaging, "send_sms", lambda *a: pytest.fail("preview must not send"))
    res = messaging.run_weekly(send=False, now=MONDAY, log=lambda m: None, message_for=lambda loc, now: f"{loc}: rain.")
    assert res == {"week": "2026-11-23", "status": "preview", "sent": 0, "failed": 0, "pending": 1}
    assert farmers_db.get_broadcasts("2026-11-23")[0].text == "Kumasi: rain."


def test_send_texts_and_calls_each_farmer_once(monkeypatch):
    farmers_db.add_farmer("Ama", "+233241234567", "Kumasi", "Ashanti", [], "Twi", True, True)
    for k, v in {"TWILIO_ACCOUNT_SID": "AC1", "TWILIO_AUTH_TOKEN": "t", "TWILIO_FROM_NUMBER": "+1555"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(ai, "translate", lambda text, lang: "Twi text")
    monkeypatch.setattr(ai, "is_configured", lambda: False)  # no audio: call reads English
    sms, calls = [], []
    monkeypatch.setattr(messaging, "send_sms", lambda to, body: sms.append((to, body)) or "SM1")
    monkeypatch.setattr(messaging, "place_call", lambda to, twiml: calls.append((to, twiml)) or "CA1")
    msg = lambda loc, now: f"{loc}: rain."  # noqa: E731
    first = messaging.run_weekly(send=True, now=MONDAY, log=lambda m: None, message_for=msg)
    again = messaging.run_weekly(send=True, now=MONDAY, log=lambda m: None, message_for=msg)
    assert first["sent"] == 2 and again["sent"] == 0
    assert sms == [("+233241234567", "Twi text")]
    assert "<Say" in calls[0][1] and "Kumasi: rain." in calls[0][1]
