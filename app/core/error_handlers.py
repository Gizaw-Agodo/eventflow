import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.error_schemas import (
    ErrorBody,
    ErrorDetail,
    ErrorResponse,
)
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


def create_error_response(
    request: Request,
    status_code: int,
    code: str,
    message: str,
    details: list[ErrorDetail] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:

    response = ErrorResponse(
        error=ErrorBody(
            code=code,
            message=message,
            details=details or [],
        ),
    )

    return JSONResponse(
        status_code=status_code, content=response.model_dump(mode="json")
    )


async def app_exception_handler(
    request: Request,
    exc: AppException,
) -> JSONResponse:

    return create_error_response(
        request=request,
        status_code=exc.status_code,
        code=exc.code,
        message=exc.detail,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:

    details: list[ErrorDetail] = []

    for error in exc.errors():
        location = error["loc"]

        field_parts = [
            str(part)
            for part in location
            if part not in {"body", "query", "path", "header", "cookie"}
        ]

        details.append(
            ErrorDetail(
                field=".".join(field_parts) or None,
                code=error["type"],
                message=error["msg"],
            )
        )

    return create_error_response(
        request=request,
        status_code=422,
        code="VALIDATION_ERROR",
        message="Request validation failed.",
        details=details,
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:

    status_codes = {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "RESOURCE_NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "RESOURCE_CONFLICT",
        429: "RATE_LIMIT_EXCEEDED",
    }

    return create_error_response(
        request=request,
        status_code=exc.status_code,
        code=status_codes.get(exc.status_code, "HTTP_ERROR"),
        message=exc.detail,
    )


async def unhandled_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.info(exc)
    return create_error_response(
        request=request,
        status_code=500,
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred.",
    )


def register_exception_handlers(app: FastAPI) -> None:

    app.add_exception_handler(
        AppException,
        app_exception_handler,  # type: ignore
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,  # type: ignore
    )

    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,  # type: ignore
    )

    app.add_exception_handler(
        Exception,
        unhandled_exception_handler,
    )
