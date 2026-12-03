from typing import Any, Dict, Optional

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Base application exception for structured API error responses."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: str = "APP_ERROR",
        details: Optional[Any] = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found", details: Any = None) -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND, "NOT_FOUND", details)


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Authentication required", details: Any = None) -> None:
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, "UNAUTHORIZED", details)


class ForbiddenException(AppException):
    def __init__(self, message: str = "Insufficient permissions", details: Any = None) -> None:
        super().__init__(message, status.HTTP_403_FORBIDDEN, "FORBIDDEN", details)


class BadRequestException(AppException):
    def __init__(self, message: str = "Bad request", details: Any = None) -> None:
        super().__init__(message, status.HTTP_400_BAD_REQUEST, "BAD_REQUEST", details)


class ConflictException(AppException):
    def __init__(self, message: str = "Resource conflict", details: Any = None) -> None:
        super().__init__(message, status.HTTP_409_CONFLICT, "CONFLICT", details)


class PaymentException(AppException):
    def __init__(self, message: str = "Payment processing failed", details: Any = None) -> None:
        super().__init__(message, status.HTTP_402_PAYMENT_REQUIRED, "PAYMENT_ERROR", details)


def _error_payload(
    request: Request,
    status_code: int,
    error_code: str,
    message: str,
    details: Any = None,
) -> Dict[str, Any]:
    request_id = getattr(request.state, "request_id", None)
    payload: Dict[str, Any] = {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "status_code": status_code,
        },
    }
    if details is not None:
        payload["error"]["details"] = details
    if request_id:
        payload["request_id"] = request_id
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    """Register centralized exception handlers on the FastAPI app."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(
                request, exc.status_code, exc.error_code, exc.message, exc.details
            ),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        errors = [
            {
                "field": ".".join(str(loc) for loc in err["loc"]),
                "message": err["msg"],
                "type": err["type"],
            }
            for err in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=_error_payload(
                request,
                status.HTTP_422_UNPROCESSABLE_CONTENT,
                "VALIDATION_ERROR",
                "Request validation failed",
                errors,
            ),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_payload(
                request,
                status.HTTP_500_INTERNAL_SERVER_ERROR,
                "INTERNAL_SERVER_ERROR",
                "An unexpected error occurred",
            ),
        )
