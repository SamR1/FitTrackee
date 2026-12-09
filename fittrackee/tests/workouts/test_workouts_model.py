import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List

import pytest
from flask import Flask
from geoalchemy2.shape import to_shape
from shapely import LineString, Point
from sqlalchemy.exc import IntegrityError

from fittrackee import db
from fittrackee.constants import (
    ElevationDataSource,
    ElevationProcessing,
    PaceSpeedDisplay,
)
from fittrackee.equipments.models import Equipment
from fittrackee.federation.exceptions import FederationDisabledException
from fittrackee.files import get_absolute_file_path
from fittrackee.tests.comments.mixins import CommentMixin
from fittrackee.tests.fixtures.fixtures_workouts import (
    update_workout,
)
from fittrackee.users.models import User, UserSportPreference
from fittrackee.utils import encode_uuid
from fittrackee.visibility_levels import VisibilityLevel
from fittrackee.workouts.exceptions import WorkoutForbiddenException
from fittrackee.workouts.models import (
    Record,
    Sport,
    Workout,
    WorkoutLike,
    WorkoutSegment,
)

from ..mixins import MediaMixin, ReportMixin, WorkoutMixin
from ..utils import random_string
from .utils import add_follower


@pytest.mark.disable_autouse_update_records_patch
class WorkoutModelTestCase(WorkoutMixin, ReportMixin, MediaMixin):
    @staticmethod
    def assert_private_data_are_not_returned(serialized_workout: Dict) -> None:
        assert "elevation_data_source" not in serialized_workout
        assert "stats_from_file" not in serialized_workout
        assert "suspended_at" not in serialized_workout
        assert "elevation_processing" not in serialized_workout

        assert serialized_workout["next_workout"] is None
        assert serialized_workout["previous_workout"] is None
        assert serialized_workout["notes"] is None
        assert serialized_workout["original_file"] is None


class TestWorkoutModelForOwner(WorkoutModelTestCase):
    def test_sport_label_and_date_are_in_string_value(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.title = "Test"
        db.session.commit()
        assert (
            f"<Workout '{sport_1_cycling.label}' - 2018-01-01 00:00:00+00:00>"
        ) == str(workout_cycling_user_1)

    def test_short_id_returns_encoded_workout_uuid(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        assert workout_cycling_user_1.short_id == encode_uuid(
            workout_cycling_user_1.uuid
        )

    def test_suspension_action_is_none_when_no_suspension(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        assert workout_cycling_user_1.suspension_action is None

    def test_suspension_action_is_last_suspension_action_when_comment_is_suspended(  # noqa
        self,
        app: Flask,
        user_1_admin: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
    ) -> None:
        expected_report_action = self.create_report_workout_action(
            user_1_admin, user_2, workout_cycling_user_2
        )
        workout_cycling_user_2.suspended_at = datetime.now(timezone.utc)

        assert (
            workout_cycling_user_2.suspension_action == expected_report_action
        )

    def test_suspension_action_is_none_when_comment_is_unsuspended(
        self,
        app: Flask,
        user_1_admin: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
    ) -> None:
        self.create_report_workout_action(
            user_1_admin, user_2, workout_cycling_user_2
        )
        workout_cycling_user_2.suspended_at = None

        assert workout_cycling_user_2.suspension_action is None

    def test_it_serializes_workout_without_file(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout = workout_cycling_user_1

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": None,
            "description": None,
            "distance": workout.distance,
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout.max_speed,
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": False,
            "with_file": False,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_without_file_and_with_ascent_and_descent(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout = workout_cycling_user_1
        workout.ascent = 0
        workout.descent = 10
        workout.calories = 150

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": workout.ascent,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": workout.calories,
            "creation_date": workout.creation_date,
            "descent": workout.descent,
            "description": None,
            "distance": workout.distance,
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout.max_speed,
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": None,
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": False,
            "with_file": False,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_cycling_and_geometry(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: Workout,
    ) -> None:
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1_with_coordinates
        )
        workout.original_file = "file.tcx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]
        workout.weather_start = {
            "icon": "partly-cloudy-day",
            "temperature": 18.9,
            "humidity": 0.47,
            "wind": 2.9166666666666665,
            "windBearing": 17.0,
        }
        workout.weather_end = {
            "icon": "partly-cloudy-day",
            "temperature": 19.1,
            "humidity": 0.48,
            "wind": 2.50,
            "windBearing": 14.0,
        }

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": float(workout.ascent),  # type: ignore[arg-type]
            "ave_cadence": workout.ave_cadence,
            "ave_hr": workout.ave_hr,
            "ave_pace": None,
            "ave_power": workout.ave_power,
            "ave_speed": float(workout.ave_speed),  # type: ignore[arg-type]
            "best_pace": None,
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": float(workout.descent),  # type: ignore[arg-type]
            "description": None,
            "distance": float(workout.distance),  # type: ignore[arg-type]
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": float(workout.max_alt),  # type: ignore[arg-type]
            "max_cadence": workout.max_cadence,
            "max_hr": workout.max_hr,
            "max_power": workout.max_power,
            "max_speed": float(workout.max_speed),  # type: ignore[arg-type]
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": float(workout.min_alt),  # type: ignore[arg-type]
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "tcx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": workout.weather_end,
            "weather_start": workout.weather_start,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": True,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_outdoor_tennis(
        self,
        app: Flask,
        user_1: User,
        workout_outdoor_tennis_user_1_with_elevation_data: Workout,
    ) -> None:
        # it does not return elevation data
        workout = workout_outdoor_tennis_user_1_with_elevation_data
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": workout.ave_hr,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": float(workout.ave_speed),  # type: ignore
            "best_pace": None,
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": None,
            "description": None,
            "distance": float(workout.distance),  # type: ignore
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": workout.max_hr,
            "max_power": None,
            "max_speed": float(workout.max_speed),  # type: ignore
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": None,
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "gpx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["HA", "AP", "BP"]
            ],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_running(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
    ) -> None:
        workout = self.update_workout_with_file_data(workout_running_user_1)
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": workout.ascent,
            "ave_cadence": workout.ave_cadence * 2,
            "ave_hr": workout.ave_hr,
            "ave_pace": str(workout.ave_pace),
            "ave_power": None,
            "ave_speed": None,
            "best_pace": str(workout.best_pace),
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": workout.descent,
            "description": None,
            "distance": workout.distance,
            "duration": str(workout.duration),
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": workout.max_alt,
            "max_cadence": workout.max_cadence * 2,
            "max_hr": workout.max_hr,
            "max_power": None,
            "max_speed": None,
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": workout.min_alt,
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "gpx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AS", "MS"]
            ],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_running_when_pace_speed_display_is_pace(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
        user_1_sport_2_preference: UserSportPreference,
    ) -> None:
        user_1_sport_2_preference.pace_speed_display = PaceSpeedDisplay.PACE
        workout = self.update_workout_with_file_data(workout_running_user_1)
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout["ave_pace"] == str(workout.ave_pace)
        assert serialized_workout["best_pace"] == str(workout.best_pace)
        assert serialized_workout["ave_speed"] is None
        assert serialized_workout["max_speed"] is None
        assert {
            record["record_type"] for record in serialized_workout["records"]
        } == {"AP", "BP", "FD", "HA", "LD"}

    def test_it_serializes_workout_with_file_for_running_when_pace_speed_display_is_speed(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
        user_1_sport_2_preference: UserSportPreference,
    ) -> None:
        user_1_sport_2_preference.pace_speed_display = PaceSpeedDisplay.SPEED
        workout = self.update_workout_with_file_data(workout_running_user_1)
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout["ave_pace"] is None
        assert serialized_workout["best_pace"] is None
        assert serialized_workout["ave_speed"] == float(workout.ave_speed)  # type: ignore [arg-type]
        assert serialized_workout["max_speed"] == float(workout.max_speed)  # type: ignore [arg-type]
        assert {
            record["record_type"] for record in serialized_workout["records"]
        } == {"AS", "FD", "HA", "LD", "MS"}

    def test_it_serializes_workout_with_file_for_running_when_pace_speed_display_is_pace_and_speed(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
        user_1_sport_2_preference: UserSportPreference,
    ) -> None:
        user_1_sport_2_preference.pace_speed_display = (
            PaceSpeedDisplay.PACE_AND_SPEED
        )
        workout = self.update_workout_with_file_data(workout_running_user_1)
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout["ave_pace"] == str(workout.ave_pace)
        assert serialized_workout["best_pace"] == str(workout.best_pace)
        assert serialized_workout["ave_speed"] == float(workout.ave_speed)  # type: ignore [arg-type]
        assert serialized_workout["max_speed"] == float(workout.max_speed)  # type: ignore [arg-type]
        assert {
            record["record_type"] for record in serialized_workout["records"]
        } == {"AP", "AS", "BP", "FD", "HA", "LD", "MS"}

    def test_it_serializes_workout_with_speed_when_pace_is_not_calculated(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
    ) -> None:
        # for workout created before v1.1.0 and not yet refreshed
        workout = self.update_workout_with_file_data(workout_running_user_1)
        workout.original_file = "file.gpx"
        workout.ave_pace = None
        workout.best_pace = None

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": workout.ascent,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": float(workout.ave_speed),  # type: ignore [arg-type]
            "best_pace": None,
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": workout.descent,
            "description": None,
            "distance": workout.distance,
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": workout.max_alt,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": float(workout.max_speed),  # type: ignore [arg-type]
            "min_alt": workout.min_alt,
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "gpx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [record.serialize() for record in workout.records],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_paragliding(
        self,
        app: Flask,
        user_1: User,
        workout_paragliding_user_1: Workout,
    ) -> None:
        workout = self.update_workout_with_file_data(
            workout_paragliding_user_1
        )
        workout.original_file = "file.gpx"
        workout.original_file = "file.gpx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": workout.ascent,
            "ave_cadence": None,
            "ave_hr": workout.ave_hr,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": float(workout.ave_speed),  # type: ignore [arg-type]
            "best_pace": None,
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": workout.descent,
            "description": None,
            "distance": workout.distance,
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": workout.max_alt,
            "max_cadence": None,
            "max_hr": workout.max_hr,
            "max_power": None,
            "max_speed": float(workout.max_speed),  # type: ignore [arg-type]
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": workout.min_alt,
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "gpx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    def test_it_serializes_workout_with_file_for_virtual_cycling(
        self,
        app: Flask,
        user_1: User,
        workout_virtual_cycling_user_1: Workout,
        workout_virtual_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout = self.update_workout_with_file_data(
            workout_virtual_cycling_user_1
        )
        workout.original_file = "file.tcx"
        workout.ave_cadence = 55
        workout.ave_hr = 90
        workout.ave_power = 125
        workout.max_cadence = 62
        workout.max_hr = 110
        workout.max_power = 250
        workout.ave_pace = timedelta(minutes=(60 / float(workout.ave_speed)))  # type: ignore [arg-type]
        workout.best_pace = timedelta(minutes=(60 / float(workout.max_speed)))  # type: ignore [arg-type]
        workout.weather_start = {
            "icon": "partly-cloudy-day",
            "temperature": 18.9,
            "humidity": 0.47,
            "wind": 2.9166666666666665,
            "windBearing": 17.0,
        }
        workout.weather_end = {
            "icon": "partly-cloudy-day",
            "temperature": 19.1,
            "humidity": 0.48,
            "wind": 2.50,
            "windBearing": 14.0,
        }

        serialized_workout = workout.serialize(user=user_1, light=False)

        assert serialized_workout == {
            "analysis_visibility": workout.analysis_visibility.value,
            "ascent": float(workout.ascent),  # type: ignore[arg-type]
            "ave_cadence": workout.ave_cadence,
            "ave_hr": workout.ave_hr,
            "ave_pace": None,
            "ave_power": workout.ave_power,
            "ave_speed": float(workout.ave_speed),  # type: ignore[arg-type]
            "best_pace": None,
            "bounds": workout.bounds,
            "calories": None,
            "creation_date": workout.creation_date,
            "descent": float(workout.descent),  # type: ignore[arg-type]
            "description": None,
            "distance": float(workout.distance),  # type: ignore[arg-type]
            "duration": str(workout.duration),
            "elevation_data_source": workout.elevation_data_source,
            "elevation_processing": workout.elevation_processing,
            "equipments": [],
            "id": workout.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout.map_visibility.value,
            "max_alt": float(workout.max_alt),  # type: ignore[arg-type]
            "max_cadence": workout.max_cadence,
            "max_hr": workout.max_hr,
            "max_power": workout.max_power,
            "max_speed": float(workout.max_speed),  # type: ignore[arg-type]
            "media_attachments": [],
            "media_visibility": workout.media_visibility.value,
            "min_alt": float(workout.min_alt),  # type: ignore[arg-type]
            "modification_date": workout.modification_date,
            "moving": str(workout.moving),
            "next_workout": None,
            "notes": None,
            "original_file": "tcx",
            "pauses": str(workout.pauses),
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [
                {
                    **segment.serialize(user=user_1, can_see_heart_rate=True),
                    "segment_number": number,
                }
                for number, segment in enumerate(workout.segments, start=1)
            ],
            "multi_sports_stats": {},
            "source": workout.source,
            "sport_id": workout.sport_id,
            "stats_from_file": False,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": True,
            "with_file": True,
            "with_geometry": False,
            "workout_date": workout.workout_date,
            "workout_visibility": workout.workout_visibility.value,
        }

    @pytest.mark.parametrize(
        "input_map_visibility,input_analysis_visibility,"
        "expected_map_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PRIVATE,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PRIVATE,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PRIVATE,
            ),
            (
                VisibilityLevel.PUBLIC,
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PRIVATE,
            ),
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PRIVATE,
            ),
        ],
    )
    def test_workout_visibility_overrides_map_visibility_when_stricter(
        self,
        input_map_visibility: VisibilityLevel,
        input_analysis_visibility: VisibilityLevel,
        expected_map_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout_cycling_user_1.map_visibility = input_map_visibility

        assert (
            workout_cycling_user_1.calculated_map_visibility
            == expected_map_visibility
        )
        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert (
            serialized_workout["map_visibility"]
            == expected_map_visibility.value
        )

    @pytest.mark.parametrize(
        "input_workout_visibility",
        [
            VisibilityLevel.PRIVATE,
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PUBLIC,
        ],
    )
    def test_it_serializes_suspended_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        workout_cycling_user_1: Workout,
        input_workout_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)
        expected_report_action = self.create_report_workout_action(
            user_2_admin, user_1, workout_cycling_user_1
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": workout_cycling_user_1.creation_date,
            "descent": None,
            "description": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": workout_cycling_user_1.media_visibility.value,
            "min_alt": None,
            "elevation_data_source": (
                workout_cycling_user_1.elevation_data_source
            ),
            "elevation_processing": (
                workout_cycling_user_1.elevation_processing
            ),
            "modification_date": workout_cycling_user_1.modification_date,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "stats_from_file": False,
            "suspended": True,
            "suspended_at": workout_cycling_user_1.suspended_at,
            "suspension": expected_report_action.serialize(user_1, full=False),
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": False,
            "with_file": False,
            "with_geometry": False,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
        }

    def test_it_serializes_minimal_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": workout_cycling_user_1.media_visibility.value,
            "min_alt": None,
            "modification_date": workout_cycling_user_1.modification_date,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }

    def test_it_serializes_minimal_workout_with_gpx(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1 = self.update_workout_with_file_data(
            workout_cycling_user_1_with_coordinates
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": float(workout_cycling_user_1.ascent),  # type: ignore[arg-type]
            "ave_cadence": workout_cycling_user_1.ave_cadence,
            "ave_hr": workout_cycling_user_1.ave_hr,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": float(workout_cycling_user_1.ave_speed),  # type: ignore[arg-type]
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": float(workout_cycling_user_1.descent),  # type: ignore[arg-type]
            "distance": float(workout_cycling_user_1.distance),  # type: ignore[arg-type]
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": float(workout_cycling_user_1.max_alt),  # type: ignore[arg-type]
            "max_cadence": workout_cycling_user_1.max_cadence,
            "max_hr": workout_cycling_user_1.max_hr,
            "max_power": None,
            "max_speed": float(workout_cycling_user_1.max_speed),  # type: ignore[arg-type]
            "media_attachments": [],
            "media_visibility": workout_cycling_user_1.media_visibility.value,
            "min_alt": float(workout_cycling_user_1.min_alt),  # type: ignore[arg-type]
            "modification_date": None,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": True,
            "with_file": True,
        }

    def test_it_serializes_minimal_suspended_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)
        self.create_report_workout_action(
            user_2_admin, user_1, workout_cycling_user_1
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": workout_cycling_user_1.media_visibility.value,
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": True,
            "suspended_at": workout_cycling_user_1.suspended_at,
            "suspension": workout_cycling_user_1.suspension_action.serialize(  # type: ignore
                current_user=user_1, full=False
            ),
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }

    def test_it_returns_previous_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_running_user_1: Workout,
    ) -> None:
        serialized_workout = workout_running_user_1.serialize(
            user=user_1, light=False
        )

        assert (
            serialized_workout["previous_workout"]
            == workout_cycling_user_1.short_id
        )

    def test_it_returns_next_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_running_user_1: Workout,
    ) -> None:
        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert (
            serialized_workout["next_workout"]
            == workout_running_user_1.short_id
        )

    @pytest.mark.parametrize(
        "input_args",
        [
            {"light": False},
            {"light": False, "with_equipments": True},
            {"light": False, "with_equipments": False},
            {"light": True, "with_equipments": True},
        ],
    )
    def test_it_returns_equipments(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
        input_args: Dict,
    ) -> None:
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, **input_args
        )

        assert serialized_workout["equipments"] == [
            equipment_bike_user_1.serialize(current_user=user_1)
        ]

    @pytest.mark.parametrize("input_args", [{}, {"light": True}])
    def test_serializer_does_not_return_equipments(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
        input_args: Dict,
    ) -> None:
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, **input_args
        )

        assert serialized_workout["equipments"] == []

    def test_it_raises_exception_when_workout_is_deleted_before_removing_equipment(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
    ) -> None:
        workout_cycling_user_1.equipments = [equipment_bike_user_1]
        db.session.commit()

        db.session.delete(workout_cycling_user_1)
        with pytest.raises(
            Exception, match="equipments exists, remove them first"
        ):
            db.session.commit()

        equipment_bike_user_1.total_workouts = 1

    def test_it_deletes_workout_without_file(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        db.session.delete(workout_cycling_user_1)

        assert Workout.query.count() == 0

    @pytest.mark.parametrize(
        "input_description, input_extensions",
        [
            ("workout created from 1.1.0", ["kml", "png"]),
            (
                "workout created before 1.1.0 (with generated gpx)",
                ["gpx", "kml", "png"],
            ),
        ],
    )
    def test_it_deletes_workout_with_files(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        input_description: str,
        input_extensions: List[str],
    ) -> None:
        files_paths = {}
        for extension in input_extensions:
            relative_path = os.path.join(
                "workouts", str(user_1.id), f"file.{extension}"
            )
            file_path = get_absolute_file_path(relative_path)
            files_paths[extension] = file_path
            workout_file = Path(file_path)
            workout_file.parent.mkdir(exist_ok=True, parents=True)
            workout_file.write_text("some text")
            if extension in "kml":
                workout_cycling_user_1.original_file = relative_path
            else:
                workout_cycling_user_1.map = relative_path

        db.session.delete(workout_cycling_user_1)

        assert Workout.query.count() == 0
        for extension in input_extensions:
            assert os.path.exists(files_paths[extension]) is False

    def test_it_updates_equipments_totals(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_running_user_1: Workout,
        equipment_bike_user_1: Equipment,
        equipment_shoes_user_1: Equipment,
    ) -> None:
        workout_running_user_1.equipments = [equipment_shoes_user_1]
        db.session.commit()

        assert equipment_bike_user_1.total_distance == 0.0
        assert equipment_bike_user_1.total_duration == timedelta()
        assert equipment_bike_user_1.total_moving == timedelta()
        assert equipment_bike_user_1.total_workouts == 0
        assert (
            equipment_shoes_user_1.total_distance
            == workout_running_user_1.distance
        )
        assert (
            equipment_shoes_user_1.total_duration
            == workout_running_user_1.duration
        )
        assert (
            equipment_shoes_user_1.total_moving
            == workout_running_user_1.moving
        )
        assert equipment_shoes_user_1.total_workouts == 1

        all_equipments = [equipment_bike_user_1, equipment_shoes_user_1]
        workout_cycling_user_1.equipments = all_equipments
        db.session.commit()

        assert (
            equipment_bike_user_1.total_distance
            == workout_cycling_user_1.distance
        )
        assert (
            equipment_bike_user_1.total_duration
            == workout_cycling_user_1.duration
        )
        assert (
            equipment_bike_user_1.total_moving == workout_cycling_user_1.moving
        )
        assert equipment_bike_user_1.total_workouts == 1
        assert equipment_shoes_user_1.total_distance == (
            workout_running_user_1.distance + workout_cycling_user_1.distance
        )
        assert equipment_shoes_user_1.total_duration == (
            workout_running_user_1.duration + workout_cycling_user_1.duration
        )
        assert equipment_shoes_user_1.total_moving == (
            workout_running_user_1.moving + workout_cycling_user_1.moving
        )
        assert equipment_shoes_user_1.total_workouts == 2

        workout_running_user_1.equipments = []
        db.session.commit()

        for equipment in all_equipments:
            assert equipment.total_distance == workout_cycling_user_1.distance
            assert equipment.total_duration == workout_cycling_user_1.duration
            assert equipment.total_moving == workout_cycling_user_1.moving
            assert equipment.total_workouts == 1

        workout_cycling_user_1.equipments = []
        db.session.commit()

        for equipment in all_equipments:
            assert equipment.total_distance == 0.0
            assert equipment.total_duration == timedelta()
            assert equipment.total_moving == timedelta()
            assert equipment.total_workouts == 0

    def test_it_updates_equipments_totals_for_triathlon(
        self,
        app: Flask,
        user_1: User,
        equipment_bike_user_1: Equipment,
        equipment_shoes_user_1: Equipment,
        workout_cycling_user_1: Workout,
        workout_triathlon_user_1_with_coordinates: Workout,
        workout_triathlon_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_triathlon_user_1_segment_1_with_coordinates: WorkoutSegment,
    ) -> None:
        workout_triathlon_user_1_with_coordinates.equipments = [
            equipment_shoes_user_1,
            equipment_bike_user_1,
        ]
        db.session.commit()

        assert (
            equipment_bike_user_1.total_distance
            == workout_triathlon_user_1_segment_1_with_coordinates.distance
        )
        assert (
            equipment_bike_user_1.total_duration
            == workout_triathlon_user_1_segment_1_with_coordinates.duration
        )
        assert (
            equipment_bike_user_1.total_moving
            == workout_triathlon_user_1_segment_1_with_coordinates.moving
        )
        assert equipment_bike_user_1.total_workouts == 1

        assert equipment_shoes_user_1.total_distance == (
            workout_triathlon_user_1_segment_0_with_coordinates.distance  # type: ignore
            + workout_triathlon_user_1_segment_1_with_coordinates.distance
        )
        assert equipment_shoes_user_1.total_duration == (
            workout_triathlon_user_1_segment_0_with_coordinates.duration
            + workout_triathlon_user_1_segment_1_with_coordinates.duration
        )
        assert equipment_shoes_user_1.total_moving == (
            workout_triathlon_user_1_segment_0_with_coordinates.moving  # type: ignore
            + workout_triathlon_user_1_segment_1_with_coordinates.moving
        )
        assert equipment_shoes_user_1.total_workouts == 1

        workout_cycling_user_1.equipments = [equipment_bike_user_1]
        db.session.commit()

        assert equipment_bike_user_1.total_distance == (
            workout_triathlon_user_1_segment_1_with_coordinates.distance  # type: ignore
            + workout_cycling_user_1.distance
        )
        assert equipment_bike_user_1.total_duration == (
            workout_triathlon_user_1_segment_1_with_coordinates.duration
            + workout_cycling_user_1.duration
        )
        assert equipment_bike_user_1.total_moving == (
            workout_triathlon_user_1_segment_1_with_coordinates.moving  # type: ignore
            + workout_cycling_user_1.moving
        )
        assert equipment_bike_user_1.total_workouts == 2
        assert equipment_shoes_user_1.total_workouts == 1  # unchanged

        workout_triathlon_user_1_with_coordinates.equipments = []
        db.session.commit()

        assert (
            equipment_bike_user_1.total_distance
            == workout_cycling_user_1.distance
        )
        assert (
            equipment_bike_user_1.total_duration
            == workout_cycling_user_1.duration
        )
        assert (
            equipment_bike_user_1.total_moving == workout_cycling_user_1.moving
        )
        assert equipment_bike_user_1.total_workouts == 1

        assert equipment_shoes_user_1.total_distance == 0.0
        assert equipment_shoes_user_1.total_duration == timedelta()
        assert equipment_shoes_user_1.total_moving == timedelta()
        assert equipment_shoes_user_1.total_workouts == 0

        workout_cycling_user_1.equipments = []
        db.session.commit()

        assert equipment_bike_user_1.total_distance == 0.0
        assert equipment_bike_user_1.total_duration == timedelta()
        assert equipment_bike_user_1.total_moving == timedelta()
        assert equipment_bike_user_1.total_workouts == 0

    def test_it_returns_likes_count(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        for user in [user_2, user_3]:
            like = WorkoutLike(
                user_id=user.id, workout_id=workout_cycling_user_1.id
            )
            db.session.add(like)
        db.session.commit()

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout["likes_count"] == 2

    def test_it_returns_if_workout_is_not_liked_by_user(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        like = WorkoutLike(
            user_id=user_2.id, workout_id=workout_cycling_user_1.id
        )
        db.session.add(like)
        db.session.commit()

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout["liked"] is False

    def test_it_returns_if_workout_is_liked_by_user(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_running_user_1: Workout,
    ) -> None:
        like = WorkoutLike(
            user_id=user_1.id, workout_id=workout_cycling_user_1.id
        )
        db.session.add(like)
        db.session.commit()

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout["liked"] is True

    def test_it_returns_elevation_data_source_when_sport_without_elevation(
        self,
        app: Flask,
        user_1: User,
        workout_outdoor_tennis_user_1: Workout,
    ) -> None:
        workout_outdoor_tennis_user_1.elevation_data_source = (
            ElevationDataSource.OPEN_ELEVATION
        )

        serialized_workout = workout_outdoor_tennis_user_1.serialize(
            user=user_1, light=False
        )

        assert (
            serialized_workout["elevation_data_source"]
            == ElevationDataSource.FILE
        )

    def test_it_returns_elevation_gain_calculation_when_sport_without_elevation(  # noqa
        self,
        app: Flask,
        user_1: User,
        workout_outdoor_tennis_user_1: Workout,
    ) -> None:
        workout_outdoor_tennis_user_1.elevation_processing = (
            ElevationProcessing.FLAT_WINDOW
        )

        serialized_workout = workout_outdoor_tennis_user_1.serialize(
            user=user_1, light=False
        )

        assert (
            serialized_workout["elevation_processing"]
            == ElevationProcessing.NONE
        )

    @pytest.mark.parametrize(
        "input_args", [{}, {"with_media_attachments": True}]
    )
    def test_it_returns_media_attachments_when_light_is_true(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        input_args: Dict,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.media_visibility = VisibilityLevel.PUBLIC
        media = self.create_media(user_1, workout_id=workout_cycling_user_1.id)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=True, **input_args
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=True)
        ]

    def test_it_does_not_return_media_attachments_when_light_is_true_and_with_media_attachments_is_false(  # noqa
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.media_visibility = VisibilityLevel.PUBLIC
        self.create_media(user_1, workout_id=workout_cycling_user_1.id)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1,
            light=True,
            with_media_attachments=False,
        )

        assert serialized_workout["media_attachments"] == []

    @pytest.mark.parametrize(
        "input_media_visibility",
        [
            VisibilityLevel.PRIVATE,
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PUBLIC,
        ],
    )
    def test_it_returns_media_attachments_regardless_map_and_media_visibilities(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        input_media_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = VisibilityLevel.PRIVATE
        workout_cycling_user_1.media_visibility = input_media_visibility
        media_user_1_1 = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )
        media_user_1_2 = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )
        self.create_media(user_2)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media_user_1_1.serialize(can_see_map_data=True),
            media_user_1_2.serialize(can_see_map_data=True),
        ]

    def test_it_returns_stats_from_file_when_true(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_stats_from_file = True

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_1, light=False
        )

        assert serialized_workout["stats_from_file"] is True

    def test_it_returns_segments_stats_for_multi_activities_sport(
        self,
        app: "Flask",
        sport_1_cycling: "Sport",
        sport_9_open_water_swimming: "Sport",
        user_1: "User",
        workout_triathlon_user_1_with_coordinates: "Workout",
        workout_triathlon_user_1_segment_0_with_coordinates: "WorkoutSegment",
        workout_triathlon_user_1_segment_1_with_coordinates: "WorkoutSegment",
    ) -> None:
        serialized_workout = (
            workout_triathlon_user_1_with_coordinates.serialize(
                user=user_1, light=False
            )
        )

        assert serialized_workout["multi_sports_stats"] == {
            sport_1_cycling.id: {
                "duration": "0:02:25",
                "pauses": "0:00:00",
                "moving": "0:02:25",
                "distance": 0.186,
                "min_alt": None,
                "max_alt": None,
                "descent": 0,
                "ascent": 0,
                "max_speed": 4.62,
                "ave_speed": 4.62,
                "ave_cadence": None,
                "max_cadence": None,
                "ave_hr": None,
                "max_hr": None,
                "ave_power": None,
                "max_power": None,
                "ave_pace": None,
                "best_pace": None,
                "calories": 0,
                "sport_id": sport_1_cycling.id,
            },
            sport_9_open_water_swimming.id: {
                "duration": "0:01:30",
                "pauses": "0:00:00",
                "moving": "0:01:30",
                "distance": 0.113,
                "min_alt": None,
                "max_alt": None,
                "descent": 0,
                "ascent": 0,
                "max_speed": 5.25,
                "ave_speed": 4.34,
                "ave_cadence": None,
                "max_cadence": None,
                "ave_hr": None,
                "max_hr": None,
                "ave_power": None,
                "max_power": None,
                "ave_pace": None,
                "best_pace": None,
                "calories": 0,
                "sport_id": sport_9_open_water_swimming.id,
            },
        }

    def test_it_returns_multi_sports_stats_as_empty_dict_when_no_sport_data(
        self,
        app: "Flask",
        sport_1_cycling: "Sport",
        sport_9_open_water_swimming: "Sport",
        user_1: "User",
        workout_triathlon_user_1_with_coordinates: "Workout",
        workout_triathlon_user_1_segment_0_with_coordinates: "WorkoutSegment",
        workout_triathlon_user_1_segment_1_with_coordinates: "WorkoutSegment",
    ) -> None:
        """
        In case, the workout is not created from a .fit file (no sport
        associated with segments)
        """
        workout_triathlon_user_1_segment_0_with_coordinates.sport_id = None
        workout_triathlon_user_1_segment_1_with_coordinates.sport_id = None
        db.session.commit()

        serialized_workout = (
            workout_triathlon_user_1_with_coordinates.serialize(
                user=user_1, light=False
            )
        )

        assert serialized_workout["multi_sports_stats"] == {}

    def test_it_gets_workout_ap_id(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        assert workout_cycling_user_1.get_ap_id() == (
            f"{user_1.actor.activitypub_id}/"
            f"workouts/{workout_cycling_user_1.short_id}"
        )

    def test_it_gets_workout_remote_url(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        assert workout_cycling_user_1.get_remote_url() == (
            f"https://{user_1.actor.domain.name}/"
            f"workouts/{workout_cycling_user_1.short_id}"
        )


class TestWorkoutModelAsFollower(CommentMixin, WorkoutModelTestCase):
    def test_it_raises_exception_when_workout_visibility_is_private(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PRIVATE
        add_follower(user_1, user_2)

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize(user=user_2, light=False)

    def test_serializer_does_not_private_data(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_running_user_1: Workout,
        workout_cycling_user_1: Workout,
        workout_outdoor_tennis_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.notes = random_string()
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        add_follower(user_1, user_2)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        self.assert_private_data_are_not_returned(serialized_workout)

    @pytest.mark.parametrize(
        "input_analysis_visibility,input_workout_visibility",
        [
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_returns_analysis_related_data(
        self,
        input_analysis_visibility: VisibilityLevel,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(user=user_2),
                "segment_number": 1,
            }
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert serialized_workout["with_geometry"] is False
        assert (
            serialized_workout["workout_visibility"]
            == input_workout_visibility
        )

    @pytest.mark.parametrize(
        "input_analysis_visibility,input_workout_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_analysis_related_data(
        self,
        input_analysis_visibility: VisibilityLevel,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] is None
        assert serialized_workout["min_alt"] is None
        assert serialized_workout["segments"] == []
        assert serialized_workout["with_analysis"] is False
        assert serialized_workout["with_file"] is False
        assert serialized_workout["with_geometry"] is False
        assert (
            serialized_workout["workout_visibility"]
            == input_workout_visibility
        )

    @pytest.mark.parametrize(
        "input_map_visibility,input_analysis_visibility",
        [
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.PUBLIC,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_returns_map_related_data(
        self,
        input_map_visibility: VisibilityLevel,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout_cycling_user_1.map_visibility = input_map_visibility
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == workout.bounds
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] == workout.map
        assert serialized_workout["map_visibility"] == input_map_visibility
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(user=user_2),
                "segment_number": 1,
            }
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is True
        assert serialized_workout["with_geometry"] is False
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_map_visibility,expected_with_file_geometry",
        [
            (VisibilityLevel.FOLLOWERS, True),
            (VisibilityLevel.PRIVATE, False),
        ],
    )
    def test_it_returns_visibility_when_file_has_geometry(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_map_visibility: VisibilityLevel,
        expected_with_file_geometry: bool,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        workout_cycling_user_1_with_coordinates.map_visibility = (
            input_map_visibility
        )
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1_with_coordinates, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] == expected_with_file_geometry
        assert (
            serialized_workout["with_geometry"] == expected_with_file_geometry
        )

    @pytest.mark.parametrize(
        "input_map_visibility,input_analysis_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.FOLLOWERS,
            ),
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_map_related_data(
        self,
        input_map_visibility: VisibilityLevel,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout_cycling_user_1.map_visibility = input_map_visibility
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == input_map_visibility
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {**workout_cycling_user_1_segment.serialize(), "segment_number": 1}
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert serialized_workout["with_geometry"] is False
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_hr_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PUBLIC],
    )
    def test_serializer_returns_hr_related_data(
        self,
        input_hr_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.hr_visibility = input_hr_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["ave_hr"] == workout_cycling_user_1.ave_hr
        assert serialized_workout["max_hr"] == workout_cycling_user_1.max_hr
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    user=user_2, can_see_heart_rate=True
                ),
                "segment_number": 1,
            }
        ]

    def test_serializer_does_not_return_hr_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.hr_visibility = VisibilityLevel.PRIVATE
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["ave_hr"] is None
        assert serialized_workout["max_hr"] is None
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    user=user_2, can_see_heart_rate=False
                ),
                "segment_number": 1,
            }
        ]

    @pytest.mark.parametrize(
        "input_calories_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PUBLIC],
    )
    def test_serializer_returns_calories_related_data(
        self,
        input_calories_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.calories_visibility = input_calories_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.calories = 150
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["calories"] == workout_cycling_user_1.calories
        )

    def test_serializer_does_not_return_calories_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.calories_visibility = VisibilityLevel.PRIVATE
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.calories = 150
        add_follower(user_1, user_2)
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["calories"] is None

    @pytest.mark.parametrize(
        "input_workout_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PUBLIC],
    )
    @pytest.mark.parametrize("input_for_report", [True, False])
    def test_it_raises_exception_when_workout_is_suspended(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        user_3: User,
        workout_cycling_user_1: Workout,
        input_workout_visibility: VisibilityLevel,
        input_for_report: bool,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        add_follower(user_1, user_2)
        add_follower(user_1, user_3)
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.FOLLOWERS,
        )
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize(
                user=user_2, for_report=input_for_report, light=False
            )

    def test_serializer_returns_suspended_workout_when_user_commented_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        add_follower(user_1, user_3)
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.FOLLOWERS,
        )
        self.create_report_workout_action(
            user_2_admin, user_1, workout_cycling_user_1
        )
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_3, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": None,
            "ascent": None,
            "bounds": [],
            "creation_date": None,
            "descent": None,
            "distance": None,
            "duration": None,
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": None,
            "max_alt": None,
            "media_attachments": [],
            "media_visibility": None,
            "min_alt": None,
            "modification_date": None,
            "moving": None,
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": True,
            "title": "",
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": False,
            "with_file": False,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
        }

    def test_serializer_does_not_return_equipments_when_equipment_is_private(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
    ) -> None:
        equipment_bike_user_1.visibility = VisibilityLevel.PRIVATE
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.equipments = [equipment_bike_user_1]
        add_follower(user_1, user_2)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == []

    @pytest.mark.parametrize(
        "input_equipment_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PUBLIC],
    )
    def test_serializer_returns_equipments_when_visibility_allows_it(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
        input_equipment_visibility: VisibilityLevel,
    ) -> None:
        equipment_bike_user_1.visibility = input_equipment_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.equipments = [equipment_bike_user_1]
        add_follower(user_1, user_2)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == [
            equipment_bike_user_1.serialize(current_user=user_2)
        ]

    @pytest.mark.parametrize(
        "input_media_visibility",
        [
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PUBLIC,
        ],
    )
    def test_it_returns_media_attachments_with_coordinates(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        input_media_visibility: VisibilityLevel,
    ) -> None:
        add_follower(user_1, user_2)
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.media_visibility = input_media_visibility
        media = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=True)
        ]

    def test_it_does_not_return_media_attachments_with_coordinates_when_user_can_not_see_map_data(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        add_follower(user_1, user_2)
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.PRIVATE
        workout_cycling_user_1.media_visibility = VisibilityLevel.FOLLOWERS
        media = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=False)
        ]

    def test_it_does_not_return_media_attachments(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        add_follower(user_1, user_2)
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.media_visibility = VisibilityLevel.PRIVATE
        self.create_media(user_1, workout_id=workout_cycling_user_1.id)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        assert serialized_workout["media_attachments"] == []

    def test_it_serializes_minimal_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        add_follower(user_1, user_3)
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.FOLLOWERS,
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_3, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": workout_cycling_user_1.ave_cadence,
            "ave_hr": workout_cycling_user_1.ave_hr,
            "ave_pace": None,
            "ave_power": workout_cycling_user_1.ave_power,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": workout_cycling_user_1.max_cadence,
            "max_hr": workout_cycling_user_1.max_hr,
            "max_power": workout_cycling_user_1.max_power,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_1.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": False,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }


class TestWorkoutModelAsUser(CommentMixin, WorkoutModelTestCase):
    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_raises_exception_when_workout_visibility_is_not_public(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize(user=user_2, light=False)

    def test_serializer_does_not_private_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_running_user_1: Workout,
        workout_cycling_user_1: Workout,
        workout_outdoor_tennis_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.notes = random_string()
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        self.assert_private_data_are_not_returned(serialized_workout)

    def test_serializer_returns_analysis_related_data_when_visibility_is_public(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = VisibilityLevel.PRIVATE
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"] == VisibilityLevel.PUBLIC
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(user=user_2),
                "segment_number": 1,
            }
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_analysis_visibility,input_workout_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_analysis_related_data(
        self,
        input_analysis_visibility: VisibilityLevel,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == VisibilityLevel.PRIVATE
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] is None
        assert serialized_workout["min_alt"] is None
        assert serialized_workout["segments"] == []
        assert serialized_workout["with_analysis"] is False
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["workout_visibility"]
            == input_workout_visibility
        )

    def test_serializer_returns_map_related_data_when_visibility_is_public(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = VisibilityLevel.PUBLIC
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == workout.bounds
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] == workout.map
        assert serialized_workout["map_visibility"] == VisibilityLevel.PUBLIC
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == []
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is True
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_map_visibility,input_analysis_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_map_related_data(
        self,
        input_map_visibility: VisibilityLevel,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout_cycling_user_1.map_visibility = input_map_visibility
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == []
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_map_visibility,expected_with_file_geometry",
        [
            (VisibilityLevel.PUBLIC, True),
            (VisibilityLevel.PRIVATE, False),
        ],
    )
    def test_it_returns_visibility_when_file_has_geometry(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_map_visibility: VisibilityLevel,
        expected_with_file_geometry: bool,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.map_visibility = (
            input_map_visibility
        )
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1_with_coordinates, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] == expected_with_file_geometry
        assert (
            serialized_workout["with_geometry"] == expected_with_file_geometry
        )

    def test_serializer_returns_hr_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.hr_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["ave_hr"] == workout_cycling_user_1.ave_hr
        assert serialized_workout["max_hr"] == workout_cycling_user_1.max_hr
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    user=user_2, can_see_heart_rate=True
                ),
                "segment_number": 1,
            }
        ]

    @pytest.mark.parametrize(
        "input_hr_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PRIVATE],
    )
    def test_serializer_does_not_return_hr_related_data(
        self,
        input_hr_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.hr_visibility = input_hr_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["ave_hr"] is None
        assert serialized_workout["max_hr"] is None
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    user=user_2, can_see_heart_rate=False
                ),
                "segment_number": 1,
            }
        ]

    def test_serializer_returns_calories_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.calories_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.calories = 150
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert (
            serialized_workout["calories"] == workout_cycling_user_1.calories
        )

    @pytest.mark.parametrize(
        "input_calories_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PRIVATE],
    )
    def test_serializer_does_not_return_calories_related_data(
        self,
        input_calories_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.calories_visibility = input_calories_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.calories = 150
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(user=user_2, light=False)

        assert serialized_workout["calories"] is None

    @pytest.mark.parametrize("input_for_report", [True, False])
    def test_it_raises_exception_when_workout_is_suspended(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        user_3: User,
        workout_cycling_user_1: Workout,
        input_for_report: bool,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.PUBLIC,
        )

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize(
                user=user_2, for_report=input_for_report, light=False
            )

    def test_serialize_returns_suspended_workout_when_user_commented_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.PUBLIC,
        )
        self.create_report_workout_action(
            user_2_admin, user_1, workout_cycling_user_1
        )
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_3, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": None,
            "ascent": None,
            "bounds": [],
            "creation_date": None,
            "descent": None,
            "distance": None,
            "duration": None,
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": None,
            "max_alt": None,
            "media_attachments": [],
            "media_visibility": None,
            "min_alt": None,
            "modification_date": None,
            "moving": None,
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": True,
            "title": "",
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "with_analysis": False,
            "with_file": False,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": workout_cycling_user_1.workout_visibility,
        }

    @pytest.mark.parametrize(
        "input_equipment_visibility",
        [VisibilityLevel.PRIVATE, VisibilityLevel.FOLLOWERS],
    )
    def test_serializer_does_not_return_equipments_when_visibility_does_not_allows_it(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
        input_equipment_visibility: VisibilityLevel,
    ) -> None:
        equipment_bike_user_1.visibility = input_equipment_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == []

    def test_serializer_returns_equipments_when_visibility_is_public(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
    ) -> None:
        equipment_bike_user_1.visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == [
            equipment_bike_user_1.serialize(current_user=user_2)
        ]

    @pytest.mark.parametrize(
        "input_map_visibility,expected_can_see_map_data",
        [(VisibilityLevel.FOLLOWERS, False), (VisibilityLevel.PUBLIC, True)],
    )
    def test_it_returns_media_attachments(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        input_map_visibility: VisibilityLevel,
        expected_can_see_map_data: bool,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = input_map_visibility
        workout_cycling_user_1.media_visibility = VisibilityLevel.PUBLIC
        media = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=expected_can_see_map_data)
        ]

    @pytest.mark.parametrize(
        "input_media_visibility",
        [
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PRIVATE,
        ],
    )
    def test_it_does_not_return_media_attachments(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        input_media_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.media_visibility = input_media_visibility
        self.create_media(user_1, workout_id=workout_cycling_user_1.id)

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_2, light=False
        )

        assert serialized_workout["media_attachments"] == []

    def test_it_serializes_minimal_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.PUBLIC,
        )

        serialized_workout = workout_cycling_user_1.serialize(
            user=user_3, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ave_cadence": workout_cycling_user_1.ave_cadence,
            "ave_hr": workout_cycling_user_1.ave_hr,
            "ave_pace": None,
            "ave_power": workout_cycling_user_1.ave_power,
            "ascent": None,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": workout_cycling_user_1.max_cadence,
            "max_hr": workout_cycling_user_1.max_hr,
            "max_power": workout_cycling_user_1.max_power,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_1.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": False,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }


class TestWorkoutModelAsUnauthenticatedUser(
    CommentMixin, WorkoutModelTestCase
):
    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_raises_exception_when_workout_visibility_is_not_public(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize()

    def test_serializer_does_not_private_data(
        self,
        app: Flask,
        user_1: User,
        workout_running_user_1: Workout,
        workout_cycling_user_1: Workout,
        workout_outdoor_tennis_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.notes = random_string()
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC

        serialized_workout = workout_cycling_user_1.serialize(light=False)

        self.assert_private_data_are_not_returned(serialized_workout)

    def test_serializer_returns_analysis_related_data_when_visibility_is_public(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {**workout_cycling_user_1_segment.serialize(), "segment_number": 1}
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["analysis_visibility"] == VisibilityLevel.PUBLIC
        )
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    @pytest.mark.parametrize(
        "input_analysis_visibility,input_workout_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_analysis_related_data(
        self,
        input_analysis_visibility: VisibilityLevel,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_visibility
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] is None
        assert serialized_workout["min_alt"] is None
        assert serialized_workout["segments"] == []
        assert serialized_workout["with_analysis"] is False
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["analysis_visibility"]
            == VisibilityLevel.PRIVATE
        )
        assert (
            serialized_workout["workout_visibility"]
            == input_workout_visibility
        )

    def test_serializer_returns_map_related_data_when_visibility_is_public(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = VisibilityLevel.PUBLIC
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] == workout.map
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["bounds"] == workout.bounds
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is True
        assert serialized_workout["map_visibility"] == VisibilityLevel.PUBLIC
        assert (
            serialized_workout["analysis_visibility"] == VisibilityLevel.PUBLIC
        )
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )
        assert serialized_workout["segments"] == [
            {**workout_cycling_user_1_segment.serialize(), "segment_number": 1}
        ]

    @pytest.mark.parametrize(
        "input_map_visibility,expected_with_file_geometry",
        [
            (VisibilityLevel.PUBLIC, True),
            (VisibilityLevel.PRIVATE, False),
        ],
    )
    def test_it_returns_visibility_when_file_has_geometry(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_map_visibility: VisibilityLevel,
        expected_with_file_geometry: bool,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.map_visibility = (
            input_map_visibility
        )
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1_with_coordinates, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] == expected_with_file_geometry
        assert (
            serialized_workout["with_geometry"] == expected_with_file_geometry
        )

    @pytest.mark.parametrize(
        "input_map_visibility,input_analysis_visibility",
        [
            (
                VisibilityLevel.PRIVATE,
                VisibilityLevel.PUBLIC,
            ),
            (
                VisibilityLevel.FOLLOWERS,
                VisibilityLevel.PUBLIC,
            ),
        ],
    )
    def test_serializer_does_not_return_map_related_data(
        self,
        input_map_visibility: VisibilityLevel,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = input_analysis_visibility
        workout_cycling_user_1.map_visibility = input_map_visibility
        workout = self.update_workout_with_file_data(workout_cycling_user_1)

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ascent"] == workout.ascent
        assert serialized_workout["bounds"] == []
        assert serialized_workout["descent"] == workout.descent
        assert serialized_workout["map"] is None
        assert serialized_workout["map_visibility"] == VisibilityLevel.PRIVATE
        assert serialized_workout["max_alt"] == workout.max_alt
        assert serialized_workout["min_alt"] == workout.min_alt
        assert serialized_workout["segments"] == [
            {**workout_cycling_user_1_segment.serialize(), "segment_number": 1}
        ]
        assert serialized_workout["with_analysis"] is True
        assert serialized_workout["with_file"] is False
        assert (
            serialized_workout["analysis_visibility"]
            == input_analysis_visibility
        )
        assert (
            serialized_workout["workout_visibility"] == VisibilityLevel.PUBLIC
        )

    def test_serializer_returns_hr_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.hr_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ave_hr"] == workout_cycling_user_1.ave_hr
        assert serialized_workout["max_hr"] == workout_cycling_user_1.max_hr
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    can_see_heart_rate=True
                ),
                "segment_number": 1,
            }
        ]

    @pytest.mark.parametrize(
        "input_hr_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PRIVATE],
    )
    def test_serializer_does_not_return_hr_related_data(
        self,
        input_hr_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        user_1.hr_visibility = input_hr_visibility
        workout_cycling_user_1.ave_hr = 90
        workout_cycling_user_1.max_hr = 110
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["ave_hr"] is None
        assert serialized_workout["max_hr"] is None
        assert serialized_workout["segments"] == [
            {
                **workout_cycling_user_1_segment.serialize(
                    can_see_heart_rate=False
                ),
                "segment_number": 1,
            }
        ]

    def test_serializer_returns_calories_related_data(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.calories_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.calories = 150
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert (
            serialized_workout["calories"] == workout_cycling_user_1.calories
        )

    @pytest.mark.parametrize(
        "input_calories_visibility",
        [VisibilityLevel.FOLLOWERS, VisibilityLevel.PRIVATE],
    )
    def test_serializer_does_not_return_calories_related_data(
        self,
        input_calories_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        user_1.calories_visibility = input_calories_visibility
        workout_cycling_user_1.calories = 150
        workout = self.update_workout_with_file_data(
            workout_cycling_user_1, map_id=random_string()
        )

        serialized_workout = workout.serialize(light=False)

        assert serialized_workout["calories"] is None

    def test_it_returns_likes_count(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        like = WorkoutLike(
            user_id=user_2.id, workout_id=workout_cycling_user_1.id
        )
        db.session.add(like)
        db.session.commit()

        serialized_workout = workout_cycling_user_1.serialize(light=False)

        assert serialized_workout["liked"] is False
        assert serialized_workout["likes_count"] == 1

    @pytest.mark.parametrize("input_for_report", [True, False])
    def test_it_raises_exception_when_workout_is_suspended(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        input_for_report: bool,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        self.create_comment(
            user_2,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_1.suspended_at = datetime.now(timezone.utc)

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_1.serialize(for_report=input_for_report)

    @pytest.mark.parametrize(
        "input_equipment_visibility",
        [VisibilityLevel.PRIVATE, VisibilityLevel.FOLLOWERS],
    )
    def test_serializer_does_not_return_equipments_when_visibility_does_not_allows_it(  # noqa
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
        input_equipment_visibility: VisibilityLevel,
    ) -> None:
        equipment_bike_user_1.visibility = input_equipment_visibility
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == []

    def test_serializer_returns_equipments_when_visibility_is_public(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        equipment_bike_user_1: Equipment,
    ) -> None:
        equipment_bike_user_1.visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.equipments = [equipment_bike_user_1]

        serialized_workout = workout_cycling_user_1.serialize(
            light=False, with_equipments=True
        )

        assert serialized_workout["equipments"] == [
            equipment_bike_user_1.serialize(current_user=None)
        ]

    @pytest.mark.parametrize(
        "input_map_visibility,expected_can_see_map_data",
        [(VisibilityLevel.FOLLOWERS, False), (VisibilityLevel.PUBLIC, True)],
    )
    def test_it_returns_media_attachments(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        input_map_visibility: VisibilityLevel,
        expected_can_see_map_data: bool,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = input_map_visibility
        workout_cycling_user_1.media_visibility = VisibilityLevel.PUBLIC
        media = self.create_media(
            user_1, workout_id=workout_cycling_user_1.id, with_coordinates=True
        )

        serialized_workout = workout_cycling_user_1.serialize(light=False)

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=expected_can_see_map_data)
        ]

    @pytest.mark.parametrize(
        "input_media_visibility",
        [
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PRIVATE,
        ],
    )
    def test_it_does_not_return_media_attachments(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        input_media_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.media_visibility = input_media_visibility
        self.create_media(user_1, workout_id=workout_cycling_user_1.id)

        serialized_workout = workout_cycling_user_1.serialize(light=False)

        assert serialized_workout["media_attachments"] == []

    def test_it_serializes_minimal_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2_admin: User,
        user_3: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        self.create_comment(
            user_3,
            workout_cycling_user_1,
            text_visibility=VisibilityLevel.PUBLIC,
        )

        serialized_workout = workout_cycling_user_1.serialize(light=True)

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_1.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_1.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_1.distance,
            "duration": str(workout_cycling_user_1.duration),
            "equipments": [],
            "id": workout_cycling_user_1.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_1.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_1.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_1.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout_cycling_user_1.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [
                record.serialize()
                for record in workout_cycling_user_1.records
                if record.record_type not in ["AP", "BP"]
            ],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_1.source,
            "sport_id": workout_cycling_user_1.sport_id,
            "suspended": False,
            "title": None,
            "user": user_1.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_1.workout_date,
            "workout_visibility": (
                workout_cycling_user_1.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }


class TestWorkoutModelAsModerator(WorkoutModelTestCase):
    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_raises_exception_when_workout_is_not_visible(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = input_workout_visibility

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_2.serialize(
                user=user_1_moderator, light=False
            )

    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_returns_workout_when_report_flag_is_true(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = input_workout_visibility

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_moderator, for_report=True, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_2.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_2.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": workout_cycling_user_2.creation_date,
            "descent": None,
            "description": None,
            "distance": workout_cycling_user_2.distance,
            "duration": str(workout_cycling_user_2.duration),
            "equipments": [],
            "id": workout_cycling_user_2.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_2.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_2.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_2.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": workout_cycling_user_2.modification_date,
            "moving": str(workout_cycling_user_2.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": None,
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_2.source,
            "sport_id": workout_cycling_user_2.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_2.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_2.workout_date,
            "workout_visibility": (
                workout_cycling_user_2.workout_visibility.value
            ),
            "with_analysis": False,
            "with_geometry": False,
            "with_file": False,
        }

    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_returns_workout_with_map_when_report_flag_is_true(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.map_visibility = input_workout_visibility
        workout_cycling_user_2.analysis_visibility = input_workout_visibility
        workout_cycling_user_2.workout_visibility = input_workout_visibility
        workout_cycling_user_2.original_file = "file.tcx"
        map_id = random_string()
        workout_cycling_user_2 = self.update_workout_with_file_data(
            workout_cycling_user_2, map_id=map_id
        )

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_moderator, for_report=True, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_2.analysis_visibility.value
            ),
            "ascent": workout_cycling_user_2.ascent,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_2.ave_speed,
            "best_pace": None,
            "bounds": workout_cycling_user_2.bounds,
            "calories": None,
            "creation_date": workout_cycling_user_2.creation_date,
            "descent": workout_cycling_user_2.descent,
            "description": None,
            "distance": workout_cycling_user_2.distance,
            "duration": str(workout_cycling_user_2.duration),
            "equipments": [],
            "id": workout_cycling_user_2.short_id,
            "liked": False,
            "likes_count": 0,
            "map": map_id,
            "map_visibility": workout_cycling_user_2.map_visibility.value,
            "max_alt": workout_cycling_user_2.max_alt,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_2.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_2.calculated_media_visibility
            ),
            "min_alt": workout_cycling_user_2.min_alt,
            "modification_date": workout_cycling_user_2.modification_date,
            "moving": str(workout_cycling_user_2.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": str(workout_cycling_user_2.pauses),
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_2.source,
            "sport_id": workout_cycling_user_2.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_2.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_2.workout_date,
            "workout_visibility": (
                workout_cycling_user_2.workout_visibility.value
            ),
            "with_analysis": True,
            "with_geometry": False,
            "with_file": True,
        }

    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_returns_workout_with_media_when_report_flag_is_true(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.map_visibility = input_workout_visibility
        workout_cycling_user_2.analysis_visibility = input_workout_visibility
        workout_cycling_user_2.workout_visibility = input_workout_visibility
        workout_cycling_user_2.media_visibility = input_workout_visibility
        workout_cycling_user_2.original_file = "file.tcx"
        media = self.create_media(
            user_2, workout_id=workout_cycling_user_2.id, with_coordinates=True
        )
        map_id = random_string()
        workout_cycling_user_2 = self.update_workout_with_file_data(
            workout_cycling_user_2, map_id=map_id
        )

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_moderator, for_report=True, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=True)
        ]

    @pytest.mark.parametrize(
        "input_workout_visibility",
        [
            VisibilityLevel.PRIVATE,
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PUBLIC,
        ],
    )
    def test_it_raises_exception_when_workout_is_suspended(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
        input_workout_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_2.workout_visibility = input_workout_visibility
        workout_cycling_user_2.suspended_at = datetime.now(timezone.utc)

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_2.serialize(
                user=user_1_moderator, light=False
            )

    @pytest.mark.parametrize(
        "input_workout_visibility",
        [
            VisibilityLevel.PRIVATE,
            VisibilityLevel.FOLLOWERS,
            VisibilityLevel.PUBLIC,
        ],
    )
    def test_it_serializes_suspended_workout_for_report(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
        input_workout_visibility: VisibilityLevel,
    ) -> None:
        workout_cycling_user_2.workout_visibility = input_workout_visibility
        workout_cycling_user_2.suspended_at = datetime.now(timezone.utc)
        expected_report_action = self.create_report_workout_action(
            user_1_moderator, user_2, workout_cycling_user_2
        )

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_moderator, for_report=True, light=False
        )

        assert (
            serialized_workout["suspended_at"]
            == workout_cycling_user_2.suspended_at
        )
        assert serialized_workout[
            "suspension"
        ] == expected_report_action.serialize(
            current_user=user_1_moderator,  # type: ignore
            full=False,
        )

    def test_it_serializes_minimal_workout(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_moderator: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_moderator, for_report=True, light=True
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_2.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_2.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": None,
            "descent": None,
            "distance": workout_cycling_user_2.distance,
            "duration": str(workout_cycling_user_2.duration),
            "equipments": [],
            "id": workout_cycling_user_2.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_2.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_2.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_2.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": None,
            "moving": str(workout_cycling_user_2.moving),
            "next_workout": None,
            "notes": "",
            "pauses": None,
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_2.source,
            "sport_id": workout_cycling_user_2.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_2.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_2.workout_date,
            "workout_visibility": (
                workout_cycling_user_2.workout_visibility.value
            ),
            "with_analysis": False,
            "with_file": False,
        }


class TestWorkoutModelAsAdmin(WorkoutModelTestCase):
    def test_it_raises_exception_when_workout_is_not_visible(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_admin: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = VisibilityLevel.FOLLOWERS

        with pytest.raises(WorkoutForbiddenException):
            workout_cycling_user_2.serialize(user=user_1_admin, light=False)

    def test_it_returns_workout_when_report_flag_is_true(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_admin: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = VisibilityLevel.FOLLOWERS

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_admin, for_report=True, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_2.analysis_visibility.value
            ),
            "ascent": None,
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ave_speed": workout_cycling_user_2.ave_speed,
            "best_pace": None,
            "bounds": [],
            "calories": None,
            "creation_date": workout_cycling_user_2.creation_date,
            "descent": None,
            "description": None,
            "distance": workout_cycling_user_2.distance,
            "duration": str(workout_cycling_user_2.duration),
            "equipments": [],
            "id": workout_cycling_user_2.short_id,
            "liked": False,
            "likes_count": 0,
            "map": None,
            "map_visibility": workout_cycling_user_2.map_visibility.value,
            "max_alt": None,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_2.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_2.calculated_media_visibility
            ),
            "min_alt": None,
            "modification_date": workout_cycling_user_2.modification_date,
            "moving": str(workout_cycling_user_2.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": None,
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_2.source,
            "sport_id": workout_cycling_user_2.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_2.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_2.workout_date,
            "workout_visibility": (
                workout_cycling_user_2.workout_visibility.value
            ),
            "with_analysis": False,
            "with_geometry": False,
            "with_file": False,
        }

    def test_it_returns_workout_with_map_when_report_flag_is_true(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_admin: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.map_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_2.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_2.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_2.original_file = "file.tcx"
        map_id = random_string()
        workout_cycling_user_2 = self.update_workout_with_file_data(
            workout_cycling_user_2, map_id=map_id
        )

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_admin, for_report=True, light=False
        )

        assert serialized_workout == {
            "analysis_visibility": (
                workout_cycling_user_2.analysis_visibility.value
            ),
            "ave_cadence": None,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": None,
            "ascent": workout_cycling_user_2.ascent,
            "ave_speed": workout_cycling_user_2.ave_speed,
            "best_pace": None,
            "bounds": workout_cycling_user_2.bounds,
            "calories": None,
            "creation_date": workout_cycling_user_2.creation_date,
            "descent": workout_cycling_user_2.descent,
            "description": None,
            "distance": workout_cycling_user_2.distance,
            "duration": str(workout_cycling_user_2.duration),
            "equipments": [],
            "id": workout_cycling_user_2.short_id,
            "liked": False,
            "likes_count": 0,
            "map": map_id,
            "map_visibility": workout_cycling_user_2.map_visibility.value,
            "max_alt": workout_cycling_user_2.max_alt,
            "max_cadence": None,
            "max_hr": None,
            "max_power": None,
            "max_speed": workout_cycling_user_2.max_speed,
            "media_attachments": [],
            "media_visibility": (
                workout_cycling_user_2.calculated_media_visibility
            ),
            "min_alt": workout_cycling_user_2.min_alt,
            "modification_date": workout_cycling_user_2.modification_date,
            "moving": str(workout_cycling_user_2.moving),
            "next_workout": None,
            "notes": None,
            "original_file": None,
            "pauses": str(workout_cycling_user_2.pauses),
            "previous_workout": None,
            "records": [],
            "segments": [],
            "multi_sports_stats": {},
            "source": workout_cycling_user_2.source,
            "sport_id": workout_cycling_user_2.sport_id,
            "suspended": False,
            "suspended_at": None,
            "title": None,
            "user": user_2.serialize(),
            "weather_end": None,
            "weather_start": None,
            "workout_date": workout_cycling_user_2.workout_date,
            "workout_visibility": (
                workout_cycling_user_2.workout_visibility.value
            ),
            "with_analysis": True,
            "with_geometry": False,
            "with_file": True,
        }

    @pytest.mark.parametrize(
        "input_desc, input_workout_visibility",
        [
            ("visibility: follower", VisibilityLevel.FOLLOWERS),
            ("visibility: private", VisibilityLevel.PRIVATE),
        ],
    )
    def test_it_returns_workout_with_media_when_report_flag_is_true(
        self,
        input_desc: str,
        input_workout_visibility: VisibilityLevel,
        app: Flask,
        sport_1_cycling: Sport,
        user_1_admin: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.map_visibility = input_workout_visibility
        workout_cycling_user_2.analysis_visibility = input_workout_visibility
        workout_cycling_user_2.workout_visibility = input_workout_visibility
        workout_cycling_user_2.media_visibility = input_workout_visibility
        workout_cycling_user_2.original_file = "file.tcx"
        media = self.create_media(
            user_2, workout_id=workout_cycling_user_2.id, with_coordinates=True
        )
        map_id = random_string()
        workout_cycling_user_2 = self.update_workout_with_file_data(
            workout_cycling_user_2, map_id=map_id
        )

        serialized_workout = workout_cycling_user_2.serialize(
            user=user_1_admin, for_report=True, light=False
        )

        assert serialized_workout["media_attachments"] == [
            media.serialize(can_see_map_data=True)
        ]


class TestWorkoutModel(WorkoutModelTestCase):
    def test_it_stores_start_point_as_point_geometry(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        first_point_coordinates = [6.07367, 44.68095]

        workout_cycling_user_1.store_start_point_geometry(
            first_point_coordinates
        )
        db.session.commit()

        assert to_shape(
            workout_cycling_user_1.start_point_geom  # type: ignore[arg-type]
        ) == Point(first_point_coordinates)

    def test_it_creates_pace_records(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
    ) -> None:
        workout_running_2_user_1 = Workout(
            user_id=1,
            sport_id=2,
            workout_date=datetime(2020, 2, 20, tzinfo=timezone.utc),
            distance=10,
            duration=timedelta(seconds=6300),
        )
        update_workout(workout_running_2_user_1)
        db.session.add(workout_running_2_user_1)
        db.session.commit()

        ap_record = Record.query.filter_by(record_type="AP").one()
        assert ap_record.user_id == user_1.id
        assert ap_record.sport_id == sport_2_running.id
        assert ap_record.value == workout_running_user_1.ave_pace
        assert ap_record.workout_date == workout_running_user_1.workout_date
        assert ap_record.workout_id == workout_running_user_1.id
        assert ap_record.workout_uuid == workout_running_user_1.uuid

        mp_record = Record.query.filter_by(record_type="BP").one()
        assert mp_record.user_id == user_1.id
        assert mp_record.sport_id == sport_2_running.id
        assert mp_record.value == workout_running_user_1.best_pace
        assert mp_record.workout_date == workout_running_user_1.workout_date
        assert mp_record.workout_id == workout_running_user_1.id
        assert mp_record.workout_uuid == workout_running_user_1.uuid

    def test_it_returns_segments_ordered_by_start_date(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_1_with_coordinates: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment_0_with_coordinates.start_date = (
            workout_cycling_user_1_segment_1_with_coordinates.start_date
            + timedelta(hours=1)
        )

        segments = workout_cycling_user_1_with_coordinates.segments

        assert segments[0].uuid == (
            workout_cycling_user_1_segment_1_with_coordinates.uuid
        )
        assert segments[1].uuid == (
            workout_cycling_user_1_segment_0_with_coordinates.uuid
        )


class TestWorkoutSegmentModel:
    def test_workout_segment_model(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        assert (
            f"<Segment '{workout_cycling_user_1_segment.short_id}' "
            f"for workout '{workout_cycling_user_1.short_id}'>"
            == str(workout_cycling_user_1_segment)
        )

    def test_it_raises_error_when_segment_have_same_start_date(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        start_date = datetime.now(tz=timezone.utc)
        workout_cycling_user_1_segment.start_date = start_date
        new_segment = WorkoutSegment(
            workout_id=workout_cycling_user_1.id,
            workout_uuid=workout_cycling_user_1.uuid,
        )
        new_segment.duration = workout_cycling_user_1_segment.duration
        db.session.add(new_segment)

        new_segment.start_date = start_date
        with pytest.raises(
            IntegrityError,
            match=re.escape(
                r"(psycopg2.errors.UniqueViolation) duplicate key value "
                r'violates unique constraint "workout_id_start_date_unique"'
            ),
        ):
            db.session.commit()

    def test_it_returns_serialized_segment_without_heart_rate(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.ave_cadence = 53
        workout_cycling_user_1_segment.max_cadence = 60
        workout_cycling_user_1_segment.ave_hr = 90
        workout_cycling_user_1_segment.max_hr = 110

        serialized_segment = workout_cycling_user_1_segment.serialize()

        assert serialized_segment == {
            "ascent": workout_cycling_user_1_segment.ascent,
            "ave_cadence": workout_cycling_user_1_segment.ave_cadence,
            "ave_hr": None,
            "ave_pace": None,
            "ave_power": workout_cycling_user_1_segment.ave_power,
            "ave_speed": workout_cycling_user_1_segment.ave_speed,
            "best_pace": None,
            "calories": None,
            "descent": workout_cycling_user_1_segment.descent,
            "distance": workout_cycling_user_1_segment.distance,
            "duration": str(workout_cycling_user_1_segment.duration),
            "is_transition": False,
            "max_alt": workout_cycling_user_1_segment.max_alt,
            "max_cadence": workout_cycling_user_1_segment.max_cadence,
            "max_hr": None,
            "max_power": workout_cycling_user_1_segment.max_power,
            "max_speed": workout_cycling_user_1_segment.max_speed,
            "min_alt": workout_cycling_user_1_segment.min_alt,
            "moving": str(workout_cycling_user_1_segment.moving),
            "pauses": None,
            "segment_id": workout_cycling_user_1_segment.short_id,
            "sport_id": None,
            "workout_id": workout_cycling_user_1_segment.workout.short_id,
        }

    def test_it_returns_serialized_segment_with_heart_rate(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.ave_cadence = 53
        workout_cycling_user_1_segment.max_cadence = 60
        workout_cycling_user_1_segment.ave_hr = 90
        workout_cycling_user_1_segment.max_hr = 110

        serialized_segment = workout_cycling_user_1_segment.serialize(
            can_see_heart_rate=True
        )

        assert serialized_segment == {
            "ascent": workout_cycling_user_1_segment.ascent,
            "ave_cadence": workout_cycling_user_1_segment.ave_cadence,
            "ave_hr": workout_cycling_user_1_segment.ave_hr,
            "ave_pace": None,
            "ave_power": workout_cycling_user_1_segment.ave_power,
            "ave_speed": workout_cycling_user_1_segment.ave_speed,
            "best_pace": None,
            "calories": None,
            "descent": workout_cycling_user_1_segment.descent,
            "distance": workout_cycling_user_1_segment.distance,
            "duration": str(workout_cycling_user_1_segment.duration),
            "is_transition": False,
            "max_alt": workout_cycling_user_1_segment.max_alt,
            "max_cadence": workout_cycling_user_1_segment.max_cadence,
            "max_hr": workout_cycling_user_1_segment.max_hr,
            "max_power": workout_cycling_user_1_segment.max_power,
            "max_speed": workout_cycling_user_1_segment.max_speed,
            "min_alt": workout_cycling_user_1_segment.min_alt,
            "moving": str(workout_cycling_user_1_segment.moving),
            "pauses": None,
            "segment_id": workout_cycling_user_1_segment.short_id,
            "sport_id": None,
            "workout_id": workout_cycling_user_1_segment.workout.short_id,
        }

    def test_it_returns_serialized_segment_without_pace(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        """
        Pace is not returned when sport is cycling
        """
        workout_cycling_user_1_segment.ave_pace = timedelta(
            minutes=8, seconds=20
        )
        workout_cycling_user_1_segment.best_pace = timedelta(
            minutes=6, seconds=35
        )

        serialized_segment = workout_cycling_user_1_segment.serialize()
        assert serialized_segment["ave_pace"] is None
        assert serialized_segment["best_pace"] is None

    def test_it_returns_serialized_segment_with_pace(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        sport_2_running: Sport,
        user_1: User,
        workout_running_user_1: Workout,
        workout_running_user_1_segment: WorkoutSegment,
    ) -> None:
        """
        Pace is returned when sport is running
        """
        workout_running_user_1_segment.ave_pace = timedelta(
            minutes=8, seconds=20
        )
        workout_running_user_1_segment.best_pace = timedelta(
            minutes=6, seconds=35
        )

        serialized_segment = workout_running_user_1_segment.serialize()
        assert serialized_segment["ave_pace"] == "0:08:20"
        assert serialized_segment["best_pace"] == "0:06:35"

    def test_it_does_not_return_calories(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.calories = 124

        serialized_segment = workout_cycling_user_1_segment.serialize()

        assert serialized_segment["calories"] is None

    def test_it_returns_serialized_segment_with_calories(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.calories = 124

        serialized_segment = workout_cycling_user_1_segment.serialize(
            user=user_2, can_see_calories=True
        )

        assert serialized_segment["calories"] == 124

    def test_it_returns_segment_stats_from_file_for_owner(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.segment_stats_from_file = True

        serialized_segment = workout_cycling_user_1_segment.serialize(
            user=user_1
        )

        assert serialized_segment["stats_from_file"] is True

    def test_it_does_returns_stats_from_file_when_user_is_not_owner(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_segment.segment_stats_from_file = True

        serialized_segment = workout_cycling_user_1_segment.serialize(
            user=user_2
        )

        assert "stats_from_file" not in serialized_segment

    def test_it_stores_geometry_as_linestring(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        segments_coordinates = [
            [6.07367, 44.68095],
            [6.07367, 44.68091],
            [6.07364, 44.6808],
            [6.07361, 44.68049],
        ]

        workout_cycling_user_1_segment.store_geometry(segments_coordinates)
        db.session.commit()

        assert to_shape(workout_cycling_user_1_segment.geom) == LineString(
            segments_coordinates
        )

    def test_it_stores_geometry_as_point(
        self,
        app: Flask,
        sport_1_cycling: Sport,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        segments_coordinates = [6.07367, 44.68095]

        workout_cycling_user_1_segment.store_geometry_as_point(
            segments_coordinates
        )
        db.session.commit()

        assert to_shape(workout_cycling_user_1_segment.geom) == Point(
            segments_coordinates
        )

    def test_it_returns_sport_id_when_set(
        self,
        app: "Flask",
        user_1: "User",
        sport_8_trail: "Sport",
        workout_swimrun_user_1_segment_0_with_coordinates: "Workout",
    ) -> None:
        serialized_segment = (
            workout_swimrun_user_1_segment_0_with_coordinates.serialize()
        )
        assert serialized_segment["sport_id"] == sport_8_trail.id


class TestWorkoutModelGetActivity:
    def test_it_raises_error_if_federation_is_disabled(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        with pytest.raises(FederationDisabledException):
            workout_cycling_user_1.get_activities(activity_type="Create")
