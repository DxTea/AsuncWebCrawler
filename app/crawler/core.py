"""
Основной движок краулинга.
"""

import asyncio
import logging
from datetime import datetime
from urllib.parse import urlparse
from sqlalchemy import update, delete
from sqlalchemy.dialects.postgresql import insert
from app.core.database import AsyncSessionLocal
from app.crawler.fetcher import PageFetcher
from app.crawler.parser import PageParser
from app.crawler.utils import normalize_url
from app.models.page import Page
from app.models.crawl import Crawl

logger = logging.getLogger(__name__)


class DomainRateLimiter:
    """Ограничение одновременных запросов к одному домену."""

    def __init__(self, rate: int) -> None:
        self._limits: dict[str, asyncio.Semaphore] = {}
        self.rate = rate

    def get(self, domain: str) -> asyncio.Semaphore:
        if domain not in self._limits:
            self._limits[domain] = asyncio.Semaphore(self.rate)
        return self._limits[domain]


class Crawler:
    """Краулер веб-страниц."""

    def __init__(
            self,
            start_url: str,
            max_depth: int,
            concurrency: int,
            same_domain_only: bool,
            domain_rate_limit: int,
            request_timeout: int,
    ) -> None:
        self.start_url = normalize_url(start_url)
        self.max_depth = max_depth
        self.visited: set[str] = set()
        self.allowed_domain = urlparse(
            self.start_url).netloc if same_domain_only else None
        self.semaphore = asyncio.Semaphore(concurrency)
        self.domain_limiter = DomainRateLimiter(domain_rate_limit)
        self.pages_processed = 0
        self.crawl_id: int | None = None
        self.fetcher = PageFetcher(self.semaphore,
                                   request_timeout=request_timeout)

    async def _create_crawl(self) -> None:
        """Создаёт запись нового краулинга в БД с статусом 'running'."""
        async with AsyncSessionLocal() as session:
            crawl = Crawl(start_url=self.start_url, status="running")
            session.add(crawl)
            await session.commit()
            await session.refresh(crawl)
            self.crawl_id = crawl.id

    async def _update_crawl(self, status: str | None = None) -> None:
        """Обновляет статус и количество обработанных страниц."""
        if self.crawl_id is None:
            return
        async with AsyncSessionLocal() as session:
            values = {"pages_count": self.pages_processed}
            if status:
                values["status"] = status
                if status in ("done", "failed"):
                    values["finished_at"] = datetime.utcnow()

            await session.execute(
                update(Crawl).where(Crawl.id == self.crawl_id).values(
                    **values))
            await session.commit()

    async def _crawl_page(self, url: str, depth: int) -> None:
        url = normalize_url(url)

        if depth > self.max_depth or url in self.visited:
            return
        if self.allowed_domain and urlparse(url).netloc != self.allowed_domain:
            return

        self.visited.add(url)
        domain = urlparse(url).netloc

        async with self.domain_limiter.get(domain):
            html, final_url = await self.fetcher.fetch(url)
            if not html or not final_url:
                return
            final_url = normalize_url(final_url)

        title, links = PageParser.parse(html, final_url)
        html_cleaned = html.replace("\x00", "")

        async with AsyncSessionLocal() as session:
            stmt = (
                insert(Page)
                .values(
                    url=final_url,
                    title=title,
                    html=html_cleaned,
                    last_seen_crawl_id=self.crawl_id,
                )
                .on_conflict_do_update(
                    index_elements=["url"],
                    set_={
                        "title": title,
                        "html": html_cleaned,
                        "last_seen_crawl_id": self.crawl_id,
                    },
                )
            )
            await session.execute(stmt)
            await session.commit()

        self.pages_processed += 1
        await self._update_crawl()

        # Фильтруем только http/https ссылки для рекурсии
        valid_links = [
            normalize_url(link)
            for link in links
            if link.startswith("http://") or link.startswith("https://")
        ]

        tasks = [self._crawl_page(link, depth + 1) for link in valid_links]
        await asyncio.gather(*tasks, return_exceptions=True)

    async def cleanup_removed_pages(self) -> None:
        """Удаляет страницы, которых нет в текущем краулинге."""
        async with AsyncSessionLocal() as session:
            await session.execute(
                delete(Page).where(Page.last_seen_crawl_id != self.crawl_id))
            await session.commit()

    async def run(self) -> None:
        """Запуск краулинга."""
        try:
            await self._create_crawl()
            await self._crawl_page(self.start_url, 0)
            await self.cleanup_removed_pages()
            await self._update_crawl("done")
        except Exception as e:
            logger.exception("Краулинг завершился с ошибкой")
            await self._update_crawl("failed")
            raise e
        finally:
            await self.fetcher.close()
