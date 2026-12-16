class ServiceError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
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
