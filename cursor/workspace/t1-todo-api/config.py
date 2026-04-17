from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """集中读取环境变量，避免魔法字符串散落在各模块。"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    jwt_secret_key: str = "dev-only-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    app_name: str = "Todo API"
    app_summary: str = "带 JWT 与用户隔离的 Todo REST API"


@lru_cache
def get_settings() -> Settings:
    return Settings()
