import base64
import wave
import io

import pytest

from modules import ai


class FakeResponse:
    def __init__(self, status, payload=None, content=b""):
        self.status_code, self._payload, self.content = status, payload, content
        self.ok = status < 400

    def json(self):
        return self._payload


def test_missing_key_gives_setup_message(monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    with pytest.raises(ai.AIError, match="AI_API_KEY"):
        ai.ask("x", "hello")


def test_english_translation_needs_no_ai(monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    assert ai.translate("Rain today.", "English") == "Rain today."


def test_rate_limit_is_friendly(monkeypatch):
    monkeypatch.setenv("AI_API_KEY", "k")
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: FakeResponse(429))
    with pytest.raises(ai.AIError, match="busy"):
        ai.ask("x", "hello")


def test_gemini_speech_pcm_becomes_wav(monkeypatch):
    monkeypatch.setenv("AI_API_KEY", "k")
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    pcm = b"\x00\x01" * 2400
    payload = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/L16;codec=pcm;rate=24000",
                                                                      "data": base64.b64encode(pcm).decode()}}]}}]}
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: FakeResponse(200, payload))
    audio, mime = ai.speak("Akwaaba", "Twi")
    assert mime == "audio/wav"
    with wave.open(io.BytesIO(audio)) as w:
        assert w.getframerate() == 24000 and w.getnframes() == 2400
