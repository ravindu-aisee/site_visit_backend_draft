"""
Local knowledge and navigation tools for the Tour Guide agent.

These tools provide computed answers that require GPS math or knowledge-base
lookups — capabilities that the MCP backend tools do not provide directly.

The docstrings are used by Agno as tool descriptions and are intentionally
specific about WHEN to use each tool in order to prevent tool-selection errors.
All three functions are registered directly on the guide_agent.
"""

from __future__ import annotations

import json
import math
import os
import pathlib

import requests

_DATA_DIR = pathlib.Path(__file__).parent.parent / "data"
_BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")
_HTTP_TIMEOUT: int = 8


# ── Private geo helpers ───────────────────────────────────────────────────────


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Return great-circle distance in metres between two WGS-84 coordinates."""
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    )
    return 2 * R * math.asin(math.sqrt(a))


def _compass_bearing(lat1: float, lng1: float, lat2: float, lng2: float) -> str:
    """Return a human-readable 8-point compass direction from point 1 to point 2."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dlam = math.radians(lng2 - lng1)
    x = math.sin(dlam) * math.cos(phi2)
    y = math.cos(phi1) * math.sin(phi2) - math.sin(phi1) * math.cos(phi2) * math.cos(
        dlam
    )
    bearing = math.degrees(math.atan2(x, y)) % 360
    directions = [
        "North",
        "Northeast",
        "East",
        "Southeast",
        "South",
        "Southwest",
        "West",
        "Northwest",
    ]
    return directions[round(bearing / 45) % 8]


def _load_json(filename: str):
    path = _DATA_DIR / filename
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ── Public tools (registered on guide_agent) ──────────────────────────────────


def search_knowledge(query: str) -> str:
    """
    WHEN TO USE THIS TOOL: Call this when the visitor asks about a specific plant,
    flower, orchid, palm, bamboo, tree, or spice — by species name or common name.
    Also call this for questions about named structures or garden attractions such as
    the Glass House, Heritage Pavilion, Giant Java Fig Tree, or Japanese Garden.

    Examples of queries that should use this tool:
      "Tell me about orchids"
      "What is cinnamon?"
      "What is the Giant Bamboo?"
      "Tell me about the Heritage Pavilion"
      "What is the Glass House?"
      "What species of palms are here?"
      "Tell me about the Meditation Pond"

    Do NOT use this for finding toilets or rest areas — use find_nearest_facility.
    Do NOT use this for general named POI descriptions already on the route —
    use get_points (MCP tool) for those.

    Searches the botanical garden knowledge base covering plant species and
    garden attractions. Returns the top 3 matching entries with descriptions
    and interesting facts, formatted for text-to-speech delivery.

    Args:
        query: Keywords describing what the visitor wants to know about.
               Can be a species name, common name, or attraction name.
    """
    query_lower = query.lower()
    query_words = [w for w in query_lower.split() if len(w) > 2]

    results: list[dict] = []
    for filename in ("species.json", "attractions.json"):
        try:
            records = _load_json(filename)
        except FileNotFoundError:
            continue
        for record in records:
            searchable = " ".join(
                [
                    record.get("name", ""),
                    record.get("common_name", ""),
                    record.get("description", ""),
                    record.get("historical_note", ""),
                    record.get("fun_fact", ""),
                    " ".join(record.get("found_at", [])),
                    record.get("location_hint", ""),
                ]
            ).lower()
            if any(w in searchable for w in query_words):
                results.append(record)

    if not results:
        return (
            "No specific information was found in the knowledge base for that query. "
            "You may want to ask one of the garden staff members for more details."
        )

    lines: list[str] = []
    for r in results[:3]:
        name = r.get("name", "Unknown")
        common = r.get("common_name", "")
        desc = r.get("description", "")
        extra = r.get("fun_fact", "") or r.get("historical_note", "")

        header = name + (f" — also known as {common}" if common else "")
        lines.append(f"{header}. {desc}")
        if extra:
            lines.append(f"Interesting fact: {extra}")
        lines.append("")

    return "\n".join(lines).strip()


def find_nearest_facility(
    current_lat: float,
    current_lng: float,
    facility_type: str,
    site_id: int,
) -> str:
    """
    WHEN TO USE THIS TOOL: Call this when the visitor asks any question about
    a nearby toilet, restroom, bathroom, washroom, rest area, bench, or place
    to sit or take a break. Examples:
      "Where is the nearest toilet?"
      "Is there a restroom nearby?"
      "Where can I rest for a moment?"
      "Is there a bench I can sit on?"
      "Where can I take a break?"

    Computes distances from the visitor's current GPS position to all known
    facilities and returns the closest matching facility with a compass direction
    hint and a second option if one is available.

    Args:
        current_lat: Visitor's current latitude from the location system.
        current_lng: Visitor's current longitude from the location system.
        facility_type: Type filter — use 'toilet' for restrooms/bathrooms,
                       'rest' for rest areas and benches, or '' for all facilities.
        site_id: The numeric site ID of this garden (e.g. 3).
    """
    try:
        resp = requests.get(
            f"{_BACKEND_URL}/demo/facilities",
            params={"site_id": site_id},
            timeout=_HTTP_TIMEOUT,
        )
        resp.raise_for_status()
        facilities: list[dict] = resp.json()
    except Exception as exc:
        return f"Could not retrieve facility information at this time: {exc}"

    if not facilities:
        return "No facility information is currently available for this site."

    # Filter by type if requested
    ft = facility_type.lower().strip()
    filtered = (
        [f for f in facilities if ft in f.get("type", "").lower()] if ft else facilities
    )
    if not filtered:
        filtered = facilities  # fall back to all if filter yields no results

    # Compute haversine distances
    with_dist: list[tuple[float, dict]] = []
    for f in filtered:
        try:
            d = _haversine_m(
                current_lat,
                current_lng,
                float(f["lat"]),
                float(f["lng"]),
            )
            with_dist.append((d, f))
        except (KeyError, TypeError, ValueError):
            continue

    if not with_dist:
        return "Unable to calculate distances to facilities from your current position."

    with_dist.sort(key=lambda x: x[0])
    dist_m, nearest = with_dist[0]
    bearing = _compass_bearing(
        current_lat,
        current_lng,
        float(nearest["lat"]),
        float(nearest["lng"]),
    )
    label = nearest.get("label", "Facility")
    ftype = nearest.get("type", "facility")
    description = nearest.get("description", "")

    msg = (
        f"The nearest {ftype} is {label}, approximately {dist_m:.0f} metres "
        f"to the {bearing} of your current position."
    )
    if description:
        msg += f" {description}"
    if len(with_dist) > 1:
        d2, f2 = with_dist[1]
        msg += (
            f" There is also {f2.get('label', 'another option')} "
            f"approximately {d2:.0f} metres away."
        )

    return msg


def get_navigation_hint(
    current_lat: float,
    current_lng: float,
    site_id: int,
    route_name: str,
) -> str:
    """
    WHEN TO USE THIS TOOL: Call this for any navigation, direction, or route
    progress question. Examples:
      "Am I going the right way?"
      "Am I facing the right direction?"
      "Which direction should I walk?"
      "What is the next stop on the route?"
      "How far is the next point of interest?"
      "How many places are there on this route?"
      "Has my journey started yet?"
      "How much of the route is left?"
      "Am I on track?"

    IMPORTANT: This system cannot detect the physical direction the visitor is
    currently facing. It can only tell them where the next POI is relative to
    their GPS coordinates. Always communicate this honestly in your response.

    Calculates the visitor's position relative to the current route. Finds the
    next POI on the route, returns the distance and compass bearing to it, and
    provides the total number of stops on the route.

    Args:
        current_lat: Visitor's current latitude from the location system.
        current_lng: Visitor's current longitude from the location system.
        site_id: The numeric site ID of this garden (e.g. 3).
        route_name: Exact name of the route the visitor is currently on.
    """
    try:
        resp = requests.get(
            f"{_BACKEND_URL}/demo/routes",
            params={"site_id": site_id},
            timeout=_HTTP_TIMEOUT,
        )
        resp.raise_for_status()
        routes: list[dict] = resp.json()
    except Exception as exc:
        return f"Could not retrieve route information at this time: {exc}"

    # Find the requested route; fall back to first if not found
    route = next((r for r in routes if r.get("route_name") == route_name), None)
    if route is None and routes:
        route = routes[0]
    if route is None:
        return "No route information is available for this site."

    waypoints: list[dict] = route.get("waypoints", [])
    if not waypoints:
        return "This route has no waypoints configured."

    total_pois = len(waypoints)

    # Compute distance from current position to every waypoint
    dists: list[tuple[float, int, dict]] = []
    for idx, wp in enumerate(waypoints):
        try:
            d = _haversine_m(
                current_lat,
                current_lng,
                float(wp["lat"]),
                float(wp["lng"]),
            )
            dists.append((d, idx, wp))
        except (KeyError, TypeError, ValueError):
            continue

    if not dists:
        return "Could not calculate your position on the route."

    dists.sort(key=lambda x: x[0])
    nearest_dist, nearest_idx, nearest_wp = dists[0]

    # If already within beacon radius of nearest waypoint, advance to the next
    beacon_r = float(nearest_wp.get("beacon_radius_m", 20.0))
    at_waypoint = nearest_dist <= beacon_r

    if at_waypoint and nearest_idx < total_pois - 1:
        next_idx = nearest_idx + 1
    else:
        next_idx = nearest_idx

    # Visitor has reached or passed the final waypoint
    if next_idx >= total_pois:
        last_label = waypoints[-1].get("label", "the final stop")
        return (
            f"You have reached {last_label}, the final stop on the {route_name}. "
            f"This route had {total_pois} stop{'s' if total_pois != 1 else ''} in total. "
            f"Your journey is complete."
        )

    next_wp = waypoints[next_idx]
    next_lat = float(next_wp["lat"])
    next_lng = float(next_wp["lng"])
    dist_to_next = _haversine_m(current_lat, current_lng, next_lat, next_lng)
    bearing = _compass_bearing(current_lat, current_lng, next_lat, next_lng)
    next_label = next_wp.get("label", f"Stop {next_idx + 1}")

    msg = (
        f"Your next stop is {next_label}, approximately {dist_to_next:.0f} metres "
        f"to the {bearing}. "
        f"This route has {total_pois} stops in total."
    )

    if at_waypoint:
        current_label = nearest_wp.get("label", "your current location")
        msg += f" You are currently at {current_label}."
    else:
        msg += (
            " Note: I can tell you where your next stop is from your GPS position, "
            "but I cannot detect which physical direction you are currently facing."
        )

    return msg
