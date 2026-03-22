"""
Demo controller — serves DB-driven botanical garden data to the routing demo app.

All data is read from Supabase (with a 60 s cache).
If Supabase is unavailable or the site has no data, the endpoints fall back
to the hardcoded garden_data.py constants and log a [Fallback] warning.
"""

import os

from fastapi import APIRouter, Query
from logger import get_logger
from database_manager import DatabaseManager
from location_controller import LOCATION_CHECK_INTERVAL_S

logger = get_logger(__name__)
router = APIRouter(prefix="/demo", tags=["demo"])

DEFAULT_SITE_ID: int = int(os.getenv("DEFAULT_SITE_ID", "1"))
_STEPS_PER_SEGMENT: int = 30


def _fallback_routes() -> list:
    """Return hardcoded route data when DB is unavailable or empty."""
    import garden_data

    garden_data.warn_if_used("ROUTE_POINTS / ROUTE_ORDER / BEACON_ANNOUNCEMENTS")

    route_pts = {pt["id"]: pt for pt in garden_data.ROUTE_POINTS}
    waypoints = [
        {
            "id": pt_id,
            "label": route_pts[pt_id]["label"],
            "lat": route_pts[pt_id]["lat"],
            "lng": route_pts[pt_id]["lng"],
            "beacon_radius_m": garden_data.DEMO_CONFIG["beacon_radius_m"],
            "beacon_announcement": garden_data.BEACON_ANNOUNCEMENTS.get(pt_id, ""),
            "description": route_pts[pt_id].get("description", ""),
        }
        for pt_id in garden_data.ROUTE_ORDER
    ]
    return [
        {
            "id": 0,
            "route_name": "Botanical Garden Main Tour",
            "description": "Demo tour (fallback — Supabase data not found)",
            "waypoints": waypoints,
        }
    ]


def _fallback_facilities() -> list:
    """Return hardcoded facility data when DB is unavailable or empty."""
    import garden_data

    garden_data.warn_if_used("FACILITIES")

    return [
        {
            "id": f["id"],
            "type": f["type"],
            "label": f["label"],
            "lat": f["lat"],
            "lng": f["lng"],
            "description": f.get("description", ""),
        }
        for f in garden_data.FACILITIES
    ]


@router.get("/routes")
def get_demo_routes(site_id: int = Query(DEFAULT_SITE_ID, description="Site ID")):
    """
    Return routes with ordered waypoints for the demo app.
    Each waypoint includes lat, lng, beacon_radius_m, and beacon_announcement
    from the DB so the demo map and backend beacon detector are consistent.
    """
    db = DatabaseManager()
    routes = db.get_demo_routes(site_id)

    if not routes:
        logger.warning(
            f"[Demo] No routes found in DB for site_id={site_id} — using fallback data"
        )
        return _fallback_routes()

    logger.debug(f"[Demo] Serving {len(routes)} routes for site_id={site_id}")
    return routes


@router.get("/facilities")
def get_demo_facilities(site_id: int = Query(DEFAULT_SITE_ID, description="Site ID")):
    """Return facilities (toilets, rest points, etc.) for the demo map."""
    db = DatabaseManager()
    facilities = db.get_facilities(site_id)

    if not facilities:
        logger.warning(
            f"[Demo] No facilities found in DB for site_id={site_id} — using fallback data"
        )
        return _fallback_facilities()

    logger.debug(f"[Demo] Serving {len(facilities)} facilities for site_id={site_id}")
    return facilities


@router.get("/config")
def get_demo_config():
    """Return demo simulation configuration values."""
    return {
        "steps_per_segment": _STEPS_PER_SEGMENT,
        "location_check_interval_s": LOCATION_CHECK_INTERVAL_S,
    }
