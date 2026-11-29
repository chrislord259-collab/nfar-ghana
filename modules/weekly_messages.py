"""Rules for the automatic weekly SMS + voice messages to registered farmers (pure functions, tested)."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

ACCRA = ZoneInfo("Africa/Accra")
SEND_WEEKDAY = 0  # Monday (Python: Monday == 0)
SEND_HOUR_ACCRA = 6  # sending starts 06:00 Ghana time
SMS_MAX_CHARS = 1600  # Twilio's maximum SMS body
OFFICIAL_NOTE = "Official warnings: GMet and NADMO."


@dataclass(frozen=True)
class Farmer:
    id: int
    full_name: str
    phone: str
    location: str
    language: str
    sms_opt_in: bool
    voice_opt_in: bool


@dataclass
class Broadcast:
    location: str
    language: str
    english: str
    text: str
    audio_file: str | None = None
    ready: bool = False


def _accra(now: dt.datetime) -> dt.datetime:
    if now.tzinfo is None:
        now = now.replace(tzinfo=dt.timezone.utc)
    return now.astimezone(ACCRA)


def week_start_accra(now: dt.datetime) -> str:
    """Monday (YYYY-MM-DD) of the week containing `now`, in Ghana time."""
    d = _accra(now).date()
    return (d - dt.timedelta(days=d.weekday())).isoformat()


def sending_open(now: dt.datetime) -> bool:
    a = _accra(now)
    return a.weekday() == SEND_WEEKDAY and a.hour >= SEND_HOUR_ACCRA


def key(location: str, language: str) -> str:
    return f"{location}|{language}"


def broadcast_keys(farmers: list[Farmer]) -> list[dict]:
    """One message per town + language; audio only where somebody chose voice."""
    groups: dict[str, dict] = {}
    for f in farmers:
        if not f.sms_opt_in and not f.voice_opt_in:
            continue
        k = key(f.location, f.language)
        if k in groups:
            groups[k]["needs_audio"] = groups[k]["needs_audio"] or f.voice_opt_in
        else:
            groups[k] = {"location": f.location, "language": f.language, "needs_audio": f.voice_opt_in}
    return list(groups.values())


def pending_deliveries(farmers: list[Farmer], broadcasts: list[Broadcast], done: set[str]) -> list[tuple[Farmer, Broadcast, str]]:
    """SMS and calls still owed this week, for ready messages. Never repeats a farmer+channel."""
    by_key = {key(b.location, b.language): b for b in broadcasts}
    out: list[tuple[Farmer, Broadcast, str]] = []
    for f in farmers:
        b = by_key.get(key(f.location, f.language))
        if not b or not b.ready:
            continue
        if f.sms_opt_in and f"{f.id}|sms" not in done:
            out.append((f, b, "sms"))
        if f.voice_opt_in and f"{f.id}|voice" not in done:
            out.append((f, b, "voice"))
    return out


def with_official_note(english: str) -> str:
    return f"{english.strip()} {OFFICIAL_NOTE}"


def sms_body(text: str) -> str:
    t = text.strip()
    return t if len(t) <= SMS_MAX_CHARS else t[: SMS_MAX_CHARS - 1] + "…"


def voice_twiml(audio_url: str) -> str:
    """Phone call: play the recorded local-language message twice so farmers catch it."""
    return f'<Response><Pause length="1"/><Play loop="2">{escape(audio_url, {chr(34): "&quot;"})}</Play></Response>'


def say_twiml(text: str) -> str:
    """Fallback call when no public audio link is set up: Twilio reads the English message aloud."""
    return f'<Response><Pause length="1"/><Say voice="alice" language="en-GB" loop="2">{escape(text)}</Say></Response>'
