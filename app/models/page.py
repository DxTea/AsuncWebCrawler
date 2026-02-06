"""
Модель для хранения информации о страницах.
"""

from datetime import datetime
from sqlalchemy import String, Text, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Page(Base):
    """ORM-модель страницы."""

    __tablename__ = "pages"

    id: Mapped[int] = mapped_column(primary_key=True)
    url: Mapped[str] = mapped_column(String, unique=True, index=True)
    title: Mapped[str | None] = mapped_column(String)
    html: Mapped[str] = mapped_column(Text)
    last_seen_crawl_id: Mapped[int | None] = mapped_column(Integer,
                                                           nullable=True)
    fetched_at: Mapped[datetime] = mapped_column(DateTime,
                                                 default=datetime.utcnow())
