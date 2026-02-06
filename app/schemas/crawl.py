"""
Схемы для работы с краулингом.
"""

from datetime import datetime
from pydantic import BaseModel, HttpUrl
from app.core.config import settings


class CrawlIn(BaseModel):
    """Входные параметры для старта краулинга."""
    url: HttpUrl
    max_depth: int = settings.crawler_max_depth
    max_concurrency: int = settings.crawler_max_concurrency
    same_domain_only: bool = True
    domain_rate_limit: int = settings.crawler_domain_rate_limit
    request_timeout: int = settings.crawler_request_timeout


class CrawlStatus(BaseModel):
    """Статус выполнения краулинга."""
    id: int
    url: str
    status: str  # running | done | failed
    pages_count: int
    started_at: datetime
    finished_at: datetime | None
