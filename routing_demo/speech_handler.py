"""
Speech recognition handler for the demo.
Captures one microphone utterance and returns the transcribed text.
All intent classification and proximity logic has moved to the backend.
"""

from __future__ import annotations

from typing import Optional


def listen_once() -> Optional[str]:
    """
    Open the microphone, listen for one utterance, and return the
    transcribed text. Returns None if recognition fails or times out.

    Raises ImportError if SpeechRecognition is not installed.
    Raises RuntimeError if the microphone cannot be opened or the API fails.
    """
    try:
        import speech_recognition as sr  # type: ignore
    except ImportError as exc:
        raise ImportError(
            "SpeechRecognition package is not installed. "
            "Run: pip install SpeechRecognition pyaudio"
        ) from exc

    recognizer = sr.Recognizer()

    try:
        mic = sr.Microphone()
    except Exception as exc:
        raise RuntimeError(
            f"Cannot open microphone: {exc}\n"
            "On Windows, make sure PyAudio is installed: pip install pyaudio\n"
            "If PyAudio fails to install, try: pip install pipwin && pipwin install pyaudio"
        ) from exc

    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            return None

    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return None
    except sr.RequestError as exc:
        raise RuntimeError(
            f"Google Speech Recognition request failed: {exc}\n"
            "Check your internet connection."
        ) from exc
