from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Provider: groq | gemini | off
    llm_provider: str = "off"
    # Mode: off | minimal (1 call) | balanced (2 calls) | full (4-5+ calls)
    llm_mode: str = "off"
    gemini_mode: str = ""  # legacy alias for llm_mode

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"

    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"

    max_fix_retries: int = 1
    generated_projects_dir: str = "../generated_projects"
    host: str = "0.0.0.0"
    port: int = 8000
    database_url: str = "sqlite+aiosqlite:///./agent_team.db"

    @field_validator("groq_api_key", "gemini_api_key", mode="before")
    @classmethod
    def strip_api_keys(cls, value: str) -> str:
        return (value or "").strip()

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def projects_path(self) -> Path:
        path = Path(self.generated_projects_dir).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
