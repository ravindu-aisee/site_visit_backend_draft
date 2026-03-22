"""
Request schemas for the AiSee Site Tour Agent API endpoints.

All request models use Pydantic for validation and serialization.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class Answer(BaseModel):
    """
    A single question-answer pair from visitor onboarding.

    Attributes:
        question: The question that was asked to the visitor.
        answer: The visitor's spoken answer (transcribed from STT).
    """

    question: str = Field(
        ..., description="The question that was asked to the visitor."
    )
    answer: str = Field(
        ..., description="The visitor's spoken answer (transcribed from STT)."
    )


class SelectRouteRequest(BaseModel):
    """
    Request payload for route selection endpoint.

    Attributes:
        site_id: Unique identifier of the site.
        answers: List of question-answer pairs from the onboarding session.
    """

    site_id: int = Field(..., description="Unique identifier of the site.")
    answers: List[Answer] = Field(
        ..., description="List of question-answer pairs from the onboarding session."
    )


class GuideRequest(BaseModel):
    """
    Request payload for real-time tour guidance endpoint.

    Attributes:
        site_id: Unique identifier of the site.
        route_id: Unique identifier of the active tour route.
        message: The visitor's spoken question or comment (transcribed from STT).
    """

    site_id: int = Field(..., description="Unique identifier of the site.")
    route_id: int = Field(
        ..., description="Unique identifier of the active tour route."
    )
    message: str = Field(
        ...,
        description="The visitor's spoken question or comment (transcribed from STT).",
    )
