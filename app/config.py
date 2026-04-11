from functools import lru_cache

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    port: int = Field(default=8000, validation_alias=AliasChoices("PORT"))
    cors_origins: str = Field(
        default="http://localhost:5173,http://localhost:3000",
        validation_alias=AliasChoices("CORS_ORIGINS"),
    )

    database_url: str | None = Field(default=None, validation_alias=AliasChoices("DATABASE_URL"))
    pghost: str = Field(default="localhost", validation_alias=AliasChoices("PGHOST"))
    pgport: int = Field(default=5432, validation_alias=AliasChoices("PGPORT"))
    pguser: str = Field(default="postgres", validation_alias=AliasChoices("PGUSER"))
    pgpassword: str = Field(default="", validation_alias=AliasChoices("PGPASSWORD"))
    pgdatabase: str = Field(default="bibliotech", validation_alias=AliasChoices("PGDATABASE"))

    bibliotech_api_key: str | None = Field(
        default=None,
        validation_alias=AliasChoices("BIBLIOTECH_API_KEY"),
    )
    loan_days_default: int = Field(default=14, validation_alias=AliasChoices("LOAN_DAYS_DEFAULT"))

    redis_url: str | None = Field(default=None, validation_alias=AliasChoices("REDIS_URL"))
    cache_ttl_seconds: int = Field(default=120, validation_alias=AliasChoices("CACHE_TTL_SECONDS"))

    def conninfo(self) -> str:
        if self.database_url:
            return self.database_url
        return (
            f"host={self.pghost} port={self.pgport} dbname={self.pgdatabase} "
            f"user={self.pguser} password={self.pgpassword}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
