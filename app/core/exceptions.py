class ServiceError(Exception):
    def __init__(
        self,
        status_code: int,
        message: str,
        headers: dict[str, str] | None = None,
    ):
        self.status_code = status_code
        self.message = message
        self.headers = headers
        super().__init__(message)


class NotFoundError(ServiceError):
    def __init__(self, message: str):
        super().__init__(status_code=404, message=message)


class BadRequestError(ServiceError):
    def __init__(self, message: str):
        super().__init__(status_code=400, message=message)


class ConflictError(ServiceError):
    def __init__(self, message: str):
        super().__init__(status_code=409, message=message)


class UnauthorizedError(ServiceError):
    def __init__(self, message: str = "Необходима авторизация"):
        super().__init__(
            status_code=401,
            message=message,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenError(ServiceError):
    def __init__(self, message: str = "Недостаточно прав"):
        super().__init__(status_code=403, message=message)
