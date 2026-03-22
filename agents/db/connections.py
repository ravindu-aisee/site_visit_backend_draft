"""
Database connections module.

Provides the shared AsyncPostgresDb instance used by all Agno agents, teams,
and workflows for session persistence, agent memory, and run traces.

Note: This is Agno infrastructure storage only. All business data (sites,
      routes, visitors) is fetched by agents at runtime via the Backend MCP
      Server — never queried directly here.
"""

from __future__ import annotations

from functools import lru_cache

from agno.db.postgres import AsyncPostgresDb

from ..config.settings import settings
from ..utils.logger import get_logger

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def get_agent_db() -> AsyncPostgresDb:
    """
    Return a cached AsyncPostgresDb instance for Agno infrastructure storage.

    Returns a single shared instance (lru_cache ensures only one connection
    pool is created per process). Agno auto-creates required tables on first
    usage.

    Returns:
        Configured AsyncPostgresDb instance.

    Raises:
        RuntimeError: If SUPABASE_DB_URL is not configured.

    Usage::
        from src.db.connections import agent_db
        agent = Agent(db=agent_db, ...)
    """
    logger.info("Initializing Agno database connection")

    if not settings.supabase_db_url:
        logger.error("Database URL not configured")
        raise RuntimeError(
            "Cannot connect to Supabase. Set either:\n"
            "  SUPABASE_URL + SUPABASE_DB_PASSWORD  (auto-constructs the connection string)\n"
            "  SUPABASE_DB_URL  (explicit full connection string — overrides the above)\n"
            "Note: SUPABASE_SERVICE_KEY is a REST API key, not a DB password."
        )

    logger.debug(f"Database URL configured: {settings.supabase_db_url[:30]}...")
    db = AsyncPostgresDb(db_url=settings.supabase_db_url)
    logger.info("Agno database connection initialized successfully")
    return db


# Module-level alias — resolved lazily on first access so that missing
# Supabase settings only raise at call time, not at import time.
def __getattr__(name: str):
    if name == "agent_db":
        return get_agent_db()
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
