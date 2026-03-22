"""
RouteMatch — structured output schema for the RouteMatcherAgent.

The RouteMatcherAgent produces a JSON object matching this model containing
the best-matched route and a TTS-ready announcement text.
"""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class RouteMatch(BaseModel):
    """
    The single best-matching route for a visitor, selected by the
    RouteMatcherAgent based on VisitorPreferences.

    Used as `Agent(response_model=RouteMatch)` on the RouteMatcherAgent.
    """

    # ── Selected Route ────────────────────────────────────────────────────────
    route_id: str = Field(
        description="Unique identifier of the selected route (from the backend system).",
    )
    route_name: str = Field(
        description="Human-readable name of the selected route.",
    )

    # ── Match Quality ─────────────────────────────────────────────────────────
    match_score: float = Field(
        ge=0.0,
        le=1.0,
        description=(
            "Confidence score for this match (0.0 = poor, 1.0 = perfect). "
            "A score below 0.5 should be flagged to the visitor."
        ),
    )
    match_reason: str = Field(
        description=(
            "One concise sentence explaining why this route was chosen "
            "(for logging and backend display, not read aloud)."
        ),
    )

    # ── Route Metadata ────────────────────────────────────────────────────────
    estimated_duration_minutes: int = Field(
        ge=0,
        description="Estimated time to complete the route in minutes.",
    )
    difficulty_level: Optional[str] = Field(
        default=None,
        description="Difficulty label from the backend (e.g. 'easy', 'moderate', 'challenging').",
    )
    is_wheelchair_accessible: bool = Field(
        default=False,
        description="Whether the route is fully wheelchair accessible.",
    )
    highlight_pois: List[str] = Field(
        default_factory=list,
        description="Top 3 points of interest on this route that match visitor interests.",
    )

    # ── TTS-Ready Announcement ────────────────────────────────────────────────
    announcement_text: str = Field(
        description=(
            "Warm, concise announcement to be read aloud to the visitor via TTS. "
            "≤ 40 words. Written as direct speech without technical jargon. "
            "Example: 'We found the perfect route for you — the Rose Garden Walk. "
            "It takes about 45 minutes and includes the Victorian greenhouse and "
            "the sensory garden, which we think you'll love.'"
        ),
    )

    # ── Fallback Flag ─────────────────────────────────────────────────────────
    is_fallback: bool = Field(
        default=False,
        description=(
            "True if no route scored above the minimum threshold and this is a "
            "best-effort recommendation. The backend may choose to present "
            "alternatives or prompt the visitor to adjust preferences."
        ),
    )
