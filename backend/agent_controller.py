"""
Agent proxy controller.

All AI/LLM requests come in through the backend first, then are forwarded
to the agent service. Clients never call the agent directly.

Backend (port 8000) → Agent (port 8001) → Backend MCP tools → DB

Single unified endpoint:
    POST /agent/tour  → agent:8001/tour

Phase detection is determined by the request payload:
    Phase 1 – Onboarding    : no message, no context
    Phase 2 – Route Selection: message + context (no phase field, or phase != "guided_tour")
    Phase 3 – Guided Tour   : message + context with phase == "guided_tour"
"""

import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
import httpx
from dotenv import load_dotenv
from logger import get_logger

load_dotenv()

logger = get_logger(__name__)

AGENT_URL = os.getenv("AGENT_URL", "http://localhost:8001")

router = APIRouter(prefix="/agent", tags=["agent"])


# ── Request / Response models ─────────────────────────────────────────────────


class Answer(BaseModel):
    question: str
    answer: str


class TourContext(BaseModel):
    selected_route_id: Optional[int] = None
    selected_route_name: Optional[str] = None
    answers: Optional[List[Answer]] = None
    phase: Optional[str] = None  # "guided_tour" | None


class TourRequest(BaseModel):
    site_id: int
    session_id: str
    message: Optional[str] = None
    context: Optional[TourContext] = None


class TourResponse(BaseModel):
    phase: str
    message: str
    # Phase 1 – onboarding
    questions: Optional[List[str]] = None
    # Phase 2 – route_selection
    recommended_route_id: Optional[int] = None
    recommended_route_name: Optional[str] = None
    # Any extra fields the agent may return
    extra: Optional[Dict[str, Any]] = None


# ── Internal helpers ──────────────────────────────────────────────────────────


async def _forward_post(path: str, body: dict):
    """Forward a POST request to the agent service."""
    target = f"{AGENT_URL}{path}"
    logger.info(f"→ Forwarding POST {target} | payload={body}")
    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            resp = await client.post(target, json=body)
            resp.raise_for_status()
            data = resp.json()
            logger.info(f"← Response from agent [{resp.status_code}] | data={data}")
            return data
        except httpx.ConnectError:
            logger.error(f"Agent unreachable at {AGENT_URL}")
            raise HTTPException(
                status_code=503,
                detail=f"Agent service is unreachable at {AGENT_URL}. Is it running?",
            )
        except httpx.HTTPStatusError as exc:
            logger.error(
                f"Agent returned error [{exc.response.status_code}]: {exc.response.text}"
            )
            raise HTTPException(
                status_code=exc.response.status_code, detail=exc.response.text
            )


# ── Unified tour endpoint ─────────────────────────────────────────────────────


@router.post("/tour", response_model=TourResponse)
async def tour(request: TourRequest):
    """Unified tour endpoint — handles all three phases of the visitor journey.

    Phase 1 (Onboarding)      → no message, no context
    Phase 2 (Route Selection) → message + context (phase != "guided_tour")
    Phase 3 (Guided Tour)     → message + context with phase == "guided_tour"

    Proxied to → POST agent:8001/tour
    """
    phase_hint = (
        "guided_tour"
        if (request.context and request.context.phase == "guided_tour")
        else "route_selection"
        if (request.context and request.context.answers)
        else "onboarding"
    )
    logger.info(
        f"[/agent/tour] Incoming request | "
        f"site_id={request.site_id} session_id={request.session_id} "
        f"detected_phase={phase_hint} message={request.message!r}"
    )
    response = await _forward_post("/tour", request.model_dump())
    logger.info(f"[/agent/tour] Response phase={response.get('phase')} | {response}")
    return response
