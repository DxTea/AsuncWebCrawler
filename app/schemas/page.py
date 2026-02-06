"""
Схемы для работы с веб-страницами.
"""

from datetime import datetime
from pydantic import BaseModel


class PageListItem(BaseModel):
    """Краткая информация о странице."""
    url: str
    title: str | None
    fetched_at: datetime


class PageHTML(BaseModel):
    """HTML-содержимое страницы."""
    url: str
    html: str
    fetched_at: datetime
