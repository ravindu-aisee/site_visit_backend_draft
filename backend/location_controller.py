"""
Location controller — receives real-time lat/lng updates from demo clients.

Stores the last known position per session in memory. After every
LOCATION_CHECK_INTERVAL_S seconds (configurable via env var), runs beacon
detection against the site's points and returns any new notifications to
the caller so the demo app can surface them immediately.
"""

import math
import os
import time
from datetime import datetime, timezone
from typing import Dict, List, Set

from fastapi import APIRouter
from logger import get_logger
from models import LocationUpdate

logger = get_logger(__name__)
router = APIRouter(prefix="/location", tags=["location"])

# Configurable beacon-check interval (seconds)
LOCATION_CHECK_INTERVAL_S: int = int(os.getenv("LOCATION_CHECK_INTERVAL_S", "5"))

# In-memory stores (all keyed by session_id)
_location_store: Dict[str, dict] = {}
_update_counter: Dict[str, int] = {}
_last_check: Dict[str, float] = {}  # session_id → monotonic timestamp of last check
_triggered_beacons: Dict[
    str, Set[str]
] = {}  # session_id → set of already-fired zone IDs
_LOG_EVERY_N = 5  # log position details every N updates to avoid flooding


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Great-circle distance in metres between two GPS coordinates."""
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    )
    return 2 * R * math.asin(math.sqrt(a))


def _process_location(update: LocationUpdate) -> List[dict]:
    """
    Run beacon detection if the check interval has elapsed.
    Returns a (possibly empty) list of notification dicts.
    """
    now = time.monotonic()
    last = _last_check.get(update.session_id, 0.0)
    if now - last < LOCATION_CHECK_INTERVAL_S:
        return []

    _last_check[update.session_id] = now

    # Lazy import to avoid circular dependency at module load
    from database_manager import DatabaseManager
    from beacon_detector import detect_entered_zones, get_announcement

    db = DatabaseManager()
    points = db.get_points(update.site_id)
    if not points:
        logger.debug(
            f"[Location] No points found for site_id={update.site_id} — skipping beacon check"
        )
        return []

    triggered = _triggered_beacons.setdefault(update.session_id, set())
    newly_entered = detect_entered_zones(update.lat, update.lng, triggered, points)

    notifications = []
    for zone_id in newly_entered:
        triggered.add(zone_id)
        message = get_announcement(zone_id, points)
        notifications.append(
            {
                "type": "beacon_entered",
                "zone_id": zone_id,
                "message": message,
            }
        )

    if notifications:
        sid = update.session_id[:8]
        logger.info(
            f"[Location] {len(notifications)} notification(s) for session={sid}...: "
            + ", ".join(n["zone_id"] for n in notifications)
        )

    return notifications


@router.post("")
def receive_location(update: LocationUpdate):
    """Store the latest position for a demo session and run periodic beacon detection."""
    sid_short = update.session_id[:8]
    existing = _location_store.get(update.session_id)
    ts = update.timestamp or datetime.now(timezone.utc).isoformat()

    if existing is None:
        logger.info(
            f"[Location] NEW SESSION | session={sid_short}...  site_id={update.site_id}  "
            f"lat={update.lat:.6f}  lng={update.lng:.6f}  ts={ts}"
        )
        _update_counter[update.session_id] = 0
    else:
        dist_m = _haversine_m(existing["lat"], existing["lng"], update.lat, update.lng)
        count = _update_counter.get(update.session_id, 0) + 1
        _update_counter[update.session_id] = count

        if count % _LOG_EVERY_N == 0:
            logger.info(
                f"[Location] UPDATE #{count} | session={sid_short}...  "
                f"lat={update.lat:.6f}  lng={update.lng:.6f}  "
                f"prev_lat={existing['lat']:.6f}  prev_lng={existing['lng']:.6f}  "
                f"moved={dist_m:.2f}m  ts={ts}"
            )
        else:
            logger.debug(
                f"[Location] UPDATE #{count} | session={sid_short}...  "
                f"lat={update.lat:.6f}  lng={update.lng:.6f}  moved={dist_m:.2f}m"
            )

    record = {
        "session_id": update.session_id,
        "site_id": update.site_id,
        "lat": update.lat,
        "lng": update.lng,
        "timestamp": ts,
    }
    _location_store[update.session_id] = record

    notifications = _process_location(update)
    return {
        "status": "ok",
        "session_id": update.session_id,
        "notifications": notifications,
    }


@router.get("/{session_id}")
def get_location(session_id: str):
    """Return the last known position for a session (useful for debugging)."""
    sid_short = session_id[:8]
    record = _location_store.get(session_id)
    if record is None:
        logger.info(f"[Location] GET | session={sid_short}... → not found")
        return {"status": "not_found", "session_id": session_id}
    logger.info(
        f"[Location] GET | session={sid_short}...  "
        f"lat={record['lat']:.6f}  lng={record['lng']:.6f}  ts={record['timestamp']}"
    )
    return {"status": "ok", **record}


@router.delete("/{session_id}")
def clear_location(session_id: str):
    """Remove stored location data for a session (called on demo stop/reset)."""
    sid_short = session_id[:8]
    existed = session_id in _location_store
    record = _location_store.pop(session_id, None)
    updates = _update_counter.pop(session_id, 0)
    _last_check.pop(session_id, None)
    _triggered_beacons.pop(session_id, None)

    if existed and record:
        logger.info(
            f"[Location] CLEARED | session={sid_short}...  "
            f"last_pos=({record['lat']:.6f},{record['lng']:.6f})  "
            f"total_updates={updates}"
        )
    else:
        logger.info(f"[Location] CLEAR (not found) | session={sid_short}...")
    return {"status": "cleared", "session_id": session_id}
