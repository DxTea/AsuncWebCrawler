"""
Асинхронный HTTP-клиент для загрузки страниц с контролем конкурентности.
"""

import asyncio
import logging
import httpx

logger = logging.getLogger(__name__)


class PageFetcher:
    """Асинхронный fetcher страниц с ограничением concurrency и обработкой редиректов."""

    def __init__(self, semaphore: asyncio.Semaphore,
                 request_timeout: int) -> None:
        self.semaphore = semaphore
        # Включаем follow_redirects=True, чтобы автоматически следовать за 301/302
        self.client = httpx.AsyncClient(
            timeout=request_timeout,
            follow_redirects=True
        )

    async def fetch(self, url: str) -> tuple[str | None, str | None]:
        """
        Загружает HTML страницы по URL.
        Возвращает кортеж: (HTML или None, конечный URL или None)
        """
        async with self.semaphore:
            try:
                response = await self.client.get(url)
                response.raise_for_status()
                final_url = str(response.url)  # Конечный URL после редиректа
                return response.text, final_url
            except httpx.RequestError as e:
                logger.warning("Ошибка загрузки %s: %s", url, e)
                return None, None
            except httpx.HTTPStatusError as e:
                logger.warning(
                    "Ошибка HTTP %s при загрузке %s: %s",
                    e.response.status_code,
                    url,
                    e
                )
                return None, str(
                    e.request.url)  # возвращаем URL запроса, даже если ошибка

    async def close(self) -> None:
        """Закрывает HTTP-клиент."""
        await self.client.aclose()
