"""
AiSee Site Tour Agent - AgentOS entry point.

Exposes two agents via Agno AgentOS:
  - question-gen-agent    : generates 5 personalised site visit questions
  - route-selection-agent : selects the best route from visitor answers

Custom routes (called by backend proxy):
  POST /tour  → phase-aware handler for all three tour phases

Usage:
    fastapi dev agent/main.py --port 8001
"""

import json
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()

from agno.os import AgentOS  # noqa: E402

from .agents.question_gen_agent import question_gen_agent  # noqa: E402
from .agents.route_selection_agent import route_selection_agent  # noqa: E402
from .agents.guide_agent import guide_agent  # noqa: E402
from .utils.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


# ── Tool-call log helper ──────────────────────────────────────────────────────


def _log_tool_calls(run: Any, phase: str) -> None:
    """Parse an Agno run result and log every tool call and result."""
    messages = getattr(run, "messages", None) or []
    for msg in messages:
        role = getattr(msg, "role", None)

        # Tool invocation — emitted by the assistant before calling
        if role == "assistant":
            tool_calls = getattr(msg, "tool_calls", None) or []
            for tc in tool_calls:
                fn = getattr(tc, "function", None)
                if fn:
                    name = getattr(fn, "name", str(tc))
                    args = getattr(fn, "arguments", "")
                else:
                    name = getattr(tc, "name", str(tc))
                    args = getattr(tc, "arguments", "")
                logger.info(
                    f"[{phase}] \U0001f527 TOOL CALL \u2192 {name}  args={args!r}"
                )

        # Tool result — returned by the MCP server
        elif role == "tool":
            content = getattr(msg, "content", "")
            tool_name = getattr(msg, "name", getattr(msg, "tool_name", "unknown"))
            if isinstance(content, list):
                content = " ".join(str(c) for c in content)
            preview = str(content)[:400]
            logger.info(
                f"[{phase}] \U0001f527 TOOL RESULT \u2190 {tool_name}:\n{preview}"
                + (" [truncated]" if len(str(content)) > 400 else "")
            )


agent_os = AgentOS(
    agents=[question_gen_agent, route_selection_agent],
)

app: FastAPI = agent_os.get_app()


# ── Startup: pre-create Agno infrastructure tables ───────────────────────────
# Without this, Agno creates tables on the first /tour request, which logs a
# noisy ERROR for each missing table (e.g. ai.agno_approvals) and adds latency
# to the first visitor request.


@app.on_event("startup")
async def _create_agno_tables() -> None:
    """Ensure all Agno infrastructure tables exist in the ai schema."""
    try:
        from .db.connections import agent_db  # lazy import — avoids import-time DB call

        await agent_db._create_all_tables()
        logger.info("[startup] Agno DB tables verified / created in ai schema")
    except Exception as exc:
        # Log at ERROR so the misconfigured DB URL is immediately visible
        logger.error(
            f"[startup] Could not pre-create Agno tables — check SUPABASE_DB_URL "
            f"/ SUPABASE_DB_PASSWORD in agents/.env: {exc}"
        )


# ── Shared request / response models ─────────────────────────────────────────


class _Answer(BaseModel):
    question: str
    answer: str


class _TourContext(BaseModel):
    selected_route_id: Optional[int] = None
    selected_route_name: Optional[str] = None
    answers: Optional[List[_Answer]] = None
    phase: Optional[str] = None


class _TourRequest(BaseModel):
    site_id: int
    session_id: str
    message: Optional[str] = None
    context: Optional[_TourContext] = None
    # Current GPS position forwarded from routing_demo via backend /ask proxy
    current_lat: Optional[float] = None
    current_lng: Optional[float] = None


class _TourResponse(BaseModel):
    phase: str
    message: str
    questions: Optional[List[str]] = None
    recommended_route_id: Optional[int] = None
    recommended_route_name: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None


# ── /tour — unified phase-aware endpoint ──────────────────────────────────────


@app.post("/tour", response_model=_TourResponse)
async def tour(request: _TourRequest):
    """Phase-aware tour handler.

    Phase 1 (Onboarding)      : no message, no context  → question_gen_agent
    Phase 2 (Route Selection) : answers present          → route_selection_agent
    Phase 3 (Guided Tour)     : phase == "guided_tour"   → not yet implemented
    """
    no_message = not request.message
    no_context = not request.context
    has_answers = (
        request.context and request.context.answers and len(request.context.answers) > 0
    )
    is_guided = request.context and request.context.phase == "guided_tour"

    logger.info(
        f"[/tour] Incoming | site_id={request.site_id} session_id={request.session_id} "
        f"no_message={no_message} no_context={no_context} "
        f"has_answers={bool(has_answers)} is_guided={bool(is_guided)}"
    )

    # ── Phase 3: Guided tour ──────────────────────────────────────────────────
    if is_guided:
        visitor_message = request.message or ""
        route_name = (
            request.context.selected_route_name
            if request.context and request.context.selected_route_name
            else ""
        )
        lat = request.current_lat or 0.0
        lng = request.current_lng or 0.0

        # ── Welcome message: auto-triggered once when demo starts ─────────────
        if visitor_message == "__welcome__":
            prompt = (
                f"site_id={request.site_id}\n"
                f"WELCOME_MESSAGE_REQUEST: Generate a warm, personalised welcome for a "
                f"visually impaired visitor who is about to begin the '{route_name}' route. "
                f"Mention the route name, briefly describe what awaits them, and wish them "
                f"an enjoyable journey. Keep it to 2 to 3 sentences for text-to-speech."
            )
            logger.info(
                f"[/tour] Phase 3 — welcome | site_id={request.site_id} route={route_name!r}"
            )
        else:
            # ── Regular guided-tour Q&A ───────────────────────────────────────
            route_ctx = f"Current route: {route_name}. " if route_name else ""
            prompt = (
                f"site_id={request.site_id}\n"
                f"{route_ctx}"
                f"Current position: lat={lat}, lng={lng}\n"
                f"Visitor says: {visitor_message}"
            )
            logger.info(
                f"[/tour] Phase 3 — guide_agent | site_id={request.site_id} "
                f"message={visitor_message!r} lat={lat} lng={lng}"
            )

        run = await guide_agent.arun(prompt, session_id=request.session_id)
        guide_response = (run.content or "").strip()
        logger.info(f"[/tour] Phase 3 — guide_agent response: {guide_response!r}")
        return _TourResponse(
            phase="guided_tour",
            message=guide_response
            or "I'm not sure about that. Please ask a staff member.",
        )

    # ── Phase 1: Onboarding — generate questions ──────────────────────────────
    if no_message and no_context:
        p1_prompt = f"Generate 5 onboarding questions for site_id={request.site_id}"
        logger.info(
            f"[/tour] Phase 1 ── question_gen_agent ──\n"
            f"  site_id     : {request.site_id}\n"
            f"  session     : {request.session_id}\n"
            f"  full_prompt : {p1_prompt!r}"
        )
        run = await question_gen_agent.arun(
            p1_prompt,
            session_id=request.session_id,
        )
        _log_tool_calls(run, "Phase1/qgen")
        content = run.content or ""
        logger.debug(f"[/tour] Phase 1 raw agent output:\n{content}")
        # Strip markdown code fences if the model wrapped the JSON
        content = (
            content.strip()
            .removeprefix("```json")
            .removeprefix("```")
            .removesuffix("```")
            .strip()
        )
        try:
            questions: List[str] = json.loads(content)
            if not isinstance(questions, list):
                raise ValueError("expected JSON array")
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error(
                f"[/tour] Phase 1 — failed to parse questions JSON: {exc}\nRaw: {content}"
            )
            raise HTTPException(
                status_code=502, detail="Agent returned malformed questions JSON"
            )
        logger.info(
            f"[/tour] Phase 1 ─ question_gen_agent RESPONSE ─\n"
            f"  {len(questions)} question(s): {questions}"
        )
        return _TourResponse(
            phase="onboarding",
            message="Here are your onboarding questions.",
            questions=questions,
        )

    # ── Phase 2: Route selection — pick best route from answers ───────────────
    if has_answers:
        answer_count = len(request.context.answers)
        answers_text = "\n".join(
            f"Q: {a.question}\nA: {a.answer}" for a in request.context.answers
        )
        p2_prompt = f"site_id={request.site_id}\n\nVisitor answers:\n{answers_text}"
        logger.info(
            f"[/tour] Phase 2 ── route_selection_agent ──\n"
            f"  site_id      : {request.site_id}\n"
            f"  session      : {request.session_id}\n"
            f"  answer_count : {answer_count}"
        )
        for i, a in enumerate(request.context.answers, 1):
            logger.info(
                f"[/tour] Phase 2   Answer {i}/{answer_count}: "
                f"Q={a.question!r}  A={a.answer!r}"
            )
        logger.info(f"[/tour] Phase 2   full_prompt:\n{p2_prompt}")
        run = await route_selection_agent.arun(
            p2_prompt,
            session_id=request.session_id,
        )
        _log_tool_calls(run, "Phase2/route")
        content = run.content or ""
        logger.debug(f"[/tour] Phase 2 raw agent output:\n{content}")
        content = (
            content.strip()
            .removeprefix("```json")
            .removeprefix("```")
            .removesuffix("```")
            .strip()
        )
        try:
            result: dict = json.loads(content)
        except json.JSONDecodeError as exc:
            logger.error(
                f"[/tour] Phase 2 — failed to parse route JSON: {exc}\nRaw: {content}"
            )
            raise HTTPException(
                status_code=502, detail="Agent returned malformed route JSON"
            )
        logger.info(
            f"[/tour] Phase 2 ─ route_selection_agent RESPONSE ─\n"
            f"  route_id   : {result.get('recommended_route_id')}\n"
            f"  route_name : {result.get('recommended_route_name')!r}\n"
            f"  reasoning  : {result.get('reasoning')!r}"
        )
        return _TourResponse(
            phase="route_selection",
            message=result.get("reasoning", "Route selected."),
            recommended_route_id=result.get("recommended_route_id"),
            recommended_route_name=result.get("recommended_route_name"),
        )

    logger.warning(
        f"[/tour] Unrecognised state | site_id={request.site_id} "
        f"message={request.message!r} context={request.context}"
    )
    raise HTTPException(
        status_code=400, detail="Unrecognised request state. See endpoint docs."
    )
