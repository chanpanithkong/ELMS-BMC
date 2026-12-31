from typing import Any
from fastapi import HTTPException, status


class AppError(HTTPException):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.details = details or {}
        super().__init__(status_code=status_code, detail={"code": code, "message": message, "details": self.details})


def unauthorized(code: str = "AUTH_INVALID_CREDENTIALS", message: str = "Invalid credentials") -> AppError:
    return AppError(code=code, message=message, status_code=status.HTTP_401_UNAUTHORIZED)


def forbidden(code: str = "PERMISSION_DENIED", message: str = "You do not have permission to perform this action") -> AppError:
    return AppError(code=code, message=message, status_code=status.HTTP_403_FORBIDDEN)


def not_found(code: str = "NOT_FOUND", message: str = "Resource not found") -> AppError:
    return AppError(code=code, message=message, status_code=status.HTTP_404_NOT_FOUND)


def conflict(code: str = "CONFLICT", message: str = "Resource conflict", details: dict[str, Any] | None = None) -> AppError:
    return AppError(code=code, message=message, status_code=status.HTTP_409_CONFLICT, details=details)


def unprocessable(code: str = "VALIDATION_ERROR", message: str = "Validation failed", details: dict[str, Any] | None = None) -> AppError:
    return AppError(code=code, message=message, status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, details=details)
