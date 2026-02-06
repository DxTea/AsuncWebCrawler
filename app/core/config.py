"""
Настройки приложения через Pydantic BaseSettings.
Все дефолтные значения берутся из .env.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Настройки приложения."""

    # Настройки базы данных
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str

    # Настройки краулера
    crawler_max_depth: int
    crawler_max_concurrency: int
    crawler_domain_rate_limit: int
    crawler_request_timeout: int  # сек

    @property
    def database_url(self) -> str:
        """Формирует строку подключения к PostgreSQL."""
        return (
            f"postgresql+asyncpg://{self.db_user}:"
            f"{self.db_password}@{self.db_host}:"
            f"{self.db_port}/{self.db_name}"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
