"""
SiteTourTeam — multi-agent coordinator for complex tour scenarios.

The Team is a top-level orchestrator for coordinated multi-agent reasoning.
Currently, the system uses individual workflows for normal operations:
  - onboarding_workflow handles Phase 1 (question generation)
  - route_selection_workflow handles Phase 2 (answer → route)
  - site_guide_agent handles Phase 3 (live Q&A)

This team module is reserved for future complex coordination scenarios.
"""

from __future__ import annotations

from functools import lru_cache

from agno.models.openai import OpenAIChat
from agno.team import Team, TeamMode

from ..config.settings import settings
from ..db.connections import agent_db
from ..mcp.backend_mcp_client import create_backend_mcp_tools
from ..utils.logger import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def get_site_tour_team() -> Team:
    """
    Build and return the SiteTourTeam singleton.

    Currently a placeholder for future multi-agent coordination scenarios.

    Returns:
        Configured Agno Team in coordinate mode.
    """
    logger.info("Initializing site tour team (placeholder)")

    return Team(
        name="site-tour-team",
        id="site-tour-team",
        mode=TeamMode.coordinate,
        model=OpenAIChat(id=settings.llm_model_id),
        instructions="""\
        You are the lead coordinator for an AI-powered accessible site tour system.
        Your team helps visually impaired visitors navigate physical sites safely
        and enjoyably.

        Always prioritise visitor safety, comfort, and a positive experience.
        Keep all responses concise and suitable for text-to-speech output.
        """,
        members=[],
        tools=[create_backend_mcp_tools()],
        db=agent_db,
        add_history_to_context=True,
        num_history_runs=3,
        markdown=False,
        debug_mode=settings.debug_agents,
    )


site_tour_team: Team = get_site_tour_team()
