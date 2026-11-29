"""Weekly SMS + phone-call job for registered farmers, sent through Twilio.

Settings (in .env): TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_FROM_NUMBER and, for local-language
audio on phone calls, PUBLIC_AUDIO_BASE_URL (a public web link to the audio_out folder; see README).
"""

from __future__ import annotations

import datetime as dt
import os
import re
from pathlib import Path
from typing import Callable

import requests

from data.locations import get_location, is_rainy_season
from modules import ai, api, farmers_db
from modules.agriculture import farmer_messages, summarize_week
from modules.weekly_messages import (
    ACCRA,
    Broadcast,
    Farmer,
    broadcast_keys,
    key,
    pending_deliveries,
    say_twiml,
    sending_open,
    sms_body,
    voice_twiml,
    week_start_accra,
    with_official_note,
)

ROOT = Path(__file__).resolve().parents[1]
AUDIO_DIR = ROOT / "audio_out"
TWILIO_API = "https://api.twilio.com/2010-04-01"

Log = Callable[[str], None]


class TwilioError(Exception):
    pass


def twilio_configured() -> bool:
    return all(os.getenv(k, "").strip() for k in ("TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_FROM_NUMBER"))


def _twilio(path: str, form: dict[str, str]) -> str:
    sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    if not sid or not token:
        raise TwilioError("Twilio is not set up. Add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER to .env.")
    try:
        res = requests.post(f"{TWILIO_API}/Accounts/{sid}/{path}", data=form, auth=(sid, token), timeout=30)
    except requests.RequestException as err:
        raise TwilioError("Could not reach Twilio. Check your internet connection.") from err
    if not res.ok:
        try:
            msg = res.json().get("message", res.text)
        except ValueError:
            msg = res.text
        raise TwilioError(f"Twilio error {res.status_code}: {str(msg)[:200]}")
    return str(res.json().get("sid", ""))


def send_sms(to: str, body: str) -> str:
    return _twilio("Messages.json", {"To": to, "From": os.getenv("TWILIO_FROM_NUMBER", "").strip(), "Body": sms_body(body)})


def place_call(to: str, twiml: str) -> str:
    return _twilio("Calls.json", {"To": to, "From": os.getenv("TWILIO_FROM_NUMBER", "").strip(), "Twiml": twiml})


def english_message(location_name: str, now: dt.datetime) -> str:
    loc = get_location(location_name)
    days = api.fetch_forecast(loc)["daily"]
    month = now.astimezone(ACCRA).month - 1
    week = summarize_week(days)
    return with_official_note(" ".join(farmer_messages(loc, week, is_rainy_season(loc.rainfall_pattern, month))))


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def audio_url(audio_file: str | None) -> str | None:
    base = os.getenv("PUBLIC_AUDIO_BASE_URL", "").strip().rstrip("/")
    return f"{base}/{audio_file}" if base and audio_file else None


def prepare_broadcasts(week: str, farmers: list[Farmer], now: dt.datetime, log: Log,
                       message_for: Callable[[str, dt.datetime], str] = english_message) -> list[Broadcast]:
    """Build (or reuse) one translated message, plus audio when needed, per town + language."""
    saved = {key(b.location, b.language): b for b in farmers_db.get_broadcasts(week)}
    out: list[Broadcast] = []
    for g in broadcast_keys(farmers):
        k = key(g["location"], g["language"])
        b = saved.get(k)
        if b is None:
            english = message_for(g["location"], now)
            text = english
            if g["language"] != "English":
                try:
                    text = ai.translate(english, g["language"])
                except ai.AIError as err:
                    log(f"⚠️ {g['location']} / {g['language']}: translation failed ({err}). Using English.")
            b = Broadcast(g["location"], g["language"], english, text, None, True)
            log(f"✅ Message ready for {g['location']} in {g['language']}.")
        if g["needs_audio"] and not b.audio_file and ai.is_configured():
            try:
                audio, mime = ai.speak(b.text, g["language"])
                ext = "mp3" if "mpeg" in mime else "wav"
                rel = f"{week}/{_slug(g['location'])}-{_slug(g['language'])}.{ext}"
                (AUDIO_DIR / week).mkdir(parents=True, exist_ok=True)
                (AUDIO_DIR / rel).write_bytes(audio)
                b.audio_file = rel
                log(f"🔊 Audio recorded for {g['location']} in {g['language']}.")
            except ai.AIError as err:
                log(f"⚠️ {g['location']} / {g['language']}: audio failed ({err}). Calls will read the English text.")
        farmers_db.save_broadcast(week, b)
        out.append(b)
    return out


def run_weekly(send: bool = False, force: bool = False, now: dt.datetime | None = None, log: Log = print,
               message_for: Callable[[str, dt.datetime], str] = english_message) -> dict:
    """Prepare this week's messages and (only with send=True) text/call every registered farmer once."""
    now = now or dt.datetime.now(dt.timezone.utc)
    week = week_start_accra(now)
    if not force and not sending_open(now):
        log("Not sending: weekly messages go out on Monday from 06:00 Ghana time. Use --force to run now.")
        return {"week": week, "status": "closed", "sent": 0, "failed": 0, "pending": 0}
    farmers = farmers_db.list_farmers()
    if not farmers:
        log("No registered farmers yet.")
        return {"week": week, "status": "empty", "sent": 0, "failed": 0, "pending": 0}
    broadcasts = prepare_broadcasts(week, farmers, now, log, message_for)
    todo = pending_deliveries(farmers, broadcasts, farmers_db.done_keys(week))
    if not send:
        for f, b, channel in todo:
            log(f"[preview] {channel.upper()} to {f.full_name} ({f.phone}) in {b.language}: {b.text[:80]}…")
        log(f"Preview only: {len(todo)} message(s) would be sent. Nothing was sent.")
        return {"week": week, "status": "preview", "sent": 0, "failed": 0, "pending": len(todo)}
    if not twilio_configured():
        raise TwilioError("Twilio is not set up. Add TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN and TWILIO_FROM_NUMBER to .env.")
    sent = failed = 0
    for f, b, channel in todo:
        if not farmers_db.claim(week, f.id, channel):
            continue
        try:
            if channel == "sms":
                sid = send_sms(f.phone, b.text)
            else:
                url = audio_url(b.audio_file)
                sid = place_call(f.phone, voice_twiml(url) if url else say_twiml(b.english))
            farmers_db.finish(week, f.id, channel, "sent", sid)
            sent += 1
            log(f"📤 {channel.upper()} sent to {f.full_name}.")
        except TwilioError as err:
            farmers_db.finish(week, f.id, channel, "failed", None, str(err))
            failed += 1
            log(f"❌ {channel.upper()} to {f.full_name} failed: {err}")
            if "401" in str(err) or "403" in str(err):
                log("Stopping: Twilio rejected the account details. Check .env.")
                break
    log(f"Done: {sent} sent, {failed} failed.")
    return {"week": week, "status": "sent", "sent": sent, "failed": failed, "pending": len(todo) - sent - failed}
