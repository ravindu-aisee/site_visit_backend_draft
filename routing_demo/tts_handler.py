"""
Text-to-speech helper using pyttsx3.

Speaks text asynchronously in a background thread so the Streamlit UI
never blocks. Each call spawns a short-lived worker thread with its own
pyttsx3 engine instance, which is the safest pattern on Windows (SAPI5).
"""

from __future__ import annotations

import threading


def speak(text: str) -> None:
    """Queue `text` for immediate speech output (non-blocking)."""

    def _worker() -> None:
        try:
            import pyttsx3  # type: ignore

            engine = pyttsx3.init()
            engine.setProperty("rate", 155)  # words-per-minute (default ~200)
            engine.setProperty("volume", 1.0)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception:
            pass  # TTS failure must never crash the demo

    threading.Thread(target=_worker, daemon=True, name="TTS").start()
