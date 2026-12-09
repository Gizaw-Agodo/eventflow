from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.core.config import settings
from app.database.session import close_db
import logging
from app.core.redis import close_redis

from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("starting %s", settings.PROJECT_NAME)

    yield

    await close_db()
    await close_redis()


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Distributed webhook delivery infrastructure",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
