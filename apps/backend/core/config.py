from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PANORAMA API"
    app_version: str = "0.1.0"
    app_env: str = "dev"
    log_level: str = "INFO"
    api_prefix: str = "/api/v1"
    database_url: str | None = None
    postgres_dsn: str | None = None
    supabase_db_url: str | None = None

    # Algorithm defaults
    r: float = 0.0175
    u: float = 0.75
    lgd: float = 0.80
    T: int = 12
    l_min: float = 200.0
    l_max: float = 25_000.0
    pd_ref: float = 0.08
    pd_fin_ref: float = 0.02

    # Optional parquet path for dataset="file"
    data_path: str | None = None

    # Database
    database_url: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def db_dsn(self) -> str | None:
        return self.database_url or self.postgres_dsn or self.supabase_db_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
