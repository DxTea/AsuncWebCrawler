from fastapi import APIRouter, HTTPException, Query, Depends, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.page import Page
from app.schemas.page import PageListItem, PageHTML
from app.crawler.utils import normalize_url
from app.api.deps import get_db

router = APIRouter(prefix="/pages", tags=["pages"])


@router.get("", response_model=list[PageListItem])
async def list_pages(
        query: str | None = Query(default=None),
        skip: int = Query(default=0),
        limit: int = Query(default=20),
        db: AsyncSession = Depends(get_db),
):
    """Возвращает список страниц с поиском по URL и title."""
    stmt = select(Page.url, Page.title, Page.fetched_at)
    if query:
        stmt = stmt.where(
            or_(
                Page.url.ilike(f"%{query}%"),
                Page.title.ilike(f"%{query}%")
            )
        )
    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return [PageListItem(**row._asdict()) for row in result.all()]


@router.get("/html", response_model=PageHTML)
async def get_page_html(url: str, db: AsyncSession = Depends(get_db)):
    """Возвращает HTML конкретной страницы."""
    normalized = normalize_url(url)
    page = await db.scalar(select(Page).where(Page.url == normalized))
    if not page:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Страница не найдена")
    return PageHTML(url=page.url, html=page.html, fetched_at=page.fetched_at)
