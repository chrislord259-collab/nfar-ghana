"""Ghanaian message languages, region -> language mapping, phone numbers and SMS length."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Language:
    id: str
    label: str
    tts_hint: str  # tells the AI voice how to pronounce it


LANGUAGES: list[Language] = [
    Language("English", "English", "Ghanaian English"),
    Language("Twi", "Twi (Asante/Akuapem)", "Asante Twi, as spoken in Ghana"),
    Language("Fante", "Fante", "Fante (Mfantse), as spoken in Central Ghana"),
    Language("Ga", "Ga", "Ga, as spoken in Accra"),
    Language("Ewe", "Ewe", "Ewe, as spoken in the Volta Region of Ghana"),
    Language("Dagbani", "Dagbani", "Dagbani, as spoken in Tamale, Ghana"),
    Language("Gonja", "Gonja", "Gonja, as spoken in the Savannah Region of Ghana"),
    Language("Mampruli", "Mampruli", "Mampruli, as spoken in Nalerigu, Ghana"),
    Language("Gurene", "Gurene (Frafra)", "Gurene (Frafra), as spoken in Bolgatanga, Ghana"),
    Language("Dagaare", "Dagaare", "Dagaare, as spoken in Wa, Ghana"),
    Language("Hausa", "Hausa", "Hausa, as spoken in northern Ghana"),
]
LANGUAGE_IDS: list[str] = [lang.id for lang in LANGUAGES]

# Main local language used for messages in each of Ghana's 16 regions.
REGION_LANGUAGE: dict[str, str] = {
    "Greater Accra": "Ga",
    "Central": "Fante",
    "Western": "Fante",
    "Western North": "Twi",
    "Eastern": "Twi",
    "Volta": "Ewe",
    "Oti": "Ewe",
    "Ashanti": "Twi",
    "Ahafo": "Twi",
    "Bono": "Twi",
    "Bono East": "Twi",
    "Northern": "Dagbani",
    "Savannah": "Gonja",
    "North East": "Mampruli",
    "Upper East": "Gurene",
    "Upper West": "Dagaare",
}


def language_for_region(region: str) -> str:
    return REGION_LANGUAGE.get(region, "English")


def language_label(language_id: str) -> str:
    return next((lang.label for lang in LANGUAGES if lang.id == language_id), language_id)


def tts_hint(language_id: str) -> str:
    return next((lang.tts_hint for lang in LANGUAGES if lang.id == language_id), language_id)


_GSM = re.compile(r"^[\n\r\x20-\x7E£¥èéùìòÇØøÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉÄÖÑÜ§¿äöñüà°]*$")


def sms_segments(text: str) -> int:
    """GSM-7 text: 160 chars in one SMS (153 per part). Letters like ɛ/ɔ force UCS-2: 70 (67 per part)."""
    if not text:
        return 0
    gsm = bool(_GSM.match(text))
    single, part = (160, 153) if gsm else (70, 67)
    return 1 if len(text) <= single else math.ceil(len(text) / part)


def normalise_ghana_phone(value: str) -> str | None:
    """0241234567, 241234567, 233241234567, +233 24 123 4567 -> +233241234567 (None if invalid)."""
    digits = re.sub(r"[^\d+]", "", value or "")
    if digits.startswith("+233"):
        rest = digits[4:]
    elif digits.startswith("00233"):
        rest = digits[5:]
    elif digits.startswith("233") and len(digits) == 12:
        rest = digits[3:]
    elif digits.startswith("0"):
        rest = digits[1:]
    else:
        rest = digits
    return f"+233{rest}" if re.fullmatch(r"[2-5]\d{8}", rest) else None
