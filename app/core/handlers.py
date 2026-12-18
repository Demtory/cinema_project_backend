import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException, ErrorCode
from app.core.logging import request_id_var

logger = logging.getLogger("app.errors")


def _get_request_id(request: Request) -> str:
    return getattr(request.state, "request_id", request_id_var.get())


def _build_error_payload(
    request: Request,
    code: str,
    message: str,
    field: str | None = None,
    details: dict | None = None,
) -> dict:
    return {
        "error": {
            "code": code,
            "message": message,
            "field": field,
            "details": details or {},
            "request_id": _get_request_id(request),
        }
    }


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        detail = exc.detail if isinstance(exc.detail, dict) else {}
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(
                request=request,
                code=detail.get("code", ErrorCode.HTTP_ERROR.value),
                message=detail.get("message", "Ошибка запроса"),
                field=detail.get("field"),
                details=detail.get("details"),
            ),
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        first_field = None
        for err in exc.errors():
            loc = [str(part) for part in err.get("loc", ()) if part != "body"]
            field_name = ".".join(loc) if loc else None
            if first_field is None and field_name:
                first_field = field_name
            errors.append(
                {
                    "field": field_name,
                    "message": err.get("msg", "Некорректное значение"),
                    "type": err.get("type", "validation_error"),
                }
            )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_build_error_payload(
                request=request,
                code=ErrorCode.VALIDATION_ERROR.value,
                message="Ошибка валидации входных данных",
                field=first_field,
                details={"errors": errors},
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        status_to_code = {
            status.HTTP_401_UNAUTHORIZED: ErrorCode.UNAUTHORIZED.value,
            status.HTTP_403_FORBIDDEN: ErrorCode.FORBIDDEN.value,
            status.HTTP_404_NOT_FOUND: ErrorCode.NOT_FOUND.value,
            status.HTTP_405_METHOD_NOT_ALLOWED: ErrorCode.METHOD_NOT_ALLOWED.value,
            status.HTTP_409_CONFLICT: ErrorCode.CONFLICT.value,
        }
        code = status_to_code.get(exc.status_code, ErrorCode.HTTP_ERROR.value)
        message = exc.detail if isinstance(exc.detail, str) else "Ошибка HTTP-запроса"
        return JSONResponse(
            status_code=exc.status_code,
            content=_build_error_payload(
                request=request,
                code=code,
                message=message,
            ),
            headers=exc.headers,
        )

    @app.exception_handler(IntegrityError)
    async def integrity_exception_handler(request: Request, exc: IntegrityError):
        logger.warning("Database integrity error on %s %s: %s", request.method, request.url.path, exc.orig)
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=_build_error_payload(
                request=request,
                code=ErrorCode.CONFLICT.value,
                message="Конфликт данных в базе",
            ),
        )

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception):
        request_id = _get_request_id(request)
        token = request_id_var.set(request_id)
        try:
            logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        finally:
            request_id_var.reset(token)

        headers = {"X-Request-ID": request_id} if request_id and request_id != "-" else None
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_build_error_payload(
                request=request,
                code=ErrorCode.INTERNAL_SERVER_ERROR.value,
                message="Внутренняя ошибка сервера",
            ),
            headers=headers,
        )
