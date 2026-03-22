"""
Ask controller — proxies free-form visitor questions to the agents service.

All routing_demo queries go through POST /ask → here → agents:8001/tour.
This keeps the routing_demo completely decoupled from the agents service.
"""

from __future__ import annotations

import os

import httpx
from fastapi import APIRouter
from logger import get_logger
from models import AskRequest, AskResponse

logger = get_logger(__name__)
router = APIRouter(prefix="/ask", tags=["ask"])

AGENT_URL: str = os.getenv("AGENT_URL", "http://localhost:8001")
_HTTPX_TIMEOUT: float = 30.0


@router.post("", response_model=AskResponse)
async def ask(request: AskRequest):
    """
    Forward a visitor question to the agents service (guided_tour phase).
    Returns the agent's text answer or a graceful error message.
    """
    sid = request.session_id[:8]
    logger.info(
        f"[Ask] session={sid}...  site_id={request.site_id}  "
        f"route={request.route_name!r}  message={request.message!r}"
    )

    payload = {
        "site_id": request.site_id,
        "session_id": request.session_id,
        "message": request.message,
        "context": {
            "phase": "guided_tour",
            "selected_route_name": request.route_name or "",
        },
        # Forward current GPS position so the agent can answer navigation
        # and facility-proximity questions accurately.
        "current_lat": request.current_lat,
        "current_lng": request.current_lng,
    }

    try:
        async with httpx.AsyncClient(timeout=_HTTPX_TIMEOUT) as client:
            resp = await client.post(f"{AGENT_URL}/tour", json=payload)
            resp.raise_for_status()
            data = resp.json()
            answer = data.get("message") or "(no response)"
            logger.info(f"[Ask] Agent replied ({len(answer)} chars): {answer[:120]!r}")
            return AskResponse(message=answer)

    except httpx.ConnectError:
        msg = "Agent service is unavailable. Please ensure agents/main.py is running on port 8001."
        logger.warning(f"[Ask] ConnectError → {AGENT_URL}/tour")
        return AskResponse(message=msg)

    except httpx.HTTPStatusError as exc:
        msg = f"Agent returned an error (HTTP {exc.response.status_code})."
        logger.error(
            f"[Ask] HTTPStatusError {exc.response.status_code}: {exc.response.text[:200]}"
        )
        return AskResponse(message=msg)

    except Exception as exc:
        msg = f"Could not reach agent service: {exc}"
        logger.error(f"[Ask] Unexpected error: {exc}")
        return AskResponse(message=msg)
