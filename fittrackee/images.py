import math
from typing import TYPE_CHECKING

from PIL import Image, ImageOps, UnidentifiedImageError

from .exceptions import FileException, ImageMaxPixelsException
from .files import INVALID_FILE_ERROR_MESSAGE

if TYPE_CHECKING:
    from werkzeug.datastructures import FileStorage

# User picture
PICTURE_MAX_IMAGE_PIXELS = 12 * 1024 * 1024
PICTURE_MAX_IMAGE_BYTES = 512 * 512 * 2 * 4

# Workout media
MEDIA_MAX_IMAGE_PIXELS = 16 * 1024 * 1024
MEDIA_MAX_IMAGE_BYTES = 1920 * 1920 * 2 * 4

INFO_KEYS_TO_STRIP = (
    "exif",
    "exif_transpose_operations",
    "xmp",
    "comment",
    "photoshop",
)

DECODE_ERRORS = (
    UnidentifiedImageError,
    Image.DecompressionBombError,
    OSError,
    EOFError,
)


def _bytes_per_pixel(image: Image.Image) -> int:
    if image.mode.startswith("I;16"):
        return 2
    if image.mode in ("I", "F"):
        return 4
    return max(1, len(image.getbands()))


def _get_limits(is_user_picture: bool) -> tuple[int, int]:
    if is_user_picture:
        return PICTURE_MAX_IMAGE_PIXELS, PICTURE_MAX_IMAGE_BYTES
    return MEDIA_MAX_IMAGE_PIXELS, MEDIA_MAX_IMAGE_BYTES


def check_image_size_and_resize_if_needed(
    image: Image.Image, is_user_picture: bool
) -> Image.Image:
    if image.width < 1 or image.height < 1:
        raise FileException(INVALID_FILE_ERROR_MESSAGE)

    max_pixels, max_bytes = _get_limits(is_user_picture)

    image_pixels = image.width * image.height
    if image_pixels > max_pixels:
        raise ImageMaxPixelsException(
            file_pixels=image_pixels, max_pixels=max_pixels
        )

    # animations are not kept
    image.seek(0)
    image = image.copy()

    # get actual size from 1st frame
    width, height = image.size
    pixels = width * height

    bpp = _bytes_per_pixel(image)
    if pixels * bpp <= max_bytes:
        return image

    # add margin for target pixels
    target_pixels = max(1, max_bytes // (2 * bpp))
    scale = min(1.0, math.sqrt(target_pixels / pixels))
    target = (
        max(1, math.floor(width * scale)),
        max(1, math.floor(height * scale)),
    )

    resample = (
        Image.Resampling.NEAREST
        if image.mode in ("1", "P", "I", "F") or image.mode.startswith("I;16")
        else Image.Resampling.LANCZOS
    )
    image.thumbnail(target, resample=resample, reducing_gap=2.0)
    return image


def get_image_without_exif(
    image: Image.Image, is_user_picture: bool
) -> Image.Image:
    image = check_image_size_and_resize_if_needed(image, is_user_picture)

    ImageOps.exif_transpose(image, in_place=True)

    for key in INFO_KEYS_TO_STRIP:
        image.info.pop(key, None)
    if hasattr(image, "text"):
        image.text.clear()
    exif = image.getexif()
    if exif:
        exif.clear()
    return image


def get_image_from_file_storage_without_exif(
    file: "FileStorage", is_user_picture: bool
) -> Image.Image:
    try:
        with Image.open(file.stream) as opened:
            return get_image_without_exif(opened, is_user_picture)
    except (FileException, ImageMaxPixelsException):
        raise
    except DECODE_ERRORS as e:
        raise FileException(INVALID_FILE_ERROR_MESSAGE) from e
