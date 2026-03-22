from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

from ..config.constants import ROUTE_SELECTION_SYSTEM_PROMPT
from ..config.settings import settings

route_selection_agent = Agent(
    name="Route Selection",
    model=OpenAIChat(id=settings.llm_model_id),
    tools=[
        MCPTools(
            transport="streamable-http",
            url=settings.backend_mcp_url,
            refresh_connection=False,
            timeout_seconds=30,
        )
    ],
    instructions=ROUTE_SELECTION_SYSTEM_PROMPT,
    markdown=False,
    # show_tool_calls=True,
    debug_mode=False,
)
