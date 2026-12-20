class AppError(Exception):
    """Base application error mapped to an HTTP response."""

    status_code: int = 500
    message: str = "Internal server error"

    def __init__(self, message: str | None = None, status_code: int | None = None) -> None:
        if message is not None:
            self.message = message
        if status_code is not None:
            self.status_code = status_code
        super().__init__(self.message)


class NotFoundError(AppError):
    status_code = 404
    message = "Resource not found"


class ValidationFailedError(AppError):
    status_code = 422
    message = "Validation failed"


class InsufficientDataError(AppError):
    status_code = 422
    message = "Not enough data available to complete this operation"


class StorageError(AppError):
    status_code = 500
    message = "Storage operation failed"


class UpstreamError(AppError):
    status_code = 502
    message = "Upstream service error"


class ExternalServiceUnavailableError(AppError):
    status_code = 503
    message = "Required external service is not configured"
