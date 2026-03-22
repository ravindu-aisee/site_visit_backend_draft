"""
Backend MCP Client — gateway for all business data.

All site details, route lists, visitor location, and user history are
fetched by agents through this MCP client. No agent queries the database
directly; the backend owns all business data and exposes it via MCP.
"""

from __future__ import annotations

from agno.tools.mcp import MCPTools

from ..config.settings import settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


def create_backend_mcp_tools() -> MCPTools:
    """
    Create a new MCPTools instance pointing at the backend MCP server.

    Returns a fresh MCPTools instance. AgentOS manages the connect/close
    lifecycle automatically when used inside agents and workflows.

    Returns:
        Configured MCPTools instance for the backend MCP server.

    Usage::
        from src.mcp.backend_mcp_client import create_backend_mcp_tools

        agent = Agent(
            tools=[create_backend_mcp_tools()],
            ...
        )
    """
    logger.debug(f"Creating MCP tools instance for {settings.backend_mcp_url}")

    return MCPTools(
        transport="streamable-http",
        url=settings.backend_mcp_url,
        refresh_connection=True,
        timeout_seconds=60,
    )
