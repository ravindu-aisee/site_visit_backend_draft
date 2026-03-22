"""
HTTP client helpers for the routing demo — talks to the backend only.

The routing demo has NO direct connection to the agents service.
All AI queries are proxied through the backend POST /ask endpoint.
"""

from __future__ import annotations

import requests

from config import BACKEND_URL, DEFAULT_SITE_ID, HTTP_TIMEOUT


def send_location(session_id: str, site_id: int, lat: float, lng: float) -> list[dict]:
    """
    POST current lat/lng to the backend location endpoint.
    Returns a list of notification dicts (may be empty) from the backend.
    """
    try:
        resp = requests.post(
            f"{BACKEND_URL}/location",
            json={"session_id": session_id, "site_id": site_id, "lat": lat, "lng": lng},
            timeout=HTTP_TIMEOUT,
        )
        if resp.status_code == 200:
            return resp.json().get("notifications", [])
    except Exception:
        pass
    return []


def clear_location(session_id: str) -> None:
    """Ask the backend to discard location data for this session."""
    try:
        requests.delete(f"{BACKEND_URL}/location/{session_id}", timeout=HTTP_TIMEOUT)
    except Exception:
        pass


def get_routes(site_id: int = DEFAULT_SITE_ID) -> list[dict]:
    """Fetch ordered demo routes (with waypoints) from the backend."""
    try:
        resp = requests.get(
            f"{BACKEND_URL}/demo/routes",
            params={"site_id": site_id},
            timeout=HTTP_TIMEOUT,
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return []


def get_facilities(site_id: int = DEFAULT_SITE_ID) -> list[dict]:
    """Fetch facilities (toilets, rest points, etc.) from the backend."""
    try:
        resp = requests.get(
            f"{BACKEND_URL}/demo/facilities",
            params={"site_id": site_id},
            timeout=HTTP_TIMEOUT,
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return []


def get_config() -> dict:
    """Fetch demo simulation config from the backend."""
    try:
        resp = requests.get(f"{BACKEND_URL}/demo/config", timeout=HTTP_TIMEOUT)
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return {"steps_per_segment": 30, "location_check_interval_s": 5}


def ask(
    session_id: str,
    site_id: int,
    message: str,
    route_name: str = "",
    current_lat: float = 0.0,
    current_lng: float = 0.0,
) -> str:
    """
    Send a free-form visitor question through the backend /ask proxy.
    Includes current GPS position so the agent can answer navigation and
    facility-proximity questions accurately.
    Returns the agent's text response or a friendly error string.
    """
    try:
        resp = requests.post(
            f"{BACKEND_URL}/ask",
            json={
                "session_id": session_id,
                "site_id": site_id,
                "message": message,
                "route_name": route_name,
                "current_lat": current_lat,
                "current_lng": current_lng,
            },
            timeout=30,
        )
        if resp.status_code == 200:
            return resp.json().get("message", "(no response)")
        return f"[Backend error {resp.status_code}]"
    except requests.exceptions.ConnectionError:
        return (
            "[Backend service unavailable — is backend/main.py running on port 8000?]"
        )
    except Exception as exc:
        return f"[Request error: {exc}]"


def check_backend() -> bool:
    """Return True if the backend is reachable."""
    try:
        resp = requests.get(f"{BACKEND_URL}/", timeout=3)
        return resp.status_code == 200
    except Exception:
        return False
