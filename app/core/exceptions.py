class BusinessException(Exception):
    def __init__(self, message: str, code: int = 4000) -> None:
        self.message = message
        self.code = code
        super().__init__(message)


class PermissionDenied(BusinessException):
    def __init__(self, message: str = "Permission denied") -> None:
        super().__init__(message=message, code=4030)


class ResourceNotFound(BusinessException):
    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message=message, code=4040)
