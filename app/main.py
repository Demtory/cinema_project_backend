from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1 import v1_router
from app.services.exceptions import ServiceError

app = FastAPI(
    title="Cinema Project Backend",
    description="REST API для кинотеатра: фильмы, сеансы, бронирование билетов и расчёт стоимости",
    version="0.1.0",
)


@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )


app.include_router(v1_router)


@app.get("/health", tags=["health"])
async def health():
    return {"status": "ok"}
