from typing import Optional

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    llm_model_id: str = Field(default="gpt-4o-mini")
    # Agent runs on 8001; backend (with MCP) runs on 8000
    backend_mcp_url: str = Field(default="http://localhost:8000/mcp/mcp")

    # Supabase / Agno session-storage DB
    # Option A: provide SUPABASE_DB_URL directly (full postgresql:// string)
    # Option B: provide SUPABASE_URL + SUPABASE_DB_PASSWORD (URL is constructed automatically)
    supabase_db_url: Optional[str] = Field(default=None)
    supabase_url: Optional[str] = Field(default=None)
    supabase_db_password: Optional[str] = Field(default=None)

    @model_validator(mode="after")
    def _construct_db_url(self) -> "Settings":
        if not self.supabase_db_url and self.supabase_url and self.supabase_db_password:
            import urllib.parse

            host = (
                self.supabase_url.replace("https://", "")
                .replace("http://", "")
                .rstrip("/")
            )
            # Supabase REST API host is [ref].supabase.co
            # Direct Postgres DB host is db.[ref].supabase.co
            if not host.startswith("db."):
                host = f"db.{host}"
            pwd = urllib.parse.quote(self.supabase_db_password, safe="")
            # AsyncPostgresDb (SQLAlchemy async engine) requires the asyncpg
            # driver — use postgresql+asyncpg:// not postgresql://
            self.supabase_db_url = (
                f"postgresql+asyncpg://postgres:{pwd}@{host}:5432/postgres"
            )
        return self


settings = Settings()
