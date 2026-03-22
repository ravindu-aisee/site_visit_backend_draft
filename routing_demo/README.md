# Botanical Garden Routing Demo

A self-contained Streamlit demo that simulates a visitor moving through a botanical garden route, sends live location updates to the backend, detects beacon zones, and supports voice or text questions answered locally or via the AI tour guide agent.

---

## Prerequisites

1. **Backend** running on `http://localhost:8000`
2. **Agents service** running on `http://localhost:8001` _(optional — needed only for free-form questions)_

---

## Setup

```bash
cd routing_demo
pip install -r requirements.txt
```

> **PyAudio note (Windows):** If `pip install pyaudio` fails, install the binary wheel first:
>
> ```
> pip install pipwin
> pipwin install pyaudio
> ```

---

## Run

```bash
# From the routing_demo/ folder:
streamlit run app.py
```

The UI opens at `http://localhost:8501`.

---

## Configuration

Edit `config.py` to change behaviour without touching any other file:

| Setting                  | Default                 | Description                                           |
| ------------------------ | ----------------------- | ----------------------------------------------------- |
| `BACKEND_URL`            | `http://localhost:8000` | Backend API base URL                                  |
| `AGENT_URL`              | `http://localhost:8001` | Agents service base URL                               |
| `LOCATION_SEND_INTERVAL` | `5`                     | Seconds between each `POST /location` to the backend  |
| `DEMO_STEP_INTERVAL`     | `3`                     | Seconds between each animation step (UI refresh rate) |
| `DEFAULT_SITE_ID`        | `1`                     | Backend site ID used for agent calls                  |
| `BEACON_RADIUS_M`        | `20.0`                  | Geofence radius in metres around each beacon          |

---

## Route Data

Coordinates are based on the Royal Botanical Gardens area, SGB, Sri Lanka (~7.268°N, 80.595°E).

| Point                | Lat    | Lng     | Type     |
| -------------------- | ------ | ------- | -------- |
| Start (Main Gate)    | 7.2680 | 80.5945 | Beacon   |
| Orchid House (POI 1) | 7.2690 | 80.5952 | Beacon   |
| Palm Avenue (POI 2)  | 7.2700 | 80.5959 | Beacon   |
| End (Exit Pavilion)  | 7.2710 | 80.5966 | Beacon   |
| Toilet 1             | 7.2683 | 80.5958 | Facility |
| Toilet 2             | 7.2705 | 80.5950 | Facility |
| Rest Point 1         | 7.2695 | 80.5943 | Facility |
| Rest Point 2         | 7.2708 | 80.5963 | Facility |

---

## How It Works

1. Press **Start** — a background thread begins POSTing the current simulated position to `POST /location` every 5 seconds.
2. Every 3 seconds the UI refreshes, advancing the user marker one step along the 90-step interpolated route (Start → Orchid House → Palm Avenue → End).
3. When the marker enters a beacon zone (within 20 m), a pre-scripted announcement appears once in the Announcements panel.
4. Type or speak a **proximity question** ("nearest toilet?") — the app computes the nearest facility using haversine distance and shows the result instantly.
5. Type or speak a **free-form question** — it is sent to the agents guided_tour phase (`POST http://localhost:8001/tour`) and the AI response is displayed.
6. Press **Stop / Reset** — movement halts, location data is cleared from the backend, and state resets.

---

## Backend Changes (already applied)

- `backend/models.py` — added `LocationUpdate` model
- `backend/location_controller.py` — new file with `POST /location`, `GET /location/{session_id}`, `DELETE /location/{session_id}`
- `backend/main.py` — registers the location router

## Agents Changes (already applied)

- `agents/config/constants.py` — added `GUIDE_SYSTEM_PROMPT`
- `agents/agents/guide_agent.py` — new `guide_agent` (same pattern as `route_selection_agent`)
- `agents/main.py` — guided_tour phase now calls `guide_agent` instead of returning a placeholder

---

## File Structure

```
routing_demo/
├── app.py               # Streamlit UI (entry point)
├── config.py            # All configurable settings
├── garden_data.py       # Coordinates, waypoints, geofence helpers
├── backend_client.py    # HTTP helpers for backend & agents
├── beacon_detector.py   # Geofence zone detection
├── location_sender.py   # Background thread: periodic location POSTs
├── speech_handler.py    # Mic capture, intent classification, proximity queries
├── requirements.txt
└── README.md
```
