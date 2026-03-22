"""
Demo configuration — edit these values to change demo behaviour.
"""

# ── Backend service URL (routing_demo talks to backend only) ──────────────────

BACKEND_URL: str = "http://localhost:8000"

# ── Simulation timing ─────────────────────────────────────────────────────────

# How often (seconds) the LocationSender background thread POSTs to the backend.
# The backend's own beacon-check interval is configured server-side via
# LOCATION_CHECK_INTERVAL_S env var (default 5 s).
LOCATION_SEND_INTERVAL: int = 5

# ── Site identification ───────────────────────────────────────────────────────

# The Supabase site_id for the SGB Botanical Gardens demo data.
DEFAULT_SITE_ID: int = 3

# ── HTTP request timeout ──────────────────────────────────────────────────────

HTTP_TIMEOUT: int = 10
