"""Domain exceptions shared across service and route layers."""

from __future__ import annotations


class AppError(Exception):
    """Base application error carrying an HTTP status code."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class ValidationError(AppError):
    """Raised when client input fails validation rules."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400)


class NotFoundError(AppError):
    """Raised when a requested entity does not exist."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=404)


class ConflictError(AppError):
    """Raised on uniqueness or referential integrity conflicts."""

    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=409)
