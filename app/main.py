"""
Точка входа приложения.
"""

import asyncio
import logging

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError

from app.api.routes import crawl, pages
from app.core.database import engine, Base

logger = logging.getLogger(__name__)

app = FastAPI(title="Async Web Crawler")


@app.on_event("startup")
async def startup() -> None:
    """Создаёт таблицы в БД при старте приложения."""
    for _ in range(10):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            break
        except OperationalError:
            logger.info("Postgres ещё не готов, ждём 1 сек...")
            await asyncio.sleep(1)
    else:
        raise RuntimeError("Не удалось подключиться к Postgres")


# Роуты
app.include_router(crawl.router)
app.include_router(pages.router)
