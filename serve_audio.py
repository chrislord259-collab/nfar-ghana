"""Optional: share the recorded voice messages (audio_out folder) so Twilio phone calls can play them.

    python serve_audio.py            # serves audio_out on http://localhost:8765
    ngrok http 8765                  # gives a public https link

Put that https link in .env as PUBLIC_AUDIO_BASE_URL, e.g. https://abcd-1234.ngrok-free.app
Without it, phone calls read the English message aloud instead.
"""

from __future__ import annotations

import functools
import http.server
from pathlib import Path

PORT = 8765
FOLDER = Path(__file__).resolve().parent / "audio_out"


def main() -> None:
    FOLDER.mkdir(exist_ok=True)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(FOLDER))
    print(f"Serving {FOLDER} on http://localhost:{PORT}  (Ctrl+C to stop)")
    http.server.ThreadingHTTPServer(("0.0.0.0", PORT), handler).serve_forever()


if __name__ == "__main__":
    main()
