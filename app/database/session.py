from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    async_sessionmaker, 
    AsyncSession, 
    create_async_engine
)

from app.core.config import settings

engine = create_async_engine(
    url= settings.DATABASE_URL, 
    echo = settings.DEBUG, 
    pool_pre_ping = True
)

AsyncSessionLocal = async_sessionmaker(
    bind= engine, 
    class_=AsyncSession, 
    expire_on_commit= False,
    autoflush= False,
)

async def get_db() -> AsyncGenerator[AsyncSession, None]: 
    async with AsyncSessionLocal() as session : 
        yield session

async def close_db() -> None: 
    await engine.dispose()