import os
from typing import TYPE_CHECKING, Tuple
from unittest.mock import patch

import pytest
from PIL import Image, ImageChops

from fittrackee.exceptions import ImageMaxPixelsException
from fittrackee.images import (
    get_image_from_file_storage_without_exif,
    get_image_without_exif,
)

from .mixins import ImageMixin

if TYPE_CHECKING:
    from flask import Flask


class TestGetImageWithoutExif(ImageMixin):
    def test_it_creates_new_image_without_exif_data(
        self, app: "Flask"
    ) -> None:
        image_file_name = "image_with_gps_exif.jpg"
        image = Image.open(
            os.path.join(app.root_path, "tests/files", image_file_name)
        )

        new_image = get_image_without_exif(image, is_user_picture=False)

        # exif data is removed
        assert dict(new_image.getexif()) == {}
        # new image is the same
        assert not ImageChops.difference(
            Image.open(
                os.path.join(app.root_path, f"tests/files/{image_file_name}")
            ),
            new_image,
        ).getbbox()

    @pytest.mark.parametrize(
        "input_is_user_picture,max_size_constant",
        [
            (True, "PICTURE_MAX_IMAGE_PIXELS"),
            (False, "MEDIA_MAX_IMAGE_PIXELS"),
        ],
    )
    def test_it_returns_error_when_file_exceeds_limit_depending_on_file_type(
        self, app: "Flask", input_is_user_picture: bool, max_size_constant: str
    ) -> None:
        image_file_name = "image_without_exif.png"
        image = Image.open(
            os.path.join(app.root_path, "tests/files", image_file_name)
        )
        max_image_pixels = 50

        with (
            patch(f"fittrackee.images.{max_size_constant}", max_image_pixels),
            pytest.raises(
                ImageMaxPixelsException,
                match="image max pixels limit exceeded",
            ),
        ):
            get_image_without_exif(
                image, is_user_picture=input_is_user_picture
            )

    @pytest.mark.parametrize(
        "input_max_image_bytes,expected_size",
        [
            (192, (8, 8)),  # unchanged
            (191, (5, 5)),  # resized
        ],
    )
    def test_it_resizes_media_image_if_needed(
        self,
        app: "Flask",
        input_max_image_bytes: int,
        expected_size: Tuple[int, int],
    ) -> None:
        """
        original file width and height: (8, 8)
        original file size: 8 px * 8 px = 64 px
        estimated total size: 3 bytes/px * 64 px = 192 px
        """
        image_file_name = "image_with_gps_exif.jpg"
        image = Image.open(
            os.path.join(app.root_path, "tests/files", image_file_name)
        )

        with (
            patch(
                "fittrackee.images.MEDIA_MAX_IMAGE_BYTES",
                input_max_image_bytes,
            ),
        ):
            updated_image = get_image_without_exif(
                image, is_user_picture=False
            )

        assert updated_image.size == expected_size

    @pytest.mark.parametrize(
        "input_max_image_bytes,expected_size",
        [
            (192, (8, 8)),  # unchanged
            (191, (5, 5)),  # resized
        ],
    )
    def test_it_resizes_user_picture_image_if_needed(
        self,
        app: "Flask",
        input_max_image_bytes: int,
        expected_size: Tuple[int, int],
    ) -> None:
        """
        original file width and height: (8, 8)
        original file size: 8 px * 8 px = 64 px
        estimated total size: 3 bytes/px * 64 px = 192 px
        """
        image_file_name = "image_without_exif.png"
        image = Image.open(
            os.path.join(app.root_path, "tests/files", image_file_name)
        )

        with (
            patch(
                "fittrackee.images.PICTURE_MAX_IMAGE_BYTES",
                input_max_image_bytes,
            ),
        ):
            updated_image = get_image_without_exif(image, is_user_picture=True)

        assert updated_image.size == expected_size


class TestGetImageFromFileStorageWithoutExif(ImageMixin):
    def test_it_creates_new_image_without_exif_data(
        self, app: "Flask"
    ) -> None:
        image = self.get_image_file_storage(app, "image_with_gps_exif.jpg")

        new_image = get_image_from_file_storage_without_exif(
            image, is_user_picture=False
        )

        # exif data is removed
        assert dict(new_image.getexif()) == {}
