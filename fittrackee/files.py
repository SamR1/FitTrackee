import os
from typing import IO, TYPE_CHECKING, Dict, Union
from uuid import uuid4

import magic
from flask import current_app
from PIL import Image
from werkzeug.utils import secure_filename

from .exceptions import FileException, ImageMaxPixelsException

if TYPE_CHECKING:
    from werkzeug.datastructures import FileStorage

INVALID_FILE_ERROR_MESSAGE = "invalid file"

PICTURE_MAX_IMAGE_PIXELS = 1024 * 1024 * 2
MEDIA_MAX_IMAGE_PIXELS = 1024 * 1024 * 40


def display_readable_file_size(size_in_bytes: float | int) -> str:
    """
    Return readable file size from size in bytes
    """
    if size_in_bytes == 0:
        return "0 bytes"
    if size_in_bytes == 1:
        return "1 byte"
    for unit in [" bytes", "KB", "MB", "GB", "TB"]:
        if abs(size_in_bytes) < 1024.0:
            return f"{size_in_bytes:3.1f}{unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes} bytes"


def get_absolute_file_path(relative_path: str) -> str:
    return os.path.join(current_app.config["UPLOAD_FOLDER"], relative_path)


def get_file_extension(filename: str) -> str:
    return secure_filename(filename).rsplit(".", 1)[-1].lower()


def check_zip_archive(file_buffer: bytes) -> bool:
    # zip archive magic numbers
    return (
        len(file_buffer) > 3
        and file_buffer[0] == 0x50
        and file_buffer[1] == 0x4B
        and (
            file_buffer[3] == 0x4
            or file_buffer[3] == 0x6
            or file_buffer[3] == 0x8
        )
    )


def check_mime_type(
    extension: str,
    file: Union[IO[bytes], "FileStorage"],
    valid_content_types: Dict,
) -> None:
    buffer = file.read(2048)

    # python-magic can raise error when detecting mime type on .fit file
    if extension == "fit":
        file_type = magic.from_buffer(buffer)
        if not file_type.startswith("FIT Map data"):
            raise FileException(INVALID_FILE_ERROR_MESSAGE)
        file.seek(0)
        return

    try:
        mime_type = magic.from_buffer(buffer, mime=True)
    except Exception as e:
        raise FileException(INVALID_FILE_ERROR_MESSAGE) from e

    # gpx generated with OSMAnd are detected as plain text
    if (
        extension == "gpx"
        and mime_type == "text/plain"
        and magic.from_buffer(buffer).startswith(
            "OpenStreetMap XML data, ASCII text"
        )
    ):
        mime_type = "text/xml"

    # python-magic return default mime type ('application/octet-stream') for
    # archives, check magic numbers instead
    if extension in ["zip", "kmz"]:
        if not check_zip_archive(buffer):
            raise FileException(INVALID_FILE_ERROR_MESSAGE)

    # image files extensions and other extensions for workout files
    elif mime_type not in valid_content_types.get(extension, ""):
        raise FileException(INVALID_FILE_ERROR_MESSAGE)

    file.seek(0)


def check_file(file: "FileStorage", valid_content_types: Dict) -> str:
    if not file.filename:
        raise FileException("invalid file name")

    extension = get_file_extension(file.filename)
    if extension not in valid_content_types:
        raise FileException("file extension not allowed")

    check_mime_type(extension, file, valid_content_types)

    return extension


def generate_filename(extension: str) -> str:
    return f"{uuid4().hex}.{extension}"


def check_image_size(size: tuple[int, int], is_user_picture: bool) -> None:
    file_pixels = max(1, size[0]) * max(1, size[1])

    max_pixels = (
        PICTURE_MAX_IMAGE_PIXELS if is_user_picture else MEDIA_MAX_IMAGE_PIXELS
    )
    if file_pixels > max_pixels:
        raise ImageMaxPixelsException(
            file_pixels=file_pixels, max_pixels=max_pixels
        )


def get_image_without_exif(
    image: "Image.Image", is_user_picture: bool
) -> "Image.Image":
    check_image_size(image.size, is_user_picture)
    image.load()
    for key in (
        "exif",
        "exif_transpose_operations",
        "xmp",
        "comment",
        "photoshop",
    ):
        image.info.pop(key, None)
    if hasattr(image, "text"):
        image.text.clear()
    exif = image.getexif()
    if exif:
        exif.clear()
    return image


def get_image_from_file_storage_without_exif(
    file: "FileStorage", is_user_picture: bool
) -> "Image.Image":
    image = Image.open(file.stream)
    return get_image_without_exif(image, is_user_picture)
