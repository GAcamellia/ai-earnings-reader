from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "AI Financial Report Agent"
    app_env: str = "development"
    database_url: str = Field(
        default=f"sqlite:///{(BASE_DIR / 'financial_reports.db').as_posix()}",
        alias="DATABASE_URL",
    )
    sec_user_agent: str = Field(
        default="AI Financial Report Agent contact@example.com",
        alias="SEC_USER_AGENT",
    )
    sec_base_url: str = Field(default="https://data.sec.gov", alias="SEC_BASE_URL")
    sec_www_url: str = Field(default="https://www.sec.gov", alias="SEC_WWW_URL")
    default_watchlist: str = Field(
        default="AAPL,MSFT,NVDA,TSLA",
        alias="WATCHLIST_DEFAULT",
    )
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
