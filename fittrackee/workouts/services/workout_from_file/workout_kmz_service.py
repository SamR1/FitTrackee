import zipfile
from typing import IO, TYPE_CHECKING, Dict, List, Tuple

from flask import current_app

from fittrackee.files import check_mime_type
from fittrackee.workouts.constants import WORKOUT_FILE_DETECTED_MIMETYPES

from ...exceptions import WorkoutFileException
from .workout_kml_service import WorkoutKmlService

if TYPE_CHECKING:
    import gpxpy.gpx

    from fittrackee.workouts.models import Sport
EXCEEDING_SIZE_ERROR = "doc.kml in kmz file exceeds size limit"


class WorkoutKmzService(WorkoutKmlService):
    file_type: str = "kmz"

    @classmethod
    def parse_file(
        cls,
        workout_file: IO[bytes],
        segments_creation_event: str,
        sport: "Sport",
    ) -> Tuple["gpxpy.gpx.GPX", List[Dict]]:
        """
        Only kmz files with Tracks are supported.
        Notes:
        - for now kmz with photos are not supported
        - segments_creation_event is not used (only for .fit files)

        Tested with files generated with OpenTracks.
        """

        # file is already open with Zipfile (in case of workout refresh)
        if not zipfile.is_zipfile(workout_file):
            workout_file.seek(0)
            return super().parse_file(
                workout_file, segments_creation_event, sport
            )

        with zipfile.ZipFile(workout_file, "r") as kmz_ref:
            docs = [
                info
                for info in kmz_ref.infolist()
                if info.filename == "doc.kml"
            ]
            if len(docs) != 1:
                raise WorkoutFileException(
                    "error", "error when parsing kmz file"
                )

            max_size = current_app.config["max_single_file_size"]
            doc = docs[0]
            if doc.file_size > max_size:
                raise WorkoutFileException("error", EXCEEDING_SIZE_ERROR)

            kml_content = kmz_ref.open("doc.kml")
            read_data = kml_content.read(max_size + 1)
            if len(read_data) > max_size:
                raise WorkoutFileException("error", EXCEEDING_SIZE_ERROR)

            kml_content.seek(0)
            check_mime_type(
                "kml", kml_content, WORKOUT_FILE_DETECTED_MIMETYPES
            )

        return super().parse_file(kml_content, segments_creation_event, sport)
