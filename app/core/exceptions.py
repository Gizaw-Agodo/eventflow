
from fastapi import HTTPException


class AppException(HTTPException):
    def __init__(
        self,
        status_code: int,
        code: str,
        detail: str,
    ) -> None:
        super().__init__(
            status_code=status_code,
            detail=detail,
        )
        self.code = code
        self.message = detail


class BadRequestException(AppException):
    """Returns 400."""

    def __init__(self, detail: str = "Bad request") -> None:
        super().__init__(400, "BAD_REQUEST", detail)


class UnauthorizedException(AppException):
    """Returns 401."""

    def __init__(self, detail: str = "Unauthorized") -> None:
        super().__init__(401, "UNAUTHORIZED", detail)


class ForbiddenException(AppException):
    """Returns 403."""

    def __init__(self, detail: str = "Access forbidden") -> None:
        super().__init__(403, "FORBIDDEN", detail)


class NotFoundException(AppException):
    """Returns 404."""

    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(404, "RESOURCE_NOT_FOUND", detail)


class ConflictException(AppException):
    """Returns 409."""

    def __init__(self, detail: str = "Resource conflict") -> None:
        super().__init__(409, "RESOURCE_CONFLICT", detail)


class InternalServerError(AppException):
    """Returns 500."""

    def __init__(self, detail: str = "Internal server error") -> None:
        super().__init__(500, "INTERNAL_SERVER_ERROR", detail)
