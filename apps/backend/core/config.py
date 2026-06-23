"""Módulo de configuração da aplicação.

Gerencia todas as configurações da aplicação através de variáveis de ambiente,
com valores padrão sensatos para desenvolvimento.

Configurações:
    - Banco de dados (PostgreSQL, Supabase)
    - Autenticação JWT
    - Armazenamento (S3/MinIO)
    - Parâmetros padrão do algoritmo de otimização
    - Limites de upload e cache

Exemplo de uso:
    >>> from config import get_settings
    >>> settings = get_settings()
    >>> print(settings.api_prefix)
    /api/v1
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação PANORAMA API.

    Carrega variáveis de ambiente de arquivo .env e variáveis do sistema.
    Todas as configurações sensíveis (senhas, chaves) são obrigatórias em produção.
    """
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

    # Upload settings
    upload_max_mb: int = 200
    upload_allowed_types: list[str] = ["csv", "parquet"]
    presign_expiration_seconds: int = 900

    # Storage (S3/MinIO)
    storage_provider: str = "minio"
    storage_endpoint_url: str | None = None
    storage_public_endpoint_url: str | None = None
    storage_access_key: str | None = None
    storage_secret_key: str | None = None
    storage_bucket: str | None = None
    storage_region: str | None = None
    storage_use_ssl: bool = False

    # Database
    database_url: str | None = None

    # JWT
    jwt_secret: str = "super-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 1440  # 24h

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def db_dsn(self) -> str | None:
        """Resolve o DSN de conexão com o banco de dados.

        Retorna a primeira fonte de DSN configurada, na ordem de precedência:
        database_url, postgres_dsn e supabase_db_url.

        Returns:
            str | None: DSN de conexão se alguma fonte estiver configurada,
                None caso contrário.
        """
        return self.database_url or self.postgres_dsn or self.supabase_db_url



@lru_cache
def get_settings() -> Settings:
    """Retorna instância singleton de configurações.

    Usa cache para evitar ler variáveis de ambiente múltiplas vezes.
    
    Returns:
        Settings: Única instância de configurações da aplicação.
    """
    return Settings()
