"""
Botanical Garden Routing Demo — Streamlit UI
============================================

Run:
    streamlit run app.py

The routing demo is a pure GPS emitter:
  - Loads route + facility data from the backend (Supabase DB or fallback)
  - Sends lat/lng to the backend on a timer (like a BLE beacon would)
  - The backend handles all beacon detection and returns notifications
  - Visitor queries go through the backend /ask proxy to the agents service
"""

from __future__ import annotations

import math
import uuid
from typing import List, Optional, Tuple

import plotly.graph_objects as go
import streamlit as st

import backend_client as api
from config import DEFAULT_SITE_ID, LOCATION_SEND_INTERVAL
from location_sender import LocationSender
from speech_handler import listen_once
from tts_handler import speak

# ── Page setup ────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Botanical Garden Route Demo",
    page_icon="🌿",
    layout="wide",
)

# ── Math helpers (inline — no external module dependency) ─────────────────────


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    )
    return 2 * R * math.asin(math.sqrt(a))


def _interpolate(lat1, lng1, lat2, lng2, steps: int) -> List[Tuple[float, float]]:
    return [
        (lat1 + (lat2 - lat1) * i / steps, lng1 + (lng2 - lng1) * i / steps)
        for i in range(steps)
    ]


def _build_waypoints(
    ordered_points: list, steps_per_segment: int
) -> List[Tuple[float, float]]:
    """Interpolate between consecutive waypoints to produce animation frames."""
    if len(ordered_points) < 2:
        if ordered_points:
            p = ordered_points[0]
            return [(p["lat"], p["lng"])]
        return []
    waypoints: List[Tuple[float, float]] = []
    for i in range(len(ordered_points) - 1):
        a, b = ordered_points[i], ordered_points[i + 1]
        waypoints.extend(
            _interpolate(a["lat"], a["lng"], b["lat"], b["lng"], steps_per_segment)
        )
    ep = ordered_points[-1]
    waypoints.append((ep["lat"], ep["lng"]))
    return waypoints


def _get_zone(lat: float, lng: float, ordered_points: list) -> Optional[str]:
    """Return the label of the nearest beacon point the user is within radius of."""
    for pt in ordered_points:
        if _haversine_m(lat, lng, pt["lat"], pt["lng"]) <= pt.get(
            "beacon_radius_m", 20.0
        ):
            return pt["label"]
    return None


def _distance_to_end(lat: float, lng: float, ordered_points: list) -> float:
    if not ordered_points:
        return 0.0
    ep = ordered_points[-1]
    return _haversine_m(lat, lng, ep["lat"], ep["lng"])


# ── Cached data loaders ───────────────────────────────────────────────────────


@st.cache_data(ttl=300, show_spinner=False)
def _load_routes(site_id: int) -> list:
    return api.get_routes(site_id)


@st.cache_data(ttl=300, show_spinner=False)
def _load_facilities(site_id: int) -> list:
    return api.get_facilities(site_id)


@st.cache_data(ttl=300, show_spinner=False)
def _load_config() -> dict:
    return api.get_config()


@st.cache_data(ttl=30, show_spinner=False)
def _check_backend() -> bool:
    return api.check_backend()


# ── Load data ─────────────────────────────────────────────────────────────────

routes = _load_routes(DEFAULT_SITE_ID)
if not routes:
    st.error(
        "🔴 No routes found. Make sure `backend/main.py` is running on port 8000 "
        "and that the SGB seed data has been inserted into Supabase."
    )
    st.stop()

demo_cfg = _load_config()
STEPS_PER_SEGMENT: int = demo_cfg.get("steps_per_segment", 30)

facilities = _load_facilities(DEFAULT_SITE_ID)
FACILITIES_LIST = facilities  # list of facility dicts with lat/lng

# ── Route selection (persisted in session state) ──────────────────────────────

route_names = [r["route_name"] for r in routes]

if "selected_route_name" not in st.session_state:
    st.session_state.selected_route_name = route_names[0]

# Clamp in case cached state references a route that no longer exists
if st.session_state.selected_route_name not in route_names:
    st.session_state.selected_route_name = route_names[0]

selected_route = next(
    r for r in routes if r["route_name"] == st.session_state.selected_route_name
)
ROUTE_WAYPOINTS_ORDERED: list = selected_route.get("waypoints", [])
ROUTE_POINTS_BY_ID: dict = {pt["id"]: pt for pt in ROUTE_WAYPOINTS_ORDERED}

WAYPOINTS = _build_waypoints(ROUTE_WAYPOINTS_ORDERED, STEPS_PER_SEGMENT)
TOTAL_STEPS = max(len(WAYPOINTS) - 1, 0)

# ── Session-state initialisation ─────────────────────────────────────────────


def _init_state() -> None:
    init_lat = WAYPOINTS[0][0] if WAYPOINTS else 0.0
    init_lng = WAYPOINTS[0][1] if WAYPOINTS else 0.0
    defaults: dict = {
        "running": False,
        "step": 0,
        "session_id": str(uuid.uuid4()),
        "announcements": [],
        "last_voice_text": "",
        "last_response": "",
        "sender_thread": None,
        # Shared mutable list written by LocationSender background thread (GIL-safe)
        "position_ref": [init_lat, init_lng],
        # Shared mutable list: background thread appends notification strings;
        # main thread drains them into announcements on each rerun
        "notifications_ref": [],
        "voice_error": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


_init_state()

# Clamp step in case route changed and new route is shorter
if st.session_state.step > TOTAL_STEPS:
    st.session_state.step = 0

# ── Sync position_ref with current slider step ────────────────────────────────
if WAYPOINTS:
    _sync_lat, _sync_lng = WAYPOINTS[st.session_state.step]
    _pos = st.session_state.position_ref
    if (_pos[0], _pos[1]) != (_sync_lat, _sync_lng):
        _pos[0] = _sync_lat
        _pos[1] = _sync_lng

# ── Drain pending background notifications into announcements ─────────────────
_pending = st.session_state.notifications_ref[:]
del st.session_state.notifications_ref[:]
for _n in _pending:
    st.session_state.announcements.insert(0, _n)

# ── Demo control helpers ──────────────────────────────────────────────────────


def _start_demo() -> None:
    st.session_state.step = 0
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.announcements = []
    st.session_state.last_voice_text = ""
    st.session_state.last_response = ""
    st.session_state.voice_error = ""

    init_lat = WAYPOINTS[0][0] if WAYPOINTS else 0.0
    init_lng = WAYPOINTS[0][1] if WAYPOINTS else 0.0
    pos_ref = [init_lat, init_lng]
    notifications_ref: list = []

    st.session_state.position_ref = pos_ref
    st.session_state.notifications_ref = notifications_ref
    st.session_state.running = True

    sender = LocationSender(
        session_id=st.session_state.session_id,
        site_id=DEFAULT_SITE_ID,
        get_position=lambda: (pos_ref[0], pos_ref[1]),
        notifications_ref=notifications_ref,
        interval=LOCATION_SEND_INTERVAL,
    )
    # NOTE: sender.start() is intentionally called AFTER the welcome is spoken.
    # Starting it before would cause the background thread to immediately fire a
    # beacon notification for the starting waypoint, producing a second TTS
    # voice overlapping with (or following) the guide agent's welcome message.
    st.session_state.sender_thread = sender

    # ── Route-personalised welcome from the guide agent ───────────────────────
    try:
        with st.spinner("Preparing your welcome…"):
            welcome = api.ask(
                session_id=st.session_state.session_id,
                site_id=DEFAULT_SITE_ID,
                message="__welcome__",
                route_name=st.session_state.selected_route_name,
                current_lat=init_lat,
                current_lng=init_lng,
            )
        if welcome:
            st.session_state.last_response = welcome
            st.session_state.announcements.insert(0, f"👋 {welcome}")
            speak(welcome)
    except Exception:
        pass  # welcome is non-critical — demo continues without it

    # Start location tracking only after the welcome TTS has finished so that
    # the first beacon announcement doesn't overlap with the welcome message.
    sender.start()
    st.session_state.announcements.insert(
        0, "▶ Demo started — location tracking active."
    )


def _stop_demo() -> None:
    st.session_state.running = False
    if st.session_state.sender_thread is not None:
        st.session_state.sender_thread.stop()
        st.session_state.sender_thread = None
    api.clear_location(st.session_state.session_id)
    st.session_state.announcements.insert(0, "⏹ Demo stopped and state cleared.")


# ── Route figure builder ──────────────────────────────────────────────────────


def _build_route_figure(current_step: int) -> go.Figure:
    if not WAYPOINTS:
        return go.Figure()

    clat_f, clng_f = WAYPOINTS[current_step]
    fig = go.Figure()

    if len(ROUTE_WAYPOINTS_ORDERED) >= 2:
        route_lats = [pt["lat"] for pt in ROUTE_WAYPOINTS_ORDERED]
        route_lngs = [pt["lng"] for pt in ROUTE_WAYPOINTS_ORDERED]
        fig.add_trace(
            go.Scatter(
                x=route_lngs,
                y=route_lats,
                mode="lines",
                line={
                    "color": "#2ecc71",
                    "width": 4,
                    "shape": "spline",
                    "smoothing": 1.3,
                },
                name="Route",
                hoverinfo="skip",
            )
        )

    # Route point (beacon) markers — lat/lng from DB
    if ROUTE_WAYPOINTS_ORDERED:
        fig.add_trace(
            go.Scatter(
                x=[pt["lng"] for pt in ROUTE_WAYPOINTS_ORDERED],
                y=[pt["lat"] for pt in ROUTE_WAYPOINTS_ORDERED],
                mode="markers+text",
                marker={
                    "size": 18,
                    "color": "#27ae60",
                    "symbol": "circle",
                    "line": {"color": "white", "width": 2},
                },
                text=[pt["label"] for pt in ROUTE_WAYPOINTS_ORDERED],
                textposition="top center",
                textfont={"size": 11, "color": "#1a1a1a"},
                name="Waypoints",
                hovertemplate="<b>%{text}</b><br>lat: %{y:.6f}<br>lng: %{x:.6f}<extra></extra>",
            )
        )

    # Facility markers (toilets, rest points, etc.)
    if FACILITIES_LIST:
        fig.add_trace(
            go.Scatter(
                x=[f["lng"] for f in FACILITIES_LIST],
                y=[f["lat"] for f in FACILITIES_LIST],
                mode="markers+text",
                marker={
                    "size": 13,
                    "color": [
                        "#3498db" if f["type"] == "toilet" else "#e67e22"
                        for f in FACILITIES_LIST
                    ],
                    "symbol": [
                        "square" if f["type"] == "toilet" else "diamond"
                        for f in FACILITIES_LIST
                    ],
                    "line": {"color": "white", "width": 1.5},
                },
                text=[f["label"] for f in FACILITIES_LIST],
                textposition="bottom center",
                textfont={"size": 10, "color": "#555555"},
                name="Facilities",
                hovertemplate="<b>%{text}</b><br>lat: %{y:.6f}<br>lng: %{x:.6f}<extra></extra>",
            )
        )

    # User position marker
    zone = _get_zone(clat_f, clng_f, ROUTE_WAYPOINTS_ORDERED)
    fig.add_trace(
        go.Scatter(
            x=[clng_f],
            y=[clat_f],
            mode="markers+text",
            marker={
                "size": 22,
                "color": "#e74c3c",
                "symbol": "circle",
                "line": {"color": "white", "width": 3},
            },
            text=["You"],
            textposition="top center",
            textfont={"size": 12, "color": "#e74c3c", "family": "Arial Black"},
            name="User",
            hovertemplate=(
                "<b>You</b><br>"
                f"Zone: {zone or 'Between waypoints'}<br>"
                "lat: %{y:.6f}<br>lng: %{x:.6f}<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title={
            "text": "🌿 Botanical Garden — Route Map",
            "x": 0.5,
            "font": {"size": 15},
        },
        xaxis_title="Longitude",
        yaxis_title="Latitude",
        xaxis={"showgrid": True, "gridcolor": "#eeeeee"},
        yaxis={"showgrid": True, "gridcolor": "#eeeeee"},
        plot_bgcolor="#fafafa",
        paper_bgcolor="#ffffff",
        dragmode=False,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": -0.28,
            "xanchor": "center",
            "x": 0.5,
        },
        margin={"l": 40, "r": 20, "t": 50, "b": 80},
        height=420,
    )
    return fig


# =============================================================================
# UI
# =============================================================================

st.title("🌿 Botanical Garden Routing Demo")
st.caption(
    f"Backend: `{api.BACKEND_URL}` · Session: `{st.session_state.session_id[:8]}...`"
)

# ── Service status ────────────────────────────────────────────────────────────

scol1, scol2 = st.columns(2)
scol1.metric("Backend", "🟢 Online" if _check_backend() else "🔴 Offline")
scol2.metric("Demo", "▶ Running" if st.session_state.running else "⏹ Stopped")

st.divider()

# ── Route selection ───────────────────────────────────────────────────────────

new_route_name = st.selectbox(
    "Select Route",
    options=route_names,
    index=route_names.index(st.session_state.selected_route_name),
    disabled=st.session_state.running,
    help="Stop the demo before switching routes.",
)
if new_route_name != st.session_state.selected_route_name:
    st.session_state.selected_route_name = new_route_name
    st.session_state.step = 0
    st.rerun()

# ── Start / Stop controls ─────────────────────────────────────────────────────

btn_col1, btn_col2, _ = st.columns([1, 1, 4])
with btn_col1:
    if st.button(
        "▶ Start", type="primary", disabled=st.session_state.running, width="stretch"
    ):
        _start_demo()
        st.rerun()
with btn_col2:
    if st.button(
        "⏹ Stop / Reset",
        type="secondary",
        disabled=not st.session_state.running,
        width="stretch",
    ):
        _stop_demo()
        st.rerun()

st.divider()

# ── Route map + live status ───────────────────────────────────────────────────

map_col, status_col = st.columns([13, 7])

with map_col:
    st.subheader("Route Map")
    st.plotly_chart(
        _build_route_figure(st.session_state.step),
        width="stretch",
        config={"displayModeBar": False, "scrollZoom": False},
    )

    chosen = st.slider(
        "Drag to move position along the route",
        min_value=0,
        max_value=TOTAL_STEPS,
        value=st.session_state.step,
        key="pos_slider",
    )
    if chosen != st.session_state.step:
        st.session_state.step = chosen
        if WAYPOINTS:
            new_lat, new_lng = WAYPOINTS[chosen]
            pos_ref = st.session_state.position_ref
            pos_ref[0] = new_lat
            pos_ref[1] = new_lng

        # Also drain any notifications that arrived since last interaction
        pending = st.session_state.notifications_ref[:]
        del st.session_state.notifications_ref[:]
        for n in pending:
            st.session_state.announcements.insert(0, n)

        # Check for tour completion
        if st.session_state.running and chosen >= TOTAL_STEPS:
            st.session_state.running = False
            if st.session_state.sender_thread is not None:
                st.session_state.sender_thread.stop()
                st.session_state.sender_thread = None
            st.session_state.announcements.insert(
                0, "✅ Tour complete — you have reached the end of the route."
            )
        st.rerun()

    st.markdown(
        "<div style='font-size:12px;color:#888;margin-top:6px'>"
        "🟢 Route beacons &nbsp;|&nbsp; 🔵 Toilets &nbsp;|&nbsp; 🟠 Rest points &nbsp;|&nbsp; 🔴 You"
        "</div>",
        unsafe_allow_html=True,
    )

with status_col:
    st.subheader("Live Status")
    cur = st.session_state.step
    if WAYPOINTS:
        clat_s, clng_s = WAYPOINTS[cur]
        zone_s = _get_zone(clat_s, clng_s, ROUTE_WAYPOINTS_ORDERED)
        dist_end = _distance_to_end(clat_s, clng_s, ROUTE_WAYPOINTS_ORDERED)
        pct_int = int(cur / TOTAL_STEPS * 100) if TOTAL_STEPS else 0
        st.dataframe(
            [
                {"Field": "Latitude", "Value": f"{clat_s:.6f}"},
                {"Field": "Longitude", "Value": f"{clng_s:.6f}"},
                {"Field": "Current Zone", "Value": zone_s if zone_s else "—"},
                {"Field": "Step", "Value": f"{cur} / {TOTAL_STEPS}"},
                {"Field": "Progress", "Value": f"{pct_int}%"},
                {"Field": "Distance to End", "Value": f"{dist_end:.0f} m"},
                {
                    "Field": "Send Interval",
                    "Value": f"Every {LOCATION_SEND_INTERVAL} s",
                },
                {
                    "Field": "Session ID",
                    "Value": st.session_state.session_id[:12] + "...",
                },
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.warning("No waypoints loaded.")

st.divider()

# ── Voice / text input ────────────────────────────────────────────────────────

st.subheader("🎙 Voice Input & System Response")
voice_col, text_col = st.columns(2)

with voice_col:
    st.markdown("**Speak a question or request:**")
    if st.button("🎤 Listen (push-to-speak)", width="stretch"):
        with st.spinner("Listening…"):
            try:
                heard = listen_once()
            except (ImportError, RuntimeError, Exception) as exc:
                st.session_state.voice_error = str(exc)
                heard = None
        if heard:
            st.session_state.last_voice_text = heard
            st.session_state.voice_error = ""
            with st.spinner("Thinking…"):
                _pos = st.session_state.position_ref
                resp = api.ask(
                    session_id=st.session_state.session_id,
                    site_id=DEFAULT_SITE_ID,
                    message=heard,
                    route_name=st.session_state.selected_route_name,
                    current_lat=_pos[0],
                    current_lng=_pos[1],
                )
            st.session_state.last_response = resp
            st.session_state.announcements.insert(0, f"🗣 {resp}")
            speak(resp)
        else:
            if not st.session_state.voice_error:
                st.session_state.voice_error = (
                    "Could not recognise speech. Check your microphone and try again."
                )

    st.markdown("**— or type a question —**")
    manual_q = st.text_input(
        "Type your question",
        key="manual_q",
        placeholder="e.g. Where is the nearest toilet?",
        label_visibility="collapsed",
    )
    if st.button("Send", width="stretch", key="btn_send_text"):
        q = manual_q.strip()
        if q:
            st.session_state.last_voice_text = q
            st.session_state.voice_error = ""
            with st.spinner("Thinking…"):
                _pos = st.session_state.position_ref
                resp = api.ask(
                    session_id=st.session_state.session_id,
                    site_id=DEFAULT_SITE_ID,
                    message=q,
                    route_name=st.session_state.selected_route_name,
                    current_lat=_pos[0],
                    current_lng=_pos[1],
                )
            st.session_state.last_response = resp
            st.session_state.announcements.insert(0, f"🗣 {resp}")
            speak(resp)

    if st.session_state.voice_error:
        st.warning(st.session_state.voice_error)

with text_col:
    st.markdown("**Recognised / typed text:**")
    st.text_area(
        "input_display",
        value=st.session_state.last_voice_text,
        height=80,
        disabled=True,
        label_visibility="collapsed",
    )
    st.markdown("**System response:**")
    st.text_area(
        "response_display",
        value=st.session_state.last_response,
        height=120,
        disabled=True,
        label_visibility="collapsed",
    )

st.divider()

# ── System Announcements ──────────────────────────────────────────────────────

st.subheader("📢 System Announcements")
if st.session_state.announcements:
    for ann in st.session_state.announcements[:6]:
        st.info(ann)
else:
    st.caption("No announcements yet. Press Start to begin the tour.")

st.divider()

# ── Location reference tables (from DB) ──────────────────────────────────────

with st.expander("📍 Location Reference Tables", expanded=False):
    st.markdown(f"**Route: {selected_route['route_name']}**")
    if ROUTE_WAYPOINTS_ORDERED:
        st.dataframe(
            [
                {
                    "ID": pt["id"],
                    "Label": pt["label"],
                    "Lat": pt["lat"],
                    "Lng": pt["lng"],
                    "Radius (m)": pt.get("beacon_radius_m", 20.0),
                    "Description": pt.get("description", ""),
                }
                for pt in ROUTE_WAYPOINTS_ORDERED
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.caption("No waypoints.")

    st.markdown("**Supporting Facilities**")
    if FACILITIES_LIST:
        st.dataframe(
            [
                {
                    "ID": f["id"],
                    "Label": f["label"],
                    "Type": f["type"],
                    "Lat": f["lat"],
                    "Lng": f["lng"],
                    "Description": f.get("description", ""),
                }
                for f in FACILITIES_LIST
            ],
            hide_index=True,
            width="stretch",
        )
    else:
        st.caption("No facilities.")
