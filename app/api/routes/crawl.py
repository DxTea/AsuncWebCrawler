from fastapi import APIRouter, BackgroundTasks, Query, Depends
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.crawl import CrawlIn, CrawlStatus
from app.models.crawl import Crawl
from app.crawler.core import Crawler
from app.api.deps import get_db

router = APIRouter(prefix="/crawl", tags=["crawl"])


@router.post("")
async def start_crawl(payload: CrawlIn, background_tasks: BackgroundTasks):
    """Старт краулинга в фоне."""
    crawler = Crawler(
        start_url=str(payload.url),
        max_depth=payload.max_depth,
        concurrency=payload.max_concurrency,
        same_domain_only=payload.same_domain_only,
        domain_rate_limit=payload.domain_rate_limit,
        request_timeout=payload.request_timeout,
    )
    background_tasks.add_task(crawler.run)
    return {"message": "Crawl started"}


@router.get("/status", response_model=list[CrawlStatus])
async def list_crawls_status(
        status: str | None = Query(default=None),
        db: AsyncSession = Depends(get_db)
):
    """Возвращает список всех краулингов с фильтром по статусу."""
    stmt = select(Crawl).order_by(desc(Crawl.started_at))
    if status:
        stmt = stmt.where(Crawl.status == status)
    result = await db.execute(stmt)
    crawls = result.scalars().all()

    return [
        CrawlStatus(
            id=c.id,
            url=c.start_url,
            status=c.status,
            pages_count=c.pages_count,
            started_at=c.started_at,
            finished_at=c.finished_at,
        )
        for c in crawls
    ]
