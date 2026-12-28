from typing import Optional


class GenericException(Exception):
    def __init__(
        self, status: str, message: str, e: Optional[Exception] = None
    ) -> None:
        super().__init__(message)
        self.status = status
        self.message = message
        self.e = e


class TaskException(Exception):
    pass


class EmailConfigException(Exception):
    pass


class FileException(Exception):
    pass


class ImageMaxPixelsException(Exception):
    def __init__(self, file_pixels: int, max_pixels: int) -> None:
        super().__init__("image max pixels limit exceeded")
        self.max_pixels = max_pixels
        self.file_pixels = file_pixels


class InvalidShortIdException(Exception):
    pass
