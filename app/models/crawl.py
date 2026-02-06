"""
Модель для хранения информации о запуске краулинга (snapshot).
"""

from datetime import datetime
from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class Crawl(Base):
    """ORM-модель краулинга."""

    __tablename__ = "crawls"

    id: Mapped[int] = mapped_column(primary_key=True)
    start_url: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    pages_count: Mapped[int] = mapped_column(Integer, default=0)
    started_at: Mapped[datetime] = mapped_column(DateTime,
                                                 default=datetime.utcnow())
    finished_at: Mapped[datetime | None] = mapped_column(DateTime,
                                                         nullable=True)
