"""
Background thread that sends location updates to the backend
at a configurable interval while the demo is running.

The backend responds with any newly triggered beacon notifications.
These are spoken via TTS and appended to a shared mutable list so that
the main Streamlit thread can drain and display them without accessing
st.session_state from a non-script context.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Callable, List, Tuple

from backend_client import send_location
from config import LOCATION_SEND_INTERVAL
from tts_handler import speak

logger = logging.getLogger("location_sender")
if not logger.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(
        logging.Formatter("%(asctime)s [%(name)s] %(levelname)s │ %(message)s")
    )
    logger.addHandler(_h)
    logger.setLevel(logging.INFO)


class LocationSender(threading.Thread):
    """
    Daemon thread that periodically POSTs the current lat/lng to the backend.
    Notifications returned by the backend are spoken via TTS immediately and
    appended to ``notifications_ref`` for the main thread to display.
    """

    def __init__(
        self,
        session_id: str,
        site_id: int,
        get_position: Callable[[], Tuple[float, float]],
        notifications_ref: List[str],
        interval: int = LOCATION_SEND_INTERVAL,
    ) -> None:
        super().__init__(daemon=True, name="LocationSender")
        self.session_id = session_id
        self.site_id = site_id
        self.get_position = get_position
        self.notifications_ref = notifications_ref  # shared mutable list (GIL-safe)
        self.interval = interval
        self._stop_event = threading.Event()
        self._send_count = 0

    def run(self) -> None:
        sid = self.session_id[:8]
        logger.info(
            f"[Sender] START | session={sid}...  site_id={self.site_id}  interval={self.interval}s"
        )
        while not self._stop_event.is_set():
            try:
                lat, lng = self.get_position()
                notifications = send_location(self.session_id, self.site_id, lat, lng)
                self._send_count += 1

                if notifications:
                    logger.info(
                        f"[Sender] SENT #{self._send_count} | session={sid}...  "
                        f"lat={lat:.6f}  lng={lng:.6f}  "
                        f"→ {len(notifications)} notification(s)"
                    )
                    for notif in notifications:
                        msg = notif.get("message", "")
                        if msg:
                            self.notifications_ref.append(f"📢 {msg}")
                            speak(msg)  # TTS in a background sub-thread (non-blocking)
                else:
                    logger.info(
                        f"[Sender] SENT #{self._send_count} | session={sid}...  "
                        f"lat={lat:.6f}  lng={lng:.6f}  → OK (no notifications)"
                    )

            except Exception as exc:
                logger.error(f"[Sender] EXCEPTION | session={sid}... | {exc}")

            for _ in range(self.interval * 10):
                if self._stop_event.is_set():
                    break
                time.sleep(0.1)

        logger.info(
            f"[Sender] STOPPED | session={sid}...  total_sends={self._send_count}"
        )

    def stop(self) -> None:
        """Signal the thread to stop after the current sleep completes."""
        self._stop_event.set()
