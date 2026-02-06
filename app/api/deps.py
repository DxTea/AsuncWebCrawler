"""
Общие зависимости FastAPI.
"""

from collections.abc import AsyncGenerator
from app.core.database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Возвращает асинхронную сессию базы данных.
    Используется в Depends() для роутов.
    """
    async with AsyncSessionLocal() as session:
        yield session
