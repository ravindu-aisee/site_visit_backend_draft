from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools

from ..config.constants import QUESTION_GEN_SYSTEM_PROMPT
from ..config.settings import settings

question_gen_agent = Agent(
    name="Question Generator",
    model=OpenAIChat(id=settings.llm_model_id),
    tools=[
        MCPTools(
            transport="streamable-http",
            url=settings.backend_mcp_url,
            refresh_connection=False,
            timeout_seconds=30,
        )
    ],
    instructions=QUESTION_GEN_SYSTEM_PROMPT,
    markdown=True,
    # show_tool_calls=True,
    debug_mode=False,
)
