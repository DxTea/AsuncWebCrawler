"""
Модель для хранения связей между страницами в рамках одного краулинга.
"""

from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class PageLink(Base):
    """Связи между страницами (from_page -> to_page) в рамках одного краулинга."""

    __tablename__ = "page_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    from_page_id: Mapped[int] = mapped_column(Integer, nullable=False)
    to_page_id: Mapped[int] = mapped_column(Integer, nullable=False)
    crawl_id: Mapped[int] = mapped_column(Integer, nullable=False)
