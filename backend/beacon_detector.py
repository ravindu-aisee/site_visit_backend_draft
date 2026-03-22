"""
Backend beacon / geofence detector.

Receives GPS coordinates and a list of point dicts (fetched from the DB).
Returns the IDs of newly-entered zones so the location controller can build
notification payloads and track per-session state.

Zone IDs are str(point["id"]) — the integer primary key cast to string.
"""

from __future__ import annotations

import logging
import math
from typing import Dict, List, Set

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Haversine distance
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Zone detection
# ---------------------------------------------------------------------------


def detect_entered_zones(
    lat: float,
    lng: float,
    already_triggered: Set[str],
    points_list: List[Dict],
    default_radius_m: float = 20.0,
) -> List[str]:
    """
    Check which points the user has entered.

    Returns a list of zone IDs (str of point primary key) for zones that:
      - the user is within their beacon_radius_m, AND
      - have NOT already been triggered this session.

    The caller is responsible for adding returned IDs to already_triggered.
    """
    newly_entered: List[str] = []

    logger.debug(
        f"[Beacon] Checking pos ({lat:.6f}, {lng:.6f}) against "
        f"{len(points_list)} points  already_triggered={sorted(already_triggered)}"
    )

    for pt in points_list:
        # Skip points without valid GPS coordinates
        if pt.get("lat") is None or pt.get("lng") is None:
            continue

        zone_id = str(pt["id"])
        pt_lat = float(pt["lat"])
        pt_lng = float(pt["lng"])
        radius = float(pt.get("beacon_radius_m") or default_radius_m)
        dist = _haversine_m(lat, lng, pt_lat, pt_lng)

        if zone_id in already_triggered:
            logger.debug(
                f"[Beacon] SKIP     {zone_id:>6s} ({pt['name']!r:25s}) "
                f"dist={dist:7.2f}m  (already fired)"
            )
            continue

        if dist <= radius:
            logger.info(
                f"[Beacon] ENTERED ✅ {zone_id:>6s} ({pt['name']!r:25s}) "
                f"dist={dist:.2f}m  (<= {radius}m)"
            )
            newly_entered.append(zone_id)
        else:
            logger.debug(
                f"[Beacon] outside  {zone_id:>6s} ({pt['name']!r:25s}) "
                f"dist={dist:7.2f}m  (need <= {radius}m, {dist - radius:.2f}m away)"
            )

    if newly_entered:
        logger.info(f"[Beacon] ★ Newly entered zones: {newly_entered}")
    else:
        logger.debug("[Beacon] No new zones entered this check.")

    return newly_entered


def get_announcement(zone_id: str, points_list: List[Dict]) -> str:
    """Return the beacon_announcement for a given zone_id, or a generic fallback."""
    for pt in points_list:
        if str(pt["id"]) == zone_id:
            ann = pt.get("beacon_announcement") or ""
            if ann:
                logger.info(
                    f"[Beacon] Announcement for zone {zone_id!r}: {ann[:80]!r}..."
                )
                return ann
            return f"You are near {pt['name']}."
    return f"You are near zone {zone_id}."
