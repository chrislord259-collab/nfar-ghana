"""AI farm assistant, crop advice, translation and speech.

Works with Google Gemini (free API key from https://aistudio.google.com/apikey), OpenAI,
or any OpenAI-compatible service. Settings come from the .env file (see .env.example).
"""

from __future__ import annotations


import base64
import io
import os
import time
import wave

from dataclasses import dataclass

import requests

from modules.languages import tts_hint

GEMINI_BASE = "https://generativelanguage.googleapis.com/v1beta"
PROVIDERS = {
    # provider: (chat base URL, default text model, default speech model)
    "gemini": (f"{GEMINI_BASE}/openai", "gemini-3.8-flash", "gemini-3.8-flash-tts"),
    "openai": ("https://api.openai.com/v1", "gpt-4o-mini", "gpt-4o-mini-tts"),
    "custom": ("", "", ""),
}
TIMEOUT = 90

SAFETY = """You are "Akuafo AI", the farm and weather assistant of Ghana Climate Intelligence.
Help Ghanaian smallholder farmers with practical, low-cost advice about crops, planting, pests, soil, harvest, storage and weather.
Rules:
- Be short and practical: plain sentences or a few bullet points, simple words a farmer understands.
- Weather alerts here are indicative only. For official warnings always point to the Ghana Meteorological Agency (GMet); for disasters, NADMO.
- Advice is guidance only; suggest confirming important decisions with the local agricultural extension officer (MOFA).
- Never invent exact pesticide doses; tell farmers to follow the product label and extension advice.
- If a question is unrelated to farming, weather or rural life in Ghana, briefly steer back."""


class AIError(Exception):
    """A friendly, farmer-readable AI error."""


@dataclass(frozen=True)
class AISettings:
    provider: str
    api_key: str
    base_url: str
    model: str
    tts_model: str
    voice: str


def settings() -> AISettings:
    provider = os.getenv("AI_PROVIDER", "gemini").strip().lower() or "gemini"
    if provider not in PROVIDERS:
        provider = "custom"
    base, model, tts = PROVIDERS[provider]
    default_voice = "Kore" if provider == "gemini" else "coral"
    return AISettings(
        provider=provider,
        api_key=os.getenv("AI_API_KEY", "").strip(),
        base_url=(os.getenv("AI_BASE_URL", "").strip() or base).rstrip("/"),
        model=os.getenv("AI_MODEL", "").strip() or model,
        tts_model=os.getenv("AI_TTS_MODEL", "").strip() or tts,
        voice=os.getenv("AI_VOICE", "").strip() or default_voice,
    )


def is_configured() -> bool:
    s = settings()
    return bool(s.api_key and s.base_url and s.model)


def _check(s: AISettings) -> None:
    if not s.api_key:
        raise AIError("AI is not set up yet. Add your AI_API_KEY to the .env file and restart the app (see README).")
    if not s.base_url or not s.model:
        raise AIError("AI_BASE_URL and AI_MODEL must be set in .env when AI_PROVIDER=custom.")


def _raise_for(res: requests.Response) -> None:
    if res.ok:
        return
    code = res.status_code
    if code in (401, 403):
        raise AIError("The AI service rejected the API key. Check AI_API_KEY in your .env file.")
    if code == 402:
        raise AIError("Your AI account has no credits left. Top it up with your AI provider.")
    if code == 429:
        raise AIError("The AI is busy or your free limit is reached. Please try again in a minute.")
    if code == 404:
        raise AIError("The AI model was not found. Check AI_MODEL / AI_TTS_MODEL in your .env file.")

    if code in (500, 502, 503, 504):
        raise AIError("The AI service is temporarily unavailable. Please try again shortly.")

    raise AIError(f"The AI could not answer just now (error {code}). Please try again.")




def _post(url: str, headers: dict, payload: dict) -> requests.Response:
    """Send an AI request with automatic retries for temporary failures."""

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
            res = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=TIMEOUT
            )

            if res.status_code in (500, 502, 503, 504):
                if attempt < max_attempts - 1:
                    time.sleep(2 ** (attempt + 1))
                    continue

                raise AIError(
                    "The AI service is temporarily unavailable. "
                    "Please try again shortly."
                )

            _raise_for(res)
            return res

        except requests.Timeout as err:
            if attempt < max_attempts - 1:
                time.sleep(2 ** (attempt + 1))
                continue

            raise AIError(
                "The AI service took too long to respond. Please try again."
            ) from err

        except requests.RequestException as err:
            if attempt < max_attempts - 1:
                time.sleep(2 ** (attempt + 1))
                continue

            raise AIError(
                "Could not reach the AI service. Check your internet connection."
            ) from err

    raise AIError("The AI service is temporarily unavailable. Please try again.")



def ask(instructions: str, messages: str | list[dict]) -> str:
    """One chat completion using the selected text AI provider."""

    chat_provider = os.getenv("AI_CHAT_PROVIDER", "gemini").strip().lower()

    history = (
        [{"role": "user", "content": messages}]
        if isinstance(messages, str)
        else list(messages)
    )

    # Use OpenRouter for text AI
    if chat_provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        base_url = os.getenv(
            "OPENROUTER_BASE_URL",
            "https://openrouter.ai/api/v1"
        ).strip().rstrip("/")
        model = os.getenv(
            "OPENROUTER_MODEL",
            "meta-llama/llama-3.3-70b-instruct:free"
        ).strip()

        if not api_key:
            raise AIError("OpenRouter API key is missing. Check OPENROUTER_API_KEY in your .env file.")

        if not model or not base_url:
            raise AIError("Check your OpenRouter model and base URL in the .env file.")

        res = _post(
            f"{base_url}/chat/completions",
            {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://n-far.lovable.app",
                "X-Title": "N-FAR Ghana Climate Intelligence",
            },
            {
                "model": model,
                "messages": [
                    {"role": "system", "content": instructions},
                    *history
                ],
            },
        )

    # Keep Gemini as the fallback text provider
    else:
        s = settings()
        _check(s)

        res = _post(
            f"{s.base_url}/chat/completions",
            {
                "Authorization": f"Bearer {s.api_key}",
                "Content-Type": "application/json"
            },
            {
                "model": s.model,
                "messages": [
                    {"role": "system", "content": instructions},
                    *history
                ],
            },
        )

    try:
        answer = res.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as err:
        raise AIError("The AI returned an unexpected answer. Please try again.") from err

    if not answer.strip():
        raise AIError("The AI returned an empty answer. Please try again.")

    return answer.strip()



def language_rule(language: str) -> str:
    if language == "English":
        return "Answer in simple English."
    return (
        f"Answer in {language} as spoken in Ghana (use correct letters such as ɛ and ɔ where the language uses them). "
        f"Keep crop names that have no {language} word in English."
    )


@dataclass(frozen=True)
class FarmContext:
    location: str
    zone: str
    season: str
    weather: str = ""

    def describe(self) -> str:
        text = f"Farmer's location: {self.location} ({self.zone} zone). Season now: {self.season}."
        return text + (f"\nThis week's forecast summary: {self.weather}" if self.weather else "")


def weather_summary(week) -> str:
    """Short text from modules.agriculture.WeekSummary for AI prompts."""
    return (
        f"{week.total_rain:.0f} mm rain over {week.rainy_days} rainy days (wettest day {week.max_day_rain:.0f} mm), "
        f"longest dry spell {week.dry_spell} days, hottest {week.hottest:.0f}°C, thunderstorm days {week.storms}, "
        f"water balance {week.water_balance:+.0f} mm."
    )


def ask_assistant(messages: list[dict], ctx: FarmContext, language: str) -> str:
    messages = [m for m in messages if m.get("content")][-16:]
    return ask(f"{SAFETY}\n\n{ctx.describe()}\n\n{language_rule(language)}", messages)


def crop_advice(crop: str, ctx: FarmContext, language: str) -> str:
    prompt = (
        f"Give this week's advice for a {crop} farmer in {ctx.location} ({ctx.zone} zone). Season: {ctx.season}.\n"
        f"{'Forecast summary: ' + ctx.weather if ctx.weather else 'No forecast available.'}\n"
        "Write 4–6 short bullet points covering: what to do on the farm this week, what to watch for "
        '(pests/diseases likely in this weather), and one tip to protect yield. Start each bullet with "- ".'
    )
    return ask(f"{SAFETY}\n\n{language_rule(language)}", prompt)


def translate(text: str, language: str) -> str:
    if language == "English":
        return text
    return ask(
        f"Translate the farmer message into {language} as spoken in Ghana. Keep it short, natural and respectful, "
        "suitable for SMS and radio. Keep place names, numbers and units. Return only the translation.",
        text[:1200],
    )


def pcm_to_wav(pcm: bytes, rate: int = 24000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def _rate_from_mime(mime: str) -> int:
    for part in mime.split(";"):
        key, _, val = part.strip().partition("=")
        if key == "rate" and val.isdigit():
            return int(val)
    return 24000


def speak(text: str, language: str) -> tuple[bytes, str]:
    """Read a message aloud in the language. Returns (audio bytes, mime type)."""
    s = settings()
    _check(s)
    text = text[:900]
    style = f"Read this farmer message aloud in {tts_hint(language)}, slowly, clearly and warmly, like a rural radio presenter"
    if s.provider == "gemini":
        res = _post(
            f"{GEMINI_BASE}/models/{s.tts_model}:generateContent",
            {"x-goog-api-key": s.api_key, "Content-Type": "application/json"},
            {
                "contents": [{"parts": [{"text": f"{style}:\n\n{text}"}]}],
                "generationConfig": {
                    "responseModalities": ["AUDIO"],
                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": s.voice}}},
                },
            },
        )
        try:
            inline = res.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            data = base64.b64decode(inline["data"])
            mime = inline.get("mimeType", "audio/L16;rate=24000")
        except (ValueError, KeyError, IndexError, TypeError) as err:
            raise AIError("The voice service returned no audio. Please try again.") from err
        if "wav" in mime or "mpeg" in mime or "mp3" in mime:
            return data, mime.split(";")[0]
        return pcm_to_wav(data, _rate_from_mime(mime)), "audio/wav"
    res = _post(
        f"{s.base_url}/audio/speech",
        {"Authorization": f"Bearer {s.api_key}", "Content-Type": "application/json"},
        {"model": s.tts_model, "voice": s.voice, "input": text, "instructions": style + ".", "response_format": "mp3"},
    )
    if not res.content:
        raise AIError("The voice service returned no audio. Please try again.")
    return res.content, "audio/mpeg"
