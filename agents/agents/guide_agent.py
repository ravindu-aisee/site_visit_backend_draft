from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

from ..config.constants import GUIDE_SYSTEM_PROMPT
from ..config.settings import settings
from ..db.connections import agent_db
from ..tools.knowledge_tools import (
    find_nearest_facility,
    get_navigation_hint,
    search_knowledge,
)

guide_agent = Agent(
    name="Tour Guide",
    model=OpenAIChat(id=settings.llm_model_id),
    tools=[
        # MCP tools — fetch facts from the backend DB (routes, POIs, site info)
        MCPTools(
            transport="streamable-http",
            url=settings.backend_mcp_url,
            refresh_connection=False,
            timeout_seconds=30,
        ),
        # Local computed tools — GPS math, knowledge-base search
        find_nearest_facility,
        get_navigation_hint,
        search_knowledge,
    ],
    instructions=GUIDE_SYSTEM_PROMPT,
    markdown=False,
    # Per-session memory — history is stored in Supabase keyed by session_id
    db=agent_db,
    add_history_to_context=True,
    num_history_runs=5,
    # show_tool_calls=True,
    debug_mode=False,
)
