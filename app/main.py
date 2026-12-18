from contextlib import asynccontextmanager

from fastapi import FastAPI

import app.models  # noqa: F401
from app.api.v1 import v1_router
from app.core.database import Base, engine
from app.core.handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.middleware.logging import RequestLoggingMiddleware

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(title="Cinema Project Backend", lifespan=lifespan)

app.add_middleware(RequestLoggingMiddleware)
register_exception_handlers(app)
app.include_router(v1_router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}
