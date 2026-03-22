"""
Static botanical garden coordinate data — FALLBACK ONLY.

This module is used as a fallback when Supabase is unavailable or when the
site has no data yet. All data here mirrors what is inserted by seed_garden_data.sql.
The backend exposes DB-driven versions of this data via GET /demo/routes and
GET /demo/facilities, which take precedence over this module.

Base location: Royal Botanical Gardens, (~7.268°N, 80.595°E)
"""

import logging as _logging
_logger = _logging.getLogger(__name__)


def warn_if_used(name: str = "hardcoded garden data") -> None:
    """Emit a warning log whenever fallback data is accessed."""
    _logger.warning(
        "[Fallback] Using %s from garden_data.py — Supabase data unavailable or not seeded.",
        name,
    )

# ── Main route beacons (ordered along the path) ───────────────────────────────

ROUTE_POINTS = [
    {
        "id": "start",
        "label": "Start (Main Gate)",
        "lat": 7.2680,
        "lng": 80.5945,
        "type": "beacon",
        "order": 0,
        "description": "The main entrance to the Botanical Garden.",
    },
    {
        "id": "poi_1",
        "label": "Orchid House",
        "lat": 7.2698,
        "lng": 80.5948,
        "type": "beacon",
        "order": 1,
        "description": (
            "The famous Orchid House showcasing over 300 orchid species."
        ),
    },
    {
        "id": "poi_2",
        "label": "Palm Avenue",
        "lat": 7.2702,
        "lng": 80.5963,
        "type": "beacon",
        "order": 2,
        "description": (
            "An iconic avenue lined with tall palm trees dating back to the 1800s."
        ),
    },
    {
        "id": "end",
        "label": "End (Exit Pavilion)",
        "lat": 7.2710,
        "lng": 80.5966,
        "type": "beacon",
        "order": 3,
        "description": "The exit pavilion where the guided tour concludes.",
    },
]

# Ordered list of beacon IDs that defines the walking path
ROUTE_ORDER = ["start", "poi_1", "poi_2", "end"]

# ── Supporting facilities (slightly off the main route) ───────────────────────

FACILITIES = [
    {
        "id": "toilet_1",
        "label": "Toilet 1",
        "lat": 7.2683,
        "lng": 80.5958,
        "type": "toilet",
        "description": "Public restroom near the Orchid House.",
    },
    {
        "id": "toilet_2",
        "label": "Toilet 2",
        "lat": 7.2705,
        "lng": 80.5950,
        "type": "toilet",
        "description": "Public restroom near Palm Avenue.",
    },
    {
        "id": "rest_1",
        "label": "Rest Point 1",
        "lat": 7.2695,
        "lng": 80.5943,
        "type": "rest",
        "description": "Shaded seating area with benches.",
    },
    {
        "id": "rest_2",
        "label": "Rest Point 2",
        "lat": 7.2708,
        "lng": 80.5963,
        "type": "rest",
        "description": "Gazebo rest area near the exit.",
    },
]

# ── Pre-scripted beacon announcements (TTS-friendly) ─────────────────────────

BEACON_ANNOUNCEMENTS = {
    "start": (
        "Hi. Ravindu"
    ),
    "poi_1": (
        "You have arrived Ravindu"
        "Explore the beautiful collection of over 300 orchid species here."
    ),
    "poi_2": (
        "You have entered the Palm Avenue area, "
        "one of the garden's most iconic landmarks."
    ),
    "end": (
        "You have reached ravindu "
        "Thank you for visiting the Botanical Garden. We hope to see you again."
    ),
}

# ── Demo simulation config ────────────────────────────────────────────────────

DEMO_CONFIG = {
    # How many interpolated steps between each pair of beacons
    # 30 steps × 3 segments = 90 total animation frames
    "steps_per_segment": 30,
    # Geofence radius in metres — entering this range triggers a beacon event
    "beacon_radius_m": 20.0,
}
