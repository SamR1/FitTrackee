import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from io import BytesIO
from typing import TYPE_CHECKING, Dict, Generator, Iterator, List, Union
from unittest.mock import MagicMock, Mock, patch
from uuid import uuid4

import pytest
from gpxpy.gpx import GPXTrackPoint
from PIL import Image
from werkzeug.datastructures import FileStorage

from fittrackee import VERSION, db
from fittrackee.constants import PaceSpeedDisplay
from fittrackee.tests.utils import random_short_id
from fittrackee.users.models import User
from fittrackee.workouts.models import (
    TITLE_MAX_CHARACTERS,
    Sport,
    Workout,
    WorkoutSegment,
)
from fittrackee.workouts.services.workout_from_file.base_workout_with_segment_service import (
    StaticMap,
)
from fittrackee.workouts.utils.convert import convert_speed_into_pace_duration

from ..utils import duplicate_row, random_string

if TYPE_CHECKING:
    from fittrackee.users.models import User

byte_io = BytesIO()
Image.new("RGB", (256, 256)).save(byte_io, "PNG")
byte_image = byte_io.getvalue()


@dataclass
class DramatiqMessage:
    message_id: str


MESSAGE_ID = "e7640357-3b8d-47be-885d-68104cdfe4b2"
message = DramatiqMessage(message_id=MESSAGE_ID)


@pytest.fixture(autouse=True)
def update_records_patch(request: pytest.FixtureRequest) -> Iterator[None]:
    # allows to disable record creation/update on tests where
    # records are not needed
    if "disable_autouse_update_records_patch" in request.keywords:
        yield
    else:
        with patch(
            "fittrackee.workouts.models.update_records", return_value=None
        ):
            yield


@pytest.fixture(scope="session", autouse=True)
def static_map_get_mock() -> Generator:
    # to avoid unnecessary requests calls through staticmap
    m = Mock(return_value=(200, byte_image))
    with patch.object(StaticMap, "get", m) as _fixture:
        yield _fixture


@pytest.fixture()
def sport_1_cycling() -> Sport:
    sport = Sport(label="Cycling (Sport)")
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_1_cycling_inactive() -> Sport:
    sport = Sport(label="Cycling (Sport)")
    sport.is_active = False
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_2_running() -> Sport:
    sport = Sport(label="Running")
    sport.stopped_speed_threshold = 0.1
    sport.pace_speed_display = PaceSpeedDisplay.PACE
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_3_cycling_transport() -> Sport:
    sport = Sport(label="Cycling (Transport)")
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_4_paragliding() -> Sport:
    sport = Sport(label="Paragliding")
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_5_outdoor_tennis() -> Sport:
    sport = Sport(label="Tennis (Outdoor)")
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_6_hiking() -> Sport:
    sport = Sport(label="Hiking")
    sport.stopped_speed_threshold = 0.1
    sport.pace_speed_display = PaceSpeedDisplay.PACE
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_7_kayaking() -> Sport:
    sport = Sport(label="Kayaking")
    sport.stopped_speed_threshold = 1
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_8_trail() -> Sport:
    sport = Sport(label="Trail")
    sport.stopped_speed_threshold = 0.1
    sport.pace_speed_display = PaceSpeedDisplay.PACE
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_9_open_water_swimming() -> Sport:
    sport = Sport(label="Open Water Swimming")
    sport.stopped_speed_threshold = 0.1
    db.session.add(sport)
    db.session.commit()
    return sport


@pytest.fixture()
def sport_10_swimrun(
    sport_8_trail: Sport, sport_9_open_water_swimming: Sport
) -> Sport:
    sport = Sport(label="Swimrun")
    db.session.add(sport)
    db.session.flush()
    db.session.commit()
    return sport


@pytest.fixture()
def sport_11_triathlon(
    sport_1_cycling: Sport,
    sport_2_running: Sport,
    sport_9_open_water_swimming: Sport,
) -> Sport:
    sport = Sport(label="Triathlon")
    db.session.add(sport)
    db.session.flush()
    db.session.commit()
    return sport


@pytest.fixture
def sport_12_virtual_cycling() -> Sport:
    sport = Sport(label="Cycling (Virtual)")
    db.session.add(sport)
    db.session.commit()
    return sport


def update_workout(target: Union[Workout, WorkoutSegment]) -> None:
    distance = target.distance if target.distance else 0
    target.ave_speed = float(distance) / (target.duration.seconds / 3600)
    target.max_speed = target.ave_speed
    target.moving = target.duration
    target.pauses = timedelta()
    target.ave_pace = convert_speed_into_pace_duration(target.ave_speed)
    target.best_pace = target.ave_pace


def update_workout_totals(workout: "Workout") -> None:
    total_distance = 0
    total_duration = timedelta()
    total_moving = timedelta()
    for segment in workout.segments:
        total_distance += segment.distance  # type: ignore
        total_duration += segment.duration  # type: ignore
        total_moving += segment.moving  # type: ignore

    workout.distance = total_distance
    workout.duration = total_duration
    workout.moving = total_moving


@pytest.fixture()
def workout_cycling_user_1(
    user_1: "User", sport_1_cycling: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Mon, 01 Jan 2018 00:00:00 GMT'
        workout_date=datetime(2018, 1, 1, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_cycling_user_1_segment(
    workout_cycling_user_1: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_cycling_user_1.id,
        workout_uuid=workout_cycling_user_1.uuid,
    )
    workout_segment.start_date = workout_cycling_user_1.workout_date
    workout_segment.duration = workout_cycling_user_1.duration
    workout_segment.distance = workout_cycling_user_1.distance
    update_workout(workout_segment)
    db.session.add(workout_segment)
    workout_cycling_user_1.original_file = "workouts/1/example.tcx"
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_cycling_user_1_with_coordinates(
    user_1: "User", sport_1_cycling: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Tue, 13 Mar 2018 00:00:00 GMT'
        workout_date=datetime(2018, 3, 13, tzinfo=timezone.utc),
        distance=0.300,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    workout.bounds = [44.67822, 6.07355, 44.68095, 6.07442]
    db.session.add(workout)
    workout.original_file = "workouts/1/example.tcx"
    workout.store_start_point_geometry([6.07367, 44.68095])
    db.session.commit()
    return workout


@pytest.fixture()
def workout_cycling_user_1_segment_0_coordinates() -> List[List]:
    return [
        [6.07367, 44.68095],
        [6.07367, 44.68091],
        [6.07364, 44.6808],
        [6.07364, 44.68075],
        [6.07364, 44.68071],
        [6.07361, 44.68049],
        [6.07356, 44.68019],
        [6.07355, 44.68014],
        [6.07358, 44.67995],
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_0_with_coordinates(
    workout_cycling_user_1_with_coordinates: Workout,
    workout_cycling_user_1_segment_0_coordinates: List[List],
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_cycling_user_1_with_coordinates.id,
        workout_uuid=workout_cycling_user_1_with_coordinates.uuid,
    )
    workout_segment.start_date = (
        workout_cycling_user_1_with_coordinates.workout_date
    )
    workout_segment.duration = timedelta(minutes=1, seconds=30)
    workout_segment.moving = workout_segment.duration
    workout_segment.pauses = timedelta()
    workout_segment.distance = 0.113
    workout_segment.ave_speed = 4.34
    workout_segment.max_speed = 5.25
    workout_segment.ave_pace = convert_speed_into_pace_duration(
        workout_segment.ave_speed
    )
    workout_segment.best_pace = convert_speed_into_pace_duration(
        workout_segment.max_speed
    )
    db.session.add(workout_segment)
    workout_segment.store_geometry(
        workout_cycling_user_1_segment_0_coordinates
    )
    workout_segment.points = [
        {
            "cadence": 0,
            "distance": 0.0,
            "duration": 0,
            "elevation": 998.0,
            "heart_rate": 92,
            "latitude": 44.68095,
            "longitude": 6.07367,
            "pace": None,
            "power": 0,
            "speed": 0,
            "time": "2018-03-13 12:44:45+00:00",
        },
        {
            "cadence": 50,
            "distance": 4.4527796323533435,
            "duration": 5,
            "elevation": 998.0,
            "heart_rate": 87,
            "latitude": 44.68091,
            "longitude": 6.07367,
            "pace": 0.9090909091,
            "power": 305,
            "speed": 3.96,
            "time": "2018-03-13 12:44:50+00:00",
        },
        {
            "cadence": 51,
            "distance": 17.551714568218248,
            "duration": 15,
            "elevation": 994.0,
            "heart_rate": 88,
            "latitude": 44.6808,
            "longitude": 6.07364,
            "pace": 0.8256880734,
            "power": 326,
            "speed": 4.36,
            "time": "2018-03-13 12:45:00+00:00",
        },
        {
            "cadence": 54,
            "distance": 23.117689107275726,
            "duration": 20,
            "elevation": 994.0,
            "heart_rate": 90,
            "latitude": 44.68075,
            "longitude": 6.07364,
            "pace": 0.9972299169,
            "power": 287,
            "speed": 3.61,
            "time": "2018-03-13 12:45:05+00:00",
        },
        {
            "cadence": 53,
            "distance": 27.57046873962907,
            "duration": 25,
            "elevation": 994.0,
            "heart_rate": 87,
            "latitude": 44.68071,
            "longitude": 6.07364,
            "pace": 0.942408377,
            "power": 251,
            "speed": 3.82,
            "time": "2018-03-13 12:45:10+00:00",
        },
        {
            "cadence": 54,
            "distance": 52.19591920442389,
            "duration": 45,
            "elevation": 993.0,
            "heart_rate": 85,
            "latitude": 44.68049,
            "longitude": 6.07361,
            "pace": 0.775862069,
            "power": 248,
            "speed": 4.64,
            "time": "2018-03-13 12:45:30+00:00",
        },
        {
            "cadence": 54,
            "distance": 85.84031796618186,
            "duration": 70,
            "elevation": 992.0,
            "heart_rate": 86,
            "latitude": 44.68019,
            "longitude": 6.07356,
            "pace": 0.808988764,
            "power": 246,
            "speed": 4.45,
            "time": "2018-03-13 12:45:55+00:00",
        },
        {
            "cadence": 55,
            "distance": 91.46229198539272,
            "duration": 75,
            "elevation": 992.0,
            "heart_rate": 84,
            "latitude": 44.68014,
            "longitude": 6.07355,
            "pace": 0.7741935484,
            "power": 216,
            "speed": 4.65,
            "time": "2018-03-13 12:46:00+00:00",
        },
        {
            "cadence": 53,
            "distance": 113.32529632259636,
            "duration": 90,
            "elevation": 987.0,
            "heart_rate": 86,
            "latitude": 44.67995,
            "longitude": 6.07358,
            "pace": 0.6857142857,
            "power": 243,
            "speed": 5.25,
            "time": "2018-03-13 12:46:15+00:00",
        },
    ]
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_cycling_user_1_segment_0_chart_data() -> List[Dict]:
    return [
        {
            "distance": 0.0,
            "duration": 0,
            "elevation": 998.0,
            "hr": 92,
            "latitude": 44.68095,
            "longitude": 6.07367,
            "power": 0,
            "speed": 0,
            "time": "2018-03-13 12:44:45+00:00",
        },
        {
            "distance": 0.0,
            "duration": 5,
            "elevation": 998.0,
            "hr": 87,
            "latitude": 44.68091,
            "longitude": 6.07367,
            "power": 305,
            "speed": 3.96,
            "time": "2018-03-13 12:44:50+00:00",
        },
        {
            "distance": 0.02,
            "duration": 15,
            "elevation": 994.0,
            "hr": 88,
            "latitude": 44.6808,
            "longitude": 6.07364,
            "power": 326,
            "speed": 4.36,
            "time": "2018-03-13 12:45:00+00:00",
        },
        {
            "distance": 0.02,
            "duration": 20,
            "elevation": 994.0,
            "hr": 90,
            "latitude": 44.68075,
            "longitude": 6.07364,
            "power": 287,
            "speed": 3.61,
            "time": "2018-03-13 12:45:05+00:00",
        },
        {
            "distance": 0.03,
            "duration": 25,
            "elevation": 994.0,
            "hr": 87,
            "latitude": 44.68071,
            "longitude": 6.07364,
            "power": 251,
            "speed": 3.82,
            "time": "2018-03-13 12:45:10+00:00",
        },
        {
            "distance": 0.05,
            "duration": 45,
            "elevation": 993.0,
            "hr": 85,
            "latitude": 44.68049,
            "longitude": 6.07361,
            "power": 248,
            "speed": 4.64,
            "time": "2018-03-13 12:45:30+00:00",
        },
        {
            "distance": 0.09,
            "duration": 70,
            "elevation": 992.0,
            "hr": 86,
            "latitude": 44.68019,
            "longitude": 6.07356,
            "power": 246,
            "speed": 4.45,
            "time": "2018-03-13 12:45:55+00:00",
        },
        {
            "distance": 0.09,
            "duration": 75,
            "elevation": 992.0,
            "hr": 84,
            "latitude": 44.68014,
            "longitude": 6.07355,
            "power": 216,
            "speed": 4.65,
            "time": "2018-03-13 12:46:00+00:00",
        },
        {
            "distance": 0.11,
            "duration": 90,
            "elevation": 987.0,
            "hr": 86,
            "latitude": 44.67995,
            "longitude": 6.07358,
            "power": 243,
            "speed": 5.25,
            "time": "2018-03-13 12:46:15+00:00",
        },
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_0_chart_data_wo_coords(
    workout_cycling_user_1_segment_0_chart_data: List[Dict],
) -> List[Dict]:
    return [
        {
            "distance": data["distance"],
            "duration": data["duration"],
            "elevation": data["elevation"],
            "hr": data["hr"],
            "power": data["power"],
            "speed": data["speed"],
            "time": data["time"],
        }
        for data in workout_cycling_user_1_segment_0_chart_data
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_0_chart_data_wo_hr(
    workout_cycling_user_1_segment_0_chart_data: List[Dict],
) -> List[Dict]:
    return [
        {
            "distance": data["distance"],
            "duration": data["duration"],
            "elevation": data["elevation"],
            "latitude": data["latitude"],
            "longitude": data["longitude"],
            "power": data["power"],
            "speed": data["speed"],
            "time": data["time"],
        }
        for data in workout_cycling_user_1_segment_0_chart_data
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords(
    workout_cycling_user_1_segment_0_chart_data: List[Dict],
) -> List[Dict]:
    return [
        {
            "distance": data["distance"],
            "duration": data["duration"],
            "elevation": data["elevation"],
            "power": data["power"],
            "speed": data["speed"],
            "time": data["time"],
        }
        for data in workout_cycling_user_1_segment_0_chart_data
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_1_coordinates() -> List[List]:
    return [
        [6.07364, 44.67977],
        [6.07367, 44.67972],
        [6.07368, 44.67966],
        [6.0737, 44.67961],
        [6.07377, 44.67938],
        [6.07381, 44.67933],
        [6.07385, 44.67922],
        [6.0739, 44.67911],
        [6.07399, 44.679],
        [6.07402, 44.67896],
        [6.07408, 44.67884],
        [6.07423, 44.67863],
        [6.07425, 44.67858],
        [6.07434, 44.67842],
        [6.07435, 44.67837],
        [6.07442, 44.67822],
    ]


@pytest.fixture()
def workout_cycling_user_1_segment_1_with_coordinates(
    workout_cycling_user_1_with_coordinates: Workout,
    workout_cycling_user_1_segment_1_coordinates: List[List],
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_cycling_user_1_with_coordinates.id,
        workout_uuid=workout_cycling_user_1_with_coordinates.uuid,
    )
    workout_segment.start_date = datetime(
        year=2018,
        month=3,
        day=13,
        hour=12,
        minute=46,
        second=30,
        tzinfo=timezone.utc,
    )
    workout_segment.duration = timedelta(minutes=2, seconds=25)
    workout_segment.moving = workout_segment.duration
    workout_segment.distance = 0.186
    db.session.add(workout_segment)
    workout_segment.store_geometry(
        workout_cycling_user_1_segment_1_coordinates
    )
    workout_segment.points = [
        {
            "cadence": 56,
            "distance": 0.0,
            "duration": 105,
            "elevation": 987.0,
            "heart_rate": 88,
            "latitude": 44.67977,
            "longitude": 6.07364,
            "pace": None,
            "power": 267,
            "speed": 0,
            "time": "2018-03-13 12:46:30+00:00",
        },
        {
            "cadence": 56,
            "distance": 6.051349268478878,
            "duration": 110,
            "elevation": 987.0,
            "heart_rate": 86,
            "latitude": 44.67972,
            "longitude": 6.07367,
            "pace": 0.7826086957,
            "power": 278,
            "speed": 4.6,
            "time": "2018-03-13 12:46:35+00:00",
        },
        {
            "cadence": 55,
            "distance": 12.77725695386378,
            "duration": 115,
            "elevation": 987.0,
            "heart_rate": 83,
            "latitude": 44.67966,
            "longitude": 6.07368,
            "pace": 0.7929515419,
            "power": 290,
            "speed": 4.54,
            "time": "2018-03-13 12:46:40+00:00",
        },
        {
            "cadence": 56,
            "distance": 18.649751790376072,
            "duration": 120,
            "elevation": 986.0,
            "heart_rate": 83,
            "latitude": 44.67961,
            "longitude": 6.0737,
            "pace": 0.8053691275,
            "power": 228,
            "speed": 4.47,
            "time": "2018-03-13 12:46:45+00:00",
        },
        {
            "cadence": 54,
            "distance": 44.84590773920506,
            "duration": 140,
            "elevation": 986.0,
            "heart_rate": 85,
            "latitude": 44.67938,
            "longitude": 6.07377,
            "pace": 0.7725321888,
            "power": 280,
            "speed": 4.66,
            "time": "2018-03-13 12:47:05+00:00",
        },
        {
            "cadence": 56,
            "distance": 51.24939597404716,
            "duration": 145,
            "elevation": 986.0,
            "heart_rate": 86,
            "latitude": 44.67933,
            "longitude": 6.07381,
            "pace": 0.7843137255,
            "power": 269,
            "speed": 4.59,
            "time": "2018-03-13 12:47:10+00:00",
        },
        {
            "cadence": 53,
            "distance": 63.93671950289988,
            "duration": 155,
            "elevation": 985.0,
            "heart_rate": 85,
            "latitude": 44.67922,
            "longitude": 6.07385,
            "pace": 0.7547169811,
            "power": 280,
            "speed": 4.77,
            "time": "2018-03-13 12:47:20+00:00",
        },
        {
            "cadence": 56,
            "distance": 77.74277217988791,
            "duration": 165,
            "elevation": 980.0,
            "heart_rate": 84,
            "latitude": 44.67911,
            "longitude": 6.0739,
            "pace": 0.7142857143,
            "power": 256,
            "speed": 5.04,
            "time": "2018-03-13 12:47:30+00:00",
        },
        {
            "cadence": 55,
            "distance": 91.90940943581896,
            "duration": 175,
            "elevation": 980.0,
            "heart_rate": 86,
            "latitude": 44.679,
            "longitude": 6.07399,
            "pace": 0.823798627,
            "power": 234,
            "speed": 4.37,
            "time": "2018-03-13 12:47:40+00:00",
        },
        {
            "cadence": 55,
            "distance": 96.9558091208821,
            "duration": 180,
            "elevation": 980.0,
            "heart_rate": 83,
            "latitude": 44.67896,
            "longitude": 6.07402,
            "pace": 0.823798627,
            "power": 241,
            "speed": 4.37,
            "time": "2018-03-13 12:47:45+00:00",
        },
        {
            "cadence": 55,
            "distance": 111.16851205741831,
            "duration": 190,
            "elevation": 979.0,
            "heart_rate": 83,
            "latitude": 44.67884,
            "longitude": 6.07408,
            "pace": 0.7317073171,
            "power": 264,
            "speed": 4.92,
            "time": "2018-03-13 12:47:55+00:00",
        },
        {
            "cadence": 54,
            "distance": 137.46418982445846,
            "duration": 210,
            "elevation": 981.0,
            "heart_rate": 82,
            "latitude": 44.67863,
            "longitude": 6.07423,
            "pace": 0.8035714286,
            "power": 256,
            "speed": 4.48,
            "time": "2018-03-13 12:48:15+00:00",
        },
        {
            "cadence": 57,
            "distance": 143.33669224740893,
            "duration": 215,
            "elevation": 980.0,
            "heart_rate": 85,
            "latitude": 44.67858,
            "longitude": 6.07425,
            "pace": 0.814479638,
            "power": 267,
            "speed": 4.42,
            "time": "2018-03-13 12:48:20+00:00",
        },
        {
            "cadence": 57,
            "distance": 162.5457270763049,
            "duration": 230,
            "elevation": 979.0,
            "heart_rate": 84,
            "latitude": 44.67842,
            "longitude": 6.07434,
            "pace": 0.831408776,
            "power": 234,
            "speed": 4.33,
            "time": "2018-03-13 12:48:35+00:00",
        },
        {
            "cadence": 52,
            "distance": 168.16770449996508,
            "duration": 235,
            "elevation": 979.0,
            "heart_rate": 84,
            "latitude": 44.67837,
            "longitude": 6.07435,
            "pace": 0.8591885442,
            "power": 225,
            "speed": 4.19,
            "time": "2018-03-13 12:48:40+00:00",
        },
        {
            "cadence": 50,
            "distance": 186.2099364366852,
            "duration": 250,
            "elevation": 975.0,
            "heart_rate": 81,
            "latitude": 44.67822,
            "longitude": 6.07442,
            "pace": 0.831408776,
            "power": 218,
            "speed": 4.33,
            "time": "2018-03-13 12:48:55+00:00",
        },
    ]
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_cycling_user_1_segment_1_without_elevation(
    workout_cycling_user_1_with_coordinates: Workout,
    workout_cycling_user_1_segment_1_coordinates: List[List],
    workout_cycling_user_1_segment_1_with_coordinates: WorkoutSegment,
) -> WorkoutSegment:
    workout_cycling_user_1_segment_1_with_coordinates.points = [
        {
            "cadence": 56,
            "distance": 0.0,
            "duration": 105,
            "heart_rate": 88,
            "latitude": 44.67977,
            "longitude": 6.07364,
            "pace": None,
            "power": 267,
            "speed": 0,
            "time": "2018-03-13 12:46:30+00:00",
        },
        {
            "cadence": 56,
            "distance": 6.051349268478878,
            "duration": 110,
            "heart_rate": 86,
            "latitude": 44.67972,
            "longitude": 6.07367,
            "pace": 783,
            "power": 278,
            "speed": 4.6,
            "time": "2018-03-13 12:46:35+00:00",
        },
        {
            "cadence": 55,
            "distance": 12.77725695386378,
            "duration": 115,
            "heart_rate": 83,
            "latitude": 44.67966,
            "longitude": 6.07368,
            "pace": 793,
            "power": 290,
            "speed": 4.54,
            "time": "2018-03-13 12:46:40+00:00",
        },
        {
            "cadence": 56,
            "distance": 18.649751790376072,
            "duration": 120,
            "heart_rate": 83,
            "latitude": 44.67961,
            "longitude": 6.0737,
            "pace": 805,
            "power": 228,
            "speed": 4.47,
            "time": "2018-03-13 12:46:45+00:00",
        },
        {
            "cadence": 54,
            "distance": 44.84590773920506,
            "duration": 140,
            "heart_rate": 85,
            "latitude": 44.67938,
            "longitude": 6.07377,
            "pace": 773,
            "power": 280,
            "speed": 4.66,
            "time": "2018-03-13 12:47:05+00:00",
        },
        {
            "cadence": 56,
            "distance": 51.24939597404716,
            "duration": 145,
            "heart_rate": 86,
            "latitude": 44.67933,
            "longitude": 6.07381,
            "pace": 784,
            "power": 269,
            "speed": 4.59,
            "time": "2018-03-13 12:47:10+00:00",
        },
        {
            "cadence": 53,
            "distance": 63.93671950289988,
            "duration": 155,
            "heart_rate": 85,
            "latitude": 44.67922,
            "longitude": 6.07385,
            "pace": 755,
            "power": 280,
            "speed": 4.77,
            "time": "2018-03-13 12:47:20+00:00",
        },
        {
            "cadence": 56,
            "distance": 77.74277217988791,
            "duration": 165,
            "heart_rate": 84,
            "latitude": 44.67911,
            "longitude": 6.0739,
            "pace": 714,
            "power": 256,
            "speed": 5.04,
            "time": "2018-03-13 12:47:30+00:00",
        },
        {
            "cadence": 55,
            "distance": 91.90940943581896,
            "duration": 175,
            "heart_rate": 86,
            "latitude": 44.679,
            "longitude": 6.07399,
            "pace": 824,
            "power": 234,
            "speed": 4.37,
            "time": "2018-03-13 12:47:40+00:00",
        },
        {
            "cadence": 55,
            "distance": 96.9558091208821,
            "duration": 180,
            "heart_rate": 83,
            "latitude": 44.67896,
            "longitude": 6.07402,
            "pace": 824,
            "power": 241,
            "speed": 4.37,
            "time": "2018-03-13 12:47:45+00:00",
        },
        {
            "cadence": 55,
            "distance": 111.16851205741831,
            "duration": 190,
            "heart_rate": 83,
            "latitude": 44.67884,
            "longitude": 6.07408,
            "pace": 732,
            "power": 264,
            "speed": 4.92,
            "time": "2018-03-13 12:47:55+00:00",
        },
        {
            "cadence": 54,
            "distance": 137.46418982445846,
            "duration": 210,
            "heart_rate": 82,
            "latitude": 44.67863,
            "longitude": 6.07423,
            "pace": 804,
            "power": 256,
            "speed": 4.48,
            "time": "2018-03-13 12:48:15+00:00",
        },
        {
            "cadence": 57,
            "distance": 143.33669224740893,
            "duration": 215,
            "heart_rate": 85,
            "latitude": 44.67858,
            "longitude": 6.07425,
            "pace": 814,
            "power": 267,
            "speed": 4.42,
            "time": "2018-03-13 12:48:20+00:00",
        },
        {
            "cadence": 57,
            "distance": 162.5457270763049,
            "duration": 230,
            "heart_rate": 84,
            "latitude": 44.67842,
            "longitude": 6.07434,
            "pace": "00:13:51",
            "power": 234,
            "speed": 4.33,
            "time": "2018-03-13 12:48:35+00:00",
        },
        {
            "cadence": 52,
            "distance": 168.16770449996508,
            "duration": 235,
            "heart_rate": 84,
            "latitude": 44.67837,
            "longitude": 6.07435,
            "pace": "00:14:19",
            "power": 225,
            "speed": 4.19,
            "time": "2018-03-13 12:48:40+00:00",
        },
        {
            "cadence": 50,
            "distance": 186.2099364366852,
            "duration": 250,
            "heart_rate": 81,
            "latitude": 44.67822,
            "longitude": 6.07442,
            "pace": "00:13:51",
            "power": 218,
            "speed": 4.33,
            "time": "2018-03-13 12:48:55+00:00",
        },
    ]
    db.session.commit()
    return workout_cycling_user_1_segment_1_with_coordinates


@pytest.fixture()
def workout_cycling_user_1_segment_2(
    workout_cycling_user_1: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_cycling_user_1.id,
        workout_uuid=workout_cycling_user_1.uuid,
    )
    workout_segment.start_date = datetime(
        year=2018,
        month=3,
        day=13,
        hour=12,
        minute=43,
        second=00,
        tzinfo=timezone.utc,
    )
    workout_segment.duration = timedelta(seconds=3000)
    workout_segment.moving = workout_segment.duration
    workout_segment.distance = 2
    db.session.add(workout_segment)
    db.session.commit()
    return workout_segment


@pytest.fixture()
def another_workout_cycling_user_1(
    user_1: "User", sport_1_cycling: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Mon, 01 Jan 2024 00:00:00 GMT'
        workout_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
        distance=18,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture
def workout_virtual_cycling_user_1(
    user_1: "User", sport_12_virtual_cycling: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_12_virtual_cycling.id,
        # workout_date: 'Mon, 01 Jan 2018 00:00:00 GMT'
        workout_date=datetime(2018, 1, 1, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture
def workout_virtual_cycling_user_1_segment(
    workout_virtual_cycling_user_1: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_virtual_cycling_user_1.id,
        workout_uuid=workout_virtual_cycling_user_1.uuid,
    )
    workout_segment.start_date = workout_virtual_cycling_user_1.workout_date
    workout_segment.duration = workout_virtual_cycling_user_1.duration
    workout_segment.distance = workout_virtual_cycling_user_1.distance
    update_workout(workout_segment)
    db.session.add(workout_segment)
    workout_virtual_cycling_user_1.original_file = "workouts/1/example.tcx"
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_running_user_1(
    user_1: "User", sport_2_running: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_2_running.id,
        # workout_date: 'Mon, 02 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 2, tzinfo=timezone.utc),
        distance=12,
        duration=timedelta(seconds=6000),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_running_user_1_segment(
    workout_running_user_1: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_running_user_1.id,
        workout_uuid=workout_running_user_1.uuid,
    )
    workout_segment.start_date = workout_running_user_1.workout_date
    workout_segment.duration = workout_running_user_1.duration
    workout_segment.distance = workout_running_user_1.distance
    update_workout(workout_segment)
    db.session.add(workout_segment)
    workout_running_user_1.original_file = "workouts/1/example.tcx"
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_running_user_1_with_coordinates(
    user_1: "User", sport_2_running: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_2_running.id,
        # workout_date: 'Mon, 02 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 2, tzinfo=timezone.utc),
        distance=12,
        duration=timedelta(seconds=6000),
    )
    update_workout(workout)
    db.session.add(workout)
    workout.original_file = "workouts/2/example.tcx"
    workout.store_start_point_geometry([6.07364, 44.67977])
    db.session.commit()
    return workout


@pytest.fixture()
def workout_running_user_1_segment_with_coordinates(
    workout_running_user_1_with_coordinates: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_running_user_1_with_coordinates.id,
        workout_uuid=workout_running_user_1_with_coordinates.uuid,
    )
    workout_segment.start_date = (
        workout_running_user_1_with_coordinates.workout_date
    )
    workout_segment.duration = workout_running_user_1_with_coordinates.duration
    workout_segment.distance = workout_running_user_1_with_coordinates.distance
    update_workout(workout_segment)
    db.session.add(workout_segment)
    workout_segment.store_geometry(
        [
            [6.07364, 44.67977],
            [6.07367, 44.67972],
            [6.07368, 44.67966],
            [6.0737, 44.67961],
        ]
    )
    db.session.commit()
    return workout_segment


@pytest.fixture()
def workout_running_2_user_1(
    user_1: "User", sport_2_running: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_2_running.id,
        # workout_date: 'Mon, 10 Jun 2020 00:00:00 GMT'
        workout_date=datetime(2020, 6, 10, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=6000),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_paragliding_user_1(
    user_1: "User", sport_4_paragliding: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_4_paragliding.id,
        # workout_date: 'Mon, 02 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 2, tzinfo=timezone.utc),
        distance=12,
        duration=timedelta(seconds=6000),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_outdoor_tennis_user_1(
    user_1: "User", sport_5_outdoor_tennis: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_5_outdoor_tennis.id,
        # workout_date: 'Mon, 02 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 2, tzinfo=timezone.utc),
        distance=2.5,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_outdoor_tennis_user_1_with_elevation_data(
    user_1: "User",
    sport_5_outdoor_tennis: "Sport",
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_5_outdoor_tennis.id,
        # workout_date: 'Mon, 02 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 2, tzinfo=timezone.utc),
        distance=2.5,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    workout.ascent = 2
    workout.descent = -2
    workout.max_alt = 260
    workout.min_alt = 260
    workout.map = random_string()
    workout.original_file = random_string()
    workout.bounds = [1.0, 2.0, 3.0, 4.0]
    workout.pauses = timedelta(minutes=15)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_hiking_user_1(
    user_1: "User",
    sport_6_hiking: "Sport",
) -> Workout:
    workout = Workout(
        user_id=user_1.id,
        sport_id=sport_6_hiking.id,
        # workout_date: 'Mon, 09 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 9, tzinfo=timezone.utc),
        distance=4.5,
        duration=timedelta(seconds=3600),
    )
    workout.ascent = 350
    workout.descent = 340
    workout.max_alt = 2600
    workout.min_alt = 950
    workout.pauses = timedelta(minutes=15)
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_swimrun_user_1_with_coordinates(
    sport_10_swimrun: "Sport",
    workout_cycling_user_1_with_coordinates: "Workout",
) -> Workout:
    workout = duplicate_row(
        workout_cycling_user_1_with_coordinates,
        init_cols={
            "user_id": workout_cycling_user_1_with_coordinates.user_id,
            "sport_id": sport_10_swimrun.id,
            "workout_date": (
                workout_cycling_user_1_with_coordinates.workout_date
                + timedelta(hours=1)
            ),
        },
        updated_cols={
            "sport_id": sport_10_swimrun.id,
        },
    )
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_swimrun_user_1_segment_0_with_coordinates(
    user_1: "User",
    sport_8_trail: "Sport",
    workout_swimrun_user_1_with_coordinates: "Workout",
    workout_cycling_user_1_segment_0_with_coordinates: "WorkoutSegment",
) -> WorkoutSegment:
    init_cols = {
        "workout_id": workout_swimrun_user_1_with_coordinates.id,
        "workout_uuid": workout_swimrun_user_1_with_coordinates.uuid,
    }
    segment = duplicate_row(
        workout_cycling_user_1_segment_0_with_coordinates,
        init_cols=init_cols,
        updated_cols={
            **init_cols,
            "sport_id": sport_8_trail.id,
            "start_date": datetime(2018, 3, 13, 1, tzinfo=timezone.utc),
        },
    )
    db.session.add(segment)
    db.session.commit()
    return segment


@pytest.fixture()
def workout_triathlon_user_1_with_coordinates(
    sport_11_triathlon: "Sport",
    workout_cycling_user_1_with_coordinates: "Workout",
) -> Workout:
    workout = duplicate_row(
        workout_cycling_user_1_with_coordinates,
        init_cols={
            "user_id": workout_cycling_user_1_with_coordinates.user_id,
            "sport_id": sport_11_triathlon.id,
            "workout_date": (
                workout_cycling_user_1_with_coordinates.workout_date
                + timedelta(hours=1)
            ),
        },
        updated_cols={
            "sport_id": sport_11_triathlon.id,
        },
    )
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_triathlon_user_1_segment_0_with_coordinates(
    user_1: "User",
    sport_9_open_water_swimming: "Sport",
    workout_triathlon_user_1_with_coordinates: "Workout",
    workout_cycling_user_1_segment_0_with_coordinates: "WorkoutSegment",
) -> WorkoutSegment:
    init_cols = {
        "workout_id": workout_triathlon_user_1_with_coordinates.id,
        "workout_uuid": workout_triathlon_user_1_with_coordinates.uuid,
    }
    segment = duplicate_row(
        workout_cycling_user_1_segment_0_with_coordinates,
        init_cols=init_cols,
        updated_cols={
            **init_cols,
            "sport_id": sport_9_open_water_swimming.id,
            "start_date": datetime(2018, 3, 13, 1, tzinfo=timezone.utc),
        },
    )
    db.session.add(segment)
    db.session.flush()
    update_workout_totals(workout_triathlon_user_1_with_coordinates)
    db.session.commit()
    return segment


@pytest.fixture()
def workout_triathlon_user_1_segment_1_with_coordinates(
    user_1: "User",
    sport_1_cycling: "Sport",
    workout_triathlon_user_1_with_coordinates: "Workout",
    workout_cycling_user_1_segment_1_with_coordinates: "WorkoutSegment",
) -> WorkoutSegment:
    init_cols = {
        "workout_id": workout_triathlon_user_1_with_coordinates.id,
        "workout_uuid": workout_triathlon_user_1_with_coordinates.uuid,
    }
    segment = duplicate_row(
        workout_cycling_user_1_segment_1_with_coordinates,
        init_cols=init_cols,
        updated_cols={
            **init_cols,
            "sport_id": sport_1_cycling.id,
            "start_date": datetime(2018, 3, 13, 2, tzinfo=timezone.utc),
        },
    )
    db.session.add(segment)
    db.session.flush()
    update_workout(segment)
    update_workout_totals(workout_triathlon_user_1_with_coordinates)
    db.session.commit()
    return segment


@pytest.fixture()
def seven_workouts_user_1(
    user_1: "User", sport_1_cycling: "Sport"
) -> List[Workout]:
    workouts = []
    workout_1 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Sun, 2 Apr 2017 22:00:00 GMT'
        workout_date=datetime(2017, 4, 2, 22, tzinfo=timezone.utc),
        distance=5,
        duration=timedelta(seconds=1024),
    )
    workout_1.title = "Workout 1 of 7"
    update_workout(workout_1)
    workout_1.ascent = 120
    workout_1.descent = 200
    workout_1.calories = 121
    db.session.add(workout_1)
    db.session.flush()
    workouts.append(workout_1)

    workout_2 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Sun, 31 Dec 2017 23:00:00 GMT'
        workout_date=datetime(2017, 12, 31, 23, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=3456),
    )
    workout_2.title = "Workout 2 of 7"
    update_workout(workout_2)
    workout_2.ascent = 100
    workout_2.descent = 80
    db.session.add(workout_2)
    db.session.flush()
    workouts.append(workout_2)

    workout_3 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Mon, 01 Jan 2018 00:00:00 GMT'
        workout_date=datetime(2018, 1, 1, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=1024),
    )
    workout_3.title = "Workout 3 of 7"
    update_workout(workout_3)
    workout_3.ascent = 80
    workout_3.descent = 100
    db.session.add(workout_3)
    db.session.flush()
    workouts.append(workout_3)

    workout_4 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Fri, 23 Feb 2018 10:00:00 GMT'
        workout_date=datetime(2018, 2, 23, 10, tzinfo=timezone.utc),
        distance=1,
        duration=timedelta(seconds=600),
    )
    workout_4.title = "Workout 4 of 7"
    update_workout(workout_4)
    workout_4.ascent = 120
    workout_4.descent = 180
    workout_4.calories = 150
    db.session.add(workout_4)
    db.session.flush()
    workouts.append(workout_4)

    workout_5 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Fri, 23 Feb 2018 00:00:00 GMT'
        workout_date=datetime(2018, 2, 23, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=1000),
    )
    workout_5.title = "Workout 5 of 7"
    update_workout(workout_5)
    workout_5.ascent = 100
    workout_5.descent = 200
    workout_5.calories = 200
    db.session.add(workout_5)
    db.session.flush()
    workouts.append(workout_5)

    workout_6 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Sun, 01 Apr 2018 00:00:00 GMT'
        workout_date=datetime(2018, 4, 1, tzinfo=timezone.utc),
        distance=8,
        duration=timedelta(seconds=6000),
    )
    workout_6.title = "Workout 6 of 7"
    update_workout(workout_6)
    workout_6.ascent = 40
    workout_6.descent = 20
    db.session.add(workout_6)
    db.session.flush()
    workouts.append(workout_6)

    distance = 10
    workout_7 = Workout(
        user_id=user_1.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Wed, 09 May 2018 00:00:00 GMT'
        workout_date=datetime(2018, 5, 9, tzinfo=timezone.utc),
        distance=distance,
        duration=timedelta(seconds=3600),
    )
    workout_7.title = "Workout 7 of 7"
    workout_7.moving = timedelta(seconds=3000)
    workout_7.ave_speed = float(distance) / (workout_7.moving.seconds / 3600)
    workout_7.max_speed = workout_7.ave_speed + 5
    db.session.add(workout_7)
    db.session.commit()
    workouts.append(workout_7)

    return workouts


@pytest.fixture()
def three_workouts_2025_user_1(
    user_1: "User", sport_1_cycling: "Sport"
) -> List[Workout]:
    workouts = []
    for workout_date in [
        datetime(2025, 1, 1, tzinfo=timezone.utc),
        datetime(2025, 1, 5, tzinfo=timezone.utc),
        datetime(2025, 1, 6, tzinfo=timezone.utc),
    ]:
        workout = Workout(
            user_id=user_1.id,
            sport_id=sport_1_cycling.id,
            workout_date=workout_date,
            distance=20,
            duration=timedelta(seconds=3600),
        )
        update_workout(workout)
        db.session.add(workout)
        workouts.append(workout)
        db.session.flush()
    db.session.commit()
    return workouts


@pytest.fixture()
def workout_cycling_user_2(
    user_2: "User", sport_1_cycling: "Sport"
) -> Workout:
    workout = Workout(
        user_id=user_2.id,
        sport_id=sport_1_cycling.id,
        # workout_date: 'Tue, 23 Jan 2018 00:00:00 GMT'
        workout_date=datetime(2018, 1, 23, tzinfo=timezone.utc),
        distance=15,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def workout_cycling_user_2_segment(
    workout_cycling_user_2: Workout,
) -> WorkoutSegment:
    workout_segment = WorkoutSegment(
        workout_id=workout_cycling_user_2.id,
        workout_uuid=workout_cycling_user_2.uuid,
    )

    workout_segment.start_date = workout_cycling_user_2.workout_date
    workout_segment.duration = workout_cycling_user_2.duration
    workout_segment.distance = workout_cycling_user_2.distance
    update_workout(workout_segment)
    db.session.add(workout_segment)
    workout_cycling_user_2.original_file = "workouts/1/example.tcx"
    db.session.commit()
    return workout_segment


@pytest.fixture()
def multi_sports_totals(
    sport_8_trail: "Sport", sport_9_open_water_swimming: "Sport"
) -> List[Dict]:
    return [
        {
            "workout_id": "QpNLkvkf6uemJuv5Uf9pp5",
            "segment_id": "Kb6PPUCyCPpZKwGrUeBLy3",
            "sport_id": sport_8_trail.id,
            "duration": timedelta(seconds=906),
            "pauses": timedelta(seconds=43),
            "moving": timedelta(seconds=863),
            "distance": 2.338,
            "min_alt": 6.8,
            "max_alt": 13.0,
            "descent": 12.0,
            "ascent": 13.0,
            "max_speed": 11.59,
            "ave_speed": 9.75,
            "ave_cadence": None,
            "max_cadence": None,
            "ave_hr": 166,
            "max_hr": 173,
            "ave_power": None,
            "max_power": None,
            "ave_pace": timedelta(seconds=369),
            "best_pace": timedelta(seconds=311),
            "calories": 145,
            "is_transition": False,
            "segment_number": 1,
        },
        {
            "workout_id": "QpNLkvkf6uemJuv5Uf9pp5",
            "segment_id": "42UktHmiNuFA3QgE6H82m5",
            "sport_id": sport_9_open_water_swimming.id,
            "duration": timedelta(seconds=549),
            "pauses": timedelta(0),
            "moving": timedelta(seconds=549),
            "distance": 0.451,
            "min_alt": None,
            "max_alt": None,
            "descent": None,
            "ascent": None,
            "max_speed": 4.86,
            "ave_speed": 2.96,
            "ave_cadence": None,
            "max_cadence": None,
            "ave_hr": 136,
            "max_hr": 160,
            "ave_power": None,
            "max_power": None,
            "ave_pace": timedelta(seconds=1218),
            "best_pace": timedelta(seconds=741),
            "calories": 125,
            "is_transition": False,
            "segment_number": 3,
        },
        {
            "workout_id": "QpNLkvkf6uemJuv5Uf9pp5",
            "segment_id": "KEr4rYeisyKgeEV5Yss2Dr",
            "sport_id": sport_8_trail.id,
            "duration": timedelta(seconds=1093),
            "pauses": timedelta(seconds=5),
            "moving": timedelta(seconds=1087),
            "distance": 2.796,
            "min_alt": 15.8,
            "max_alt": 19.0,
            "descent": 13.0,
            "ascent": 17.0,
            "max_speed": 10.62,
            "ave_speed": 9.26,
            "ave_cadence": None,
            "max_cadence": None,
            "ave_hr": 157,
            "max_hr": 165,
            "ave_power": None,
            "max_power": None,
            "ave_pace": timedelta(seconds=389),
            "best_pace": timedelta(seconds=339),
            "calories": 154,
            "is_transition": False,
            "segment_number": 5,
        },
    ]


@pytest.fixture()
def remote_cycling_workout(remote_user: "User") -> "Workout":
    workout = Workout(
        user_id=remote_user.id,
        sport_id=1,
        workout_date=datetime(2022, 1, 1, tzinfo=timezone.utc),
        distance=10,
        duration=timedelta(seconds=3600),
    )
    update_workout(workout)
    remote_domain = remote_user.actor.domain.name
    remote_id = random_short_id()
    workout.ap_id = (
        f"https://{remote_domain}/federation/user/{remote_user.username}/"
        f"workouts/{remote_id}"
    )
    workout.remote_url = f"https://{remote_domain}/workouts/{remote_id}"
    db.session.add(workout)
    db.session.commit()
    return workout


@pytest.fixture()
def gpx_track_points_without_elevations() -> List["GPXTrackPoint"]:
    return [
        GPXTrackPoint(latitude=44.68095, longitude=6.07367),
        GPXTrackPoint(latitude=44.68091, longitude=6.07367),
        GPXTrackPoint(latitude=44.6808, longitude=6.07364),
        GPXTrackPoint(latitude=44.68075, longitude=6.07364),
        GPXTrackPoint(latitude=44.68071, longitude=6.07364),
        GPXTrackPoint(latitude=44.68049, longitude=6.07361),
        GPXTrackPoint(latitude=44.68019, longitude=6.07356),
        GPXTrackPoint(latitude=44.68014, longitude=6.07355),
        GPXTrackPoint(latitude=44.67995, longitude=6.07358),
    ]


track_points_part_1_coordinates = [
    (6.07367, 44.68095),
    (6.07367, 44.68091),
    (6.07364, 44.6808),
    (6.07364, 44.68075),
    (6.07364, 44.68071),
    (6.07361, 44.68049),
    (6.07356, 44.68019),
    (6.07355, 44.68014),
    (6.07358, 44.67995),
]
track_points_part_2_coordinates = [
    (6.07364, 44.67977),
    (6.07367, 44.67972),
    (6.07368, 44.67966),
    (6.0737, 44.67961),
    (6.07377, 44.67938),
    (6.07381, 44.67933),
    (6.07385, 44.67922),
    (6.0739, 44.67911),
    (6.07399, 44.679),
    (6.07402, 44.67896),
    (6.07408, 44.67884),
    (6.07423, 44.67863),
    (6.07425, 44.67858),
    (6.07434, 44.67842),
    (6.07435, 44.67837),
    (6.07442, 44.67822),
]


track_points_part_1 = """
           <trkpt lat="44.68095" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:45Z</time>
           </trkpt>
           <trkpt lat="44.68091" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:50Z</time>
           </trkpt>
           <trkpt lat="44.6808" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:00Z</time>
           </trkpt>
           <trkpt lat="44.68075" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:05Z</time>
           </trkpt>
           <trkpt lat="44.68071" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:10Z</time>
           </trkpt>
           <trkpt lat="44.68049" lon="6.07361">
             <ele>993</ele>
             <time>2018-03-13T12:45:30Z</time>
           </trkpt>
           <trkpt lat="44.68019" lon="6.07356">
             <ele>992</ele>
             <time>2018-03-13T12:45:55Z</time>
           </trkpt>
           <trkpt lat="44.68014" lon="6.07355">
             <ele>992</ele>
             <time>2018-03-13T12:46:00Z</time>
           </trkpt>
           <trkpt lat="44.67995" lon="6.07358">
             <ele>987</ele>
             <time>2018-03-13T12:46:15Z</time>
           </trkpt>
"""
track_points_part_2 = """
           <trkpt lat="44.67977" lon="6.07364">
             <ele>987</ele>
             <time>2018-03-13T12:46:30Z</time>
           </trkpt>
           <trkpt lat="44.67972" lon="6.07367">
             <ele>987</ele>
             <time>2018-03-13T12:46:35Z</time>
           </trkpt>
           <trkpt lat="44.67966" lon="6.07368">
             <ele>987</ele>
             <time>2018-03-13T12:46:40Z</time>
           </trkpt>
           <trkpt lat="44.67961" lon="6.0737">
             <ele>986</ele>
             <time>2018-03-13T12:46:45Z</time>
           </trkpt>
           <trkpt lat="44.67938" lon="6.07377">
             <ele>986</ele>
             <time>2018-03-13T12:47:05Z</time>
           </trkpt>
           <trkpt lat="44.67933" lon="6.07381">
             <ele>986</ele>
             <time>2018-03-13T12:47:10Z</time>
           </trkpt>
           <trkpt lat="44.67922" lon="6.07385">
             <ele>985</ele>
             <time>2018-03-13T12:47:20Z</time>
           </trkpt>
           <trkpt lat="44.67911" lon="6.0739">
             <ele>980</ele>
             <time>2018-03-13T12:47:30Z</time>
           </trkpt>
           <trkpt lat="44.679" lon="6.07399">
             <ele>980</ele>
             <time>2018-03-13T12:47:40Z</time>
           </trkpt>
           <trkpt lat="44.67896" lon="6.07402">
             <ele>980</ele>
             <time>2018-03-13T12:47:45Z</time>
           </trkpt>
           <trkpt lat="44.67884" lon="6.07408">
             <ele>979</ele>
             <time>2018-03-13T12:47:55Z</time>
           </trkpt>
           <trkpt lat="44.67863" lon="6.07423">
             <ele>981</ele>
             <time>2018-03-13T12:48:15Z</time>
           </trkpt>
           <trkpt lat="44.67858" lon="6.07425">
             <ele>980</ele>
             <time>2018-03-13T12:48:20Z</time>
           </trkpt>
           <trkpt lat="44.67842" lon="6.07434">
             <ele>979</ele>
             <time>2018-03-13T12:48:35Z</time>
           </trkpt>
           <trkpt lat="44.67837" lon="6.07435">
             <ele>979</ele>
             <time>2018-03-13T12:48:40Z</time>
           </trkpt>
           <trkpt lat="44.67822" lon="6.07442">
             <ele>975</ele>
             <time>2018-03-13T12:48:55Z</time>
           </trkpt>
"""


@pytest.fixture()
def gpx_file() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def short_gpx_file() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
"""
        + track_points_part_1
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def osmand_gpx_file() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<gpx 
  version="1.1"
  creator="OsmAnd+ 5.2.13"
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:osmand="https://osmand.net/docs/technical/osmand-file-formats/osmand-gpx"
  xmlns:gpxtpx="https://www8.garmin.com/xmlschemas/TrackPointExtensionv1.xsd"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1 https://www.topografix.com/GPX/1/1/gpx.xsd"
>
  <metadata>
    <name>2018-03-13_13-12_Tue</name>
    <time>2018-03-13T12:44:45Z</time>
    <extensions>
      <osmand:activity>hiking</osmand:activity>
    </extensions>
  </metadata>
  <trk>
    <name>just a workout</name>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
  <extensions>
    <osmand:show_arrows>false</osmand:show_arrows>
    <osmand:show_start_finish>true</osmand:show_start_finish>
    <osmand:split_interval>0.0</osmand:split_interval>
    <osmand:split_type>no_split</osmand:split_type>
    <osmand:line_3d_visualization_by_type>none</osmand:line_3d_visualization_by_type>
    <osmand:line_3d_visualization_wall_color_type>none</osmand:line_3d_visualization_wall_color_type>
    <osmand:line_3d_visualization_position_type>top</osmand:line_3d_visualization_position_type>
    <osmand:vertical_exaggeration_scale>1.0</osmand:vertical_exaggeration_scale>
    <osmand:elevation_meters>1000.0</osmand:elevation_meters>
    <osmand:width></osmand:width>
    <osmand:coloring_type>solid</osmand:coloring_type>
  </extensions>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_with_calories() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd"
  version="1.1"
  creator="vívoactive"
>
  <trk>
    <extensions>
      <gpxtrkx:TrackStatsExtension xmlns:gpxtrkx="http://www.garmin.com/xmlschemas/TrackStatsExtension/v1">
        <gpxtrkx:Calories>86</gpxtrkx:Calories>
      </gpxtrkx:TrackStatsExtension>
    </extensions>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_wo_name() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
    <trk>
      <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
       </trkseg>
    </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_with_description() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <desc>this is workout description</desc>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_with_empty_description() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <desc></desc>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_with_offset() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T13:44:45+01:00</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T13:44:50+01:00</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:00+01:00</time>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:05+01:00</time>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:10+01:00</time>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T13:45:30+01:00</time>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T13:45:55+01:00</time>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T13:46:00+01:00</time>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T13:46:15+01:00</time>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T13:46:30+01:00</time>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T13:46:35+01:00</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T13:46:40+01:00</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T13:46:45+01:00</time>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T13:47:05+01:00</time>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T13:47:10+01:00</time>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T13:47:20+01:00</time>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T13:47:30+01:00</time>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T13:47:40+01:00</time>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T13:47:45+01:00</time>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T13:47:55+01:00</time>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T13:48:15+01:00</time>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T13:48:20+01:00</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T13:48:35+01:00</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T13:48:40+01:00</time>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T13:48:55+01:00</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_microseconds() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T13:44:45.787Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T13:44:50.912Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:00.895Z</time>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:05.894Z</time>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T13:45:10.875Z</time>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T13:45:30.834Z</time>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T13:45:55.887Z</time>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T13:46:00.898Z</time>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T13:46:15.904Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T13:46:30.883Z</time>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T13:46:35.899Z</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T13:46:40.909Z</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T13:46:45.889Z</time>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T13:47:05.884Z</time>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T13:47:10.918Z</time>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T13:47:20.903Z</time>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T13:47:30.917Z</time>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T13:47:40.902Z</time>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T13:47:45.918Z</time>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T13:47:55.909Z</time>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T13:48:15.922Z</time>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T13:48:20.916Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T13:48:35.889Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T13:48:40.911Z</time>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T13:48:55.891Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_gpxtpx_extensions() -> str:
    return """<gpx
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  creator="Garmin Connect"
  version="1.1"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1
  http://www.topografix.com/GPX/11.xsd"
>
<metadata>
<link href="connect.garmin.com">
<text>Garmin Connect</text>
</link>
<time>2017-06-07T12:55:10.000Z</time>
</metadata>
<trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>92</gpxtpx:hr>
            <gpxtpx:cad>0</gpxtpx:cad>
            <gpxtpx:power>0</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:cad>50</gpxtpx:cad>
            <gpxtpx:power>305</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:cad>51</gpxtpx:cad>
            <gpxtpx:power>326</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:05Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>90</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:power>287</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:10Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:power>251</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T12:45:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:power>248</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T12:45:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:power>246</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T12:46:00Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:power>216</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T12:46:15Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:power>243</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T12:46:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:power>267</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:35Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:power>278</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T12:46:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:power>290</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T12:46:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:power>228</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T12:47:05Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:power>280</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T12:47:10Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:power>269</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T12:47:20Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:power>280</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T12:47:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:power>256</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T12:47:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:power>234</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T12:47:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:power>241</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T12:47:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:power>264</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T12:48:15Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>82</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:power>256</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:48:20Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>57</gpxtpx:cad>
            <gpxtpx:power>267</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:48:35Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>57</gpxtpx:cad>
            <gpxtpx:power>234</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:48:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>52</gpxtpx:cad>
            <gpxtpx:power>225</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T12:48:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>81</gpxtpx:hr>
            <gpxtpx:cad>50</gpxtpx:cad>
            <gpxtpx:power>218</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_cadence_float_value(
    gpx_file_with_gpxtpx_extensions: str,
) -> str:
    return gpx_file_with_gpxtpx_extensions.replace(
        "</gpxtpx:cad>", ".0</gpxtpx:cad>"
    )


@pytest.fixture()
def gpx_file_with_cadence_zero_values(
    gpx_file_with_gpxtpx_extensions: str,
) -> str:
    regex = re.compile("<gpxtpx:cad>(.*)</gpxtpx:cad>")
    return regex.sub(
        "<gpxtpx:cad>0.0</gpxtpx:cad>", gpx_file_with_gpxtpx_extensions
    )


@pytest.fixture()
def gpx_file_with_gpxtpx_extensions_and_power() -> str:
    return """<gpx
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  creator="Garmin Connect"
  version="1.1"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1
  http://www.topografix.com/GPX/11.xsd"
>
<metadata>
<link href="connect.garmin.com">
<text>Garmin Connect</text>
</link>
<time>2017-06-07T12:55:10.000Z</time>
</metadata>
<trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:45Z</time>
        <extensions>
          <power>0</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>92</gpxtpx:hr>
            <gpxtpx:cad>0</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
        <extensions>
          <power>305</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:cad>50</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
        <extensions>
          <power>326</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:cad>51</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:05Z</time>
        <extensions>
          <power>287</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>90</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:10Z</time>
        <extensions>
          <power>251</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T12:45:30Z</time>
        <extensions>
          <power>248</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T12:45:55Z</time>
        <extensions>
          <power>246</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T12:46:00Z</time>
        <extensions>
          <power>216</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T12:46:15Z</time>
        <extensions>
          <power>243</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T12:46:30Z</time>
        <extensions>
          <power>267</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:35Z</time>
        <extensions>
          <power>278</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T12:46:40Z</time>
        <extensions>
          <power>290</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T12:46:45Z</time>
        <extensions>
          <power>228</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T12:47:05Z</time>
        <extensions>
          <power>280</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T12:47:10Z</time>
        <extensions>
          <power>269</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T12:47:20Z</time>
        <extensions>
          <power>280</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>53</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T12:47:30Z</time>
        <extensions>
          <power>256</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>56</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T12:47:40Z</time>
        <extensions>
          <power>234</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T12:47:45Z</time>
        <extensions>
          <power>241</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T12:47:55Z</time>
        <extensions>
          <power>264</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:cad>55</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T12:48:15Z</time>
        <extensions>
          <power>256</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>82</gpxtpx:hr>
            <gpxtpx:cad>54</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:48:20Z</time>
        <extensions>
          <power>267</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:cad>57</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:48:35Z</time>
        <extensions>
          <power>234</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>57</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:48:40Z</time>
        <extensions>
          <power>225</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:cad>52</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T12:48:55Z</time>
        <extensions>
          <power>218</power>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:hr>81</gpxtpx:hr>
            <gpxtpx:cad>50</gpxtpx:cad>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_ns3_extensions() -> str:
    return """<gpx
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:ns3="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:ns2="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  creator="Garmin Connect"
  version="1.1"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1
  http://www.topografix.com/GPX/11.xsd"
>
<metadata>
<link href="connect.garmin.com">
<text>Garmin Connect</text>
</link>
<time>2017-06-07T12:55:10.000Z</time>
</metadata>
<trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:45Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>92</ns3:hr>
            <ns3:cad>0</ns3:cad>
            <ns3:power>0</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>87</ns3:hr>
            <ns3:cad>50</ns3:cad>
            <ns3:power>305</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>88</ns3:hr>
            <ns3:cad>51</ns3:cad>
            <ns3:power>326</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:05Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>90</ns3:hr>
            <ns3:cad>54</ns3:cad>
            <ns3:power>287</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:10Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>87</ns3:hr>
            <ns3:cad>53</ns3:cad>
            <ns3:power>251</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T12:45:30Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>85</ns3:hr>
            <ns3:cad>54</ns3:cad>
            <ns3:power>248</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T12:45:55Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>86</ns3:hr>
            <ns3:cad>54</ns3:cad>
            <ns3:power>246</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T12:46:00Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>84</ns3:hr>
            <ns3:cad>55</ns3:cad>
            <ns3:power>216</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T12:46:15Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>86</ns3:hr>
            <ns3:cad>53</ns3:cad>
            <ns3:power>243</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T12:46:30Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>88</ns3:hr>
            <ns3:cad>56</ns3:cad>
            <ns3:power>267</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:35Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>86</ns3:hr>
            <ns3:cad>56</ns3:cad>
            <ns3:power>278</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T12:46:40Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>83</ns3:hr>
            <ns3:cad>55</ns3:cad>
            <ns3:power>290</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T12:46:45Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>83</ns3:hr>
            <ns3:cad>56</ns3:cad>
            <ns3:power>228</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T12:47:05Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>85</ns3:hr>
            <ns3:cad>54</ns3:cad>
            <ns3:power>280</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T12:47:10Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>86</ns3:hr>
            <ns3:cad>56</ns3:cad>
            <ns3:power>269</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T12:47:20Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>85</ns3:hr>
            <ns3:cad>53</ns3:cad>
            <ns3:power>280</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T12:47:30Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>84</ns3:hr>
            <ns3:cad>56</ns3:cad>
            <ns3:power>256</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T12:47:40Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>86</ns3:hr>
            <ns3:cad>55</ns3:cad>
            <ns3:power>234</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T12:47:45Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>83</ns3:hr>
            <ns3:cad>55</ns3:cad>
            <ns3:power>241</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T12:47:55Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>83</ns3:hr>
            <ns3:cad>55</ns3:cad>
            <ns3:power>264</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T12:48:15Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>82</ns3:hr>
            <ns3:cad>54</ns3:cad>
            <ns3:power>256</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:48:20Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>85</ns3:hr>
            <ns3:cad>57</ns3:cad>
            <ns3:power>267</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:48:35Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>84</ns3:hr>
            <ns3:cad>57</ns3:cad>
            <ns3:power>234</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:48:40Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>84</ns3:hr>
            <ns3:cad>52</ns3:cad>
            <ns3:power>225</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T12:48:55Z</time>
        <extensions>
          <ns3:TrackPointExtension>
            <ns3:atemp>28.0</ns3:atemp>
            <ns3:hr>81</ns3:hr>
            <ns3:cad>50</ns3:cad>
            <ns3:power>218</ns3:power>
          </ns3:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_without_track_point_extension() -> str:
    return """<gpx
  xmlns="http://www.topografix.com/GPX/1/1"
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://www.topografix.com/GPX/1/1 
    https://www.topografix.com/GPX/1/1/gpx.xsd 
    http://www.cluetrust.com/XML/GPXDATA/1/0 
    https://www.cluetrust.com/Schemas/gpxdata10.xsd"
  creator="COROS Wearables"
  version="1.1"
>
<metadata>
<link href="connect.garmin.com">
<text>Garmin Connect</text>
</link>
<time>2017-06-07T12:55:10.000Z</time>
</metadata>
<trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:45Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>92</gpxdata:hr>
          <gpxdata:cadence>0</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>87</gpxdata:hr>
          <gpxdata:cadence>50</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>88</gpxdata:hr>
          <gpxdata:cadence>51</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:05Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>90</gpxdata:hr>
          <gpxdata:cadence>54</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:10Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>87</gpxdata:hr>
          <gpxdata:cadence>53</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
        <time>2018-03-13T12:45:30Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>85</gpxdata:hr>
          <gpxdata:cadence>54</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
        <time>2018-03-13T12:45:55Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>86</gpxdata:hr>
          <gpxdata:cadence>54</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
        <time>2018-03-13T12:46:00Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>84</gpxdata:hr>
          <gpxdata:cadence>55</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
        <time>2018-03-13T12:46:15Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>86</gpxdata:hr>
          <gpxdata:cadence>53</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
        <time>2018-03-13T12:46:30Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>88</gpxdata:hr>
          <gpxdata:cadence>56</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:35Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>86</gpxdata:hr>
          <gpxdata:cadence>56</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T12:46:40Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>83</gpxdata:hr>
          <gpxdata:cadence>55</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T12:46:45Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>83</gpxdata:hr>
          <gpxdata:cadence>56</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986</ele>
        <time>2018-03-13T12:47:05Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>85</gpxdata:hr>
          <gpxdata:cadence>54</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986</ele>
        <time>2018-03-13T12:47:10Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>86</gpxdata:hr>
          <gpxdata:cadence>56</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985</ele>
        <time>2018-03-13T12:47:20Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>85</gpxdata:hr>
          <gpxdata:cadence>53</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980</ele>
        <time>2018-03-13T12:47:30Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>84</gpxdata:hr>
          <gpxdata:cadence>56</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980</ele>
        <time>2018-03-13T12:47:40Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>86</gpxdata:hr>
          <gpxdata:cadence>55</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980</ele>
        <time>2018-03-13T12:47:45Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>83</gpxdata:hr>
          <gpxdata:cadence>55</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979</ele>
        <time>2018-03-13T12:47:55Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>83</gpxdata:hr>
          <gpxdata:cadence>55</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981</ele>
        <time>2018-03-13T12:48:15Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>82</gpxdata:hr>
          <gpxdata:cadence>54</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:48:20Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>85</gpxdata:hr>
          <gpxdata:cadence>57</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:48:35Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>84</gpxdata:hr>
          <gpxdata:cadence>57</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:48:40Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>84</gpxdata:hr>
          <gpxdata:cadence>52</gpxdata:cadence>
        </extensions>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975</ele>
        <time>2018-03-13T12:48:55Z</time>
        <extensions>
          <gpxdata:atemp>28.0</gpxdata:atemp>
          <gpxdata:hr>81</gpxdata:hr>
          <gpxdata:cadence>50</gpxdata:cadence>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_without_elevation() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <time>2018-03-13T12:44:45Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <time>2018-03-13T12:45:05Z</time>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <time>2018-03-13T12:45:10Z</time>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <time>2018-03-13T12:45:30Z</time>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <time>2018-03-13T12:45:55Z</time>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <time>2018-03-13T12:46:00Z</time>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <time>2018-03-13T12:46:15Z</time>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <time>2018-03-13T12:46:30Z</time>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <time>2018-03-13T12:46:35Z</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <time>2018-03-13T12:46:40Z</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <time>2018-03-13T12:46:45Z</time>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <time>2018-03-13T12:47:05Z</time>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <time>2018-03-13T12:47:30Z</time>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <time>2018-03-13T12:47:40Z</time>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <time>2018-03-13T12:47:45Z</time>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <time>2018-03-13T12:47:55Z</time>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <time>2018-03-13T12:48:15Z</time>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <time>2018-03-13T12:48:20Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <time>2018-03-13T12:48:35Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <time>2018-03-13T12:48:40Z</time>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <time>2018-03-13T12:48:55Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_missing_elevation() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
           <trkpt lat="44.68095" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:45Z</time>
           </trkpt>
           <trkpt lat="44.68091" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:50Z</time>
           </trkpt>
           <trkpt lat="44.6808" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:00Z</time>
           </trkpt>
           <trkpt lat="44.68075" lon="6.07364">
             <time>2018-03-13T12:45:05Z</time>
           </trkpt>
           <trkpt lat="44.68071" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:10Z</time>
           </trkpt>
           <trkpt lat="44.68049" lon="6.07361">
             <time>2018-03-13T12:45:30Z</time>
           </trkpt>
           <trkpt lat="44.68019" lon="6.07356">
             <ele>992</ele>
             <time>2018-03-13T12:45:55Z</time>
           </trkpt>
           <trkpt lat="44.68014" lon="6.07355">
             <ele>992</ele>
             <time>2018-03-13T12:46:00Z</time>
           </trkpt>
           <trkpt lat="44.67995" lon="6.07358">
             <ele>987</ele>
             <time>2018-03-13T12:46:15Z</time>
           </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_missing_elevation_at_beginnning() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
           <trkpt lat="44.68095" lon="6.07367">
             <time>2018-03-13T12:44:45Z</time>
           </trkpt>
           <trkpt lat="44.68091" lon="6.07367">
             <time>2018-03-13T12:44:50Z</time>
           </trkpt>
           <trkpt lat="44.6808" lon="6.07364">
             <time>2018-03-13T12:45:00Z</time>
           </trkpt>
           <trkpt lat="44.68075" lon="6.07364">
             <time>2018-03-13T12:45:05Z</time>
           </trkpt>
           <trkpt lat="44.68071" lon="6.07364">
             <time>2018-03-13T12:45:10Z</time>
           </trkpt>
           <trkpt lat="44.68049" lon="6.07361">
             <ele>993</ele>
             <time>2018-03-13T12:45:30Z</time>
           </trkpt>
           <trkpt lat="44.68019" lon="6.07356">
             <ele>992</ele>
             <time>2018-03-13T12:45:55Z</time>
           </trkpt>
           <trkpt lat="44.68014" lon="6.07355">
             <ele>992</ele>
             <time>2018-03-13T12:46:00Z</time>
           </trkpt>
           <trkpt lat="44.67995" lon="6.07358">
             <ele>987</ele>
             <time>2018-03-13T12:46:15Z</time>
           </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_invalid_elevation(gpx_file: str) -> str:
    return gpx_file.replace("<ele>993</ele>", "<ele>-19999.0</ele>")


@pytest.fixture()
def gpx_file_with_2_segments_and_without_elevation() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <time>2018-03-13T12:44:45Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <time>2018-03-13T12:45:05Z</time>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <time>2018-03-13T12:45:10Z</time>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <time>2018-03-13T12:45:30Z</time>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <time>2018-03-13T12:45:55Z</time>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <time>2018-03-13T12:46:00Z</time>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <time>2018-03-13T12:46:15Z</time>
      </trkpt>
    </trkseg>
    <trkseg>      
      <trkpt lat="44.67977" lon="6.07364">
        <time>2018-03-13T12:46:30Z</time>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <time>2018-03-13T12:46:35Z</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <time>2018-03-13T12:46:40Z</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <time>2018-03-13T12:46:45Z</time>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <time>2018-03-13T12:47:05Z</time>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <time>2018-03-13T12:47:30Z</time>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <time>2018-03-13T12:47:40Z</time>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <time>2018-03-13T12:47:45Z</time>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <time>2018-03-13T12:47:55Z</time>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <time>2018-03-13T12:48:15Z</time>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <time>2018-03-13T12:48:20Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <time>2018-03-13T12:48:35Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <time>2018-03-13T12:48:40Z</time>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <time>2018-03-13T12:48:55Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_w_title_exceeding_limit() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>"""
        + random_string(TITLE_MAX_CHARACTERS + 1)
        + """</name>
    <trkseg>
"""
        + track_points_part_1
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_wo_track() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0" xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1" xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata/>
</gpx>
"""


@pytest.fixture()
def gpx_file_invalid_xml() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
"""


@pytest.fixture()
def gpx_file_without_time() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994</ele>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994</ele>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993</ele>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992</ele>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992</ele>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987</ele>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987</ele>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_without_time_on_last_point() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
           <trkpt lat="44.68095" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:45Z</time>
           </trkpt>
           <trkpt lat="44.68091" lon="6.07367">
             <ele>998</ele>
             <time>2018-03-13T12:44:50Z</time>
           </trkpt>
           <trkpt lat="44.6808" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:00Z</time>
           </trkpt>
           <trkpt lat="44.68075" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:05Z</time>
           </trkpt>
           <trkpt lat="44.68071" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:10Z</time>
           </trkpt>
           <trkpt lat="44.68049" lon="6.07361">
             <ele>993</ele>
             <time>2018-03-13T12:45:30Z</time>
           </trkpt>
           <trkpt lat="44.68019" lon="6.07356">
             <ele>992</ele>
             <time>2018-03-13T12:45:55Z</time>
           </trkpt>
           <trkpt lat="44.68014" lon="6.07355">
             <ele>992</ele>
             <time>2018-03-13T12:46:00Z</time>
           </trkpt>
           <trkpt lat="44.67995" lon="6.07358">
             <ele>987</ele>
           </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_one_point_on_last_segment(gpx_file: str) -> str:
    return gpx_file.replace(
        '<trkpt lat="44.67822" lon="6.07442">',  # last point
        '</trkseg><trkseg><trkpt lat="44.67822" lon="6.07442">',
    )


@pytest.fixture()
def gpx_file_with_duplicated_point(gpx_file: str) -> str:
    return gpx_file.replace(
        "<time>2018-03-13T12:45:10Z</time>",
        """<time>2018-03-13T12:45:10Z</time>
           </trkpt>
           <trkpt lat="44.68071" lon="6.07364">
             <ele>994</ele>
             <time>2018-03-13T12:45:10Z</time>""",
    )


@pytest.fixture()
def gpx_file_with_segments() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
"""
        + track_points_part_1
        + """
    </trkseg>
    <trkseg>
"""
        + track_points_part_2
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


@pytest.fixture()
def gpx_file_with_duplicated_segments() -> str:
    return (
        """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
"""
        + track_points_part_1
        + """
    </trkseg>
    <trkseg>
"""
        + track_points_part_1
        + """
    </trkseg>
  </trk>
</gpx>
"""
    )


segment_0_coordinates = [
    (6.07367, 44.68095),
    (6.07367, 44.68091),
    (6.07364, 44.6808),
]
segment_1_coordinates = [
    (6.07367, 44.67972),
    (6.07368, 44.67966),
    (6.0737, 44.67961),
]
segment_2_coordinates = [
    (6.07425, 44.67858),
    (6.07434, 44.67842),
    (6.07435, 44.67837),
]


@pytest.fixture()
def gpx_file_with_3_segments() -> str:
    """60 seconds between each segment"""
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:55Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:00Z</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987</ele>
        <time>2018-03-13T12:46:05Z</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986</ele>
        <time>2018-03-13T12:46:10Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:47:15Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_zero_distance_segment() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:55Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987</ele>
        <time>2018-03-13T12:46:00Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:47:15Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def gpx_file_with_first_segment_empty() -> str:
    return """<?xml version='1.0' encoding='UTF-8'?>
<gpx
  xmlns:gpxdata="http://www.cluetrust.com/XML/GPXDATA/1/0"
  xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1"
  xmlns:gpxext="http://www.garmin.com/xmlschemas/GpxExtensions/v3"
  xmlns="http://www.topografix.com/GPX/1/1"
>
  <metadata/>
  <trk>
    <name>just a workout</name>    
    <trkseg>
    </trkseg>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998</ele>
        <time>2018-03-13T12:44:55Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994</ele>
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980</ele>
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979</ele>
        <time>2018-03-13T12:47:15Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979</ele>
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>
"""


@pytest.fixture()
def workout_cycling_user_1_generated_gpx() -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<gpx xmlns="http://www.topografix.com/GPX/1/1" xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1" xmlns:gpxtrkx="http://www.garmin.com/xmlschemas/TrackStatsExtension/v1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd" version="1.1" creator="FitTrackee v{VERSION}">
  <trk>
    <extensions>
      <gpxtrkx:TrackStatsExtension>
        <gpxtrkx:Calories>93</gpxtrkx:Calories>
      </gpxtrkx:TrackStatsExtension>
    </extensions>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>998.0</ele>
        <time>2018-03-13T12:44:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>0</gpxtpx:cad>
            <gpxtpx:hr>92</gpxtpx:hr>
            <gpxtpx:power>0</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>998.0</ele>
        <time>2018-03-13T12:44:50Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>50</gpxtpx:cad>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:power>305</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>994.0</ele>
        <time>2018-03-13T12:45:00Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>51</gpxtpx:cad>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:power>326</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>994.0</ele>
        <time>2018-03-13T12:45:05Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:hr>90</gpxtpx:hr>
            <gpxtpx:power>287</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>994.0</ele>
        <time>2018-03-13T12:45:10Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:hr>87</gpxtpx:hr>
            <gpxtpx:power>251</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>993.0</ele>
        <time>2018-03-13T12:45:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:power>248</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>992.0</ele>
        <time>2018-03-13T12:45:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:power>246</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992.0</ele>
        <time>2018-03-13T12:46:00Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:power>216</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>987.0</ele>
        <time>2018-03-13T12:46:15Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:power>243</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
    <trkseg>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>987.0</ele>
        <time>2018-03-13T12:46:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:hr>88</gpxtpx:hr>
            <gpxtpx:power>267</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>987.0</ele>
        <time>2018-03-13T12:46:35Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:power>278</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>987.0</ele>
        <time>2018-03-13T12:46:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:power>290</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>986.0</ele>
        <time>2018-03-13T12:46:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:power>228</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>986.0</ele>
        <time>2018-03-13T12:47:05Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:power>280</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>986.0</ele>
        <time>2018-03-13T12:47:10Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:power>269</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985.0</ele>
        <time>2018-03-13T12:47:20Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>53</gpxtpx:cad>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:power>280</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>980.0</ele>
        <time>2018-03-13T12:47:30Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>56</gpxtpx:cad>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:power>256</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>980.0</ele>
        <time>2018-03-13T12:47:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:hr>86</gpxtpx:hr>
            <gpxtpx:power>234</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>980.0</ele>
        <time>2018-03-13T12:47:45Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:power>241</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>979.0</ele>
        <time>2018-03-13T12:47:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>55</gpxtpx:cad>
            <gpxtpx:hr>83</gpxtpx:hr>
            <gpxtpx:power>264</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>981.0</ele>
        <time>2018-03-13T12:48:15Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>54</gpxtpx:cad>
            <gpxtpx:hr>82</gpxtpx:hr>
            <gpxtpx:power>256</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>980.0</ele>
        <time>2018-03-13T12:48:20Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>57</gpxtpx:cad>
            <gpxtpx:hr>85</gpxtpx:hr>
            <gpxtpx:power>267</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>979.0</ele>
        <time>2018-03-13T12:48:35Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>57</gpxtpx:cad>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:power>234</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>979.0</ele>
        <time>2018-03-13T12:48:40Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>52</gpxtpx:cad>
            <gpxtpx:hr>84</gpxtpx:hr>
            <gpxtpx:power>225</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>975.0</ele>
        <time>2018-03-13T12:48:55Z</time>
        <extensions>
          <gpxtpx:TrackPointExtension>
            <gpxtpx:cad>50</gpxtpx:cad>
            <gpxtpx:hr>81</gpxtpx:hr>
            <gpxtpx:power>218</gpxtpx:power>
          </gpxtpx:TrackPointExtension>
        </extensions>
      </trkpt>
    </trkseg>
  </trk>
</gpx>"""


@pytest.fixture()
def gpx_file_storage(gpx_file: str) -> FileStorage:
    return FileStorage(
        filename=f"{uuid4().hex}.gpx", stream=BytesIO(str.encode(gpx_file))
    )


@pytest.fixture()
def upload_workouts_archive_mock() -> Iterator[MagicMock]:
    with patch("fittrackee.workouts.tasks.upload_workouts_archive") as mock:
        mock.send = MagicMock()
        mock.send.return_value = message
        yield mock


@pytest.fixture()
def invalid_kml_file() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <open>1</open>
"""


@pytest.fixture()
def kml_file_wo_tracks() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <Placemark>
      <name>New York City</name>
      <Point>
       <coordinates>-74.006393,40.714172,0</coordinates>
      </Point>
    </Placemark>
  </Document>
</kml>
"""


@pytest.fixture()
def kml_file_with_folders() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <Folder>
      <name>Waypoints</name>
      <Placemark>
        <name>LAP001</name>
        <TimeStamp>          
          <when>2018-03-13T13:40:45+01:00</when>
        </TimeStamp>
        <styleUrl>#waypoint</styleUrl>
      </Placemark>
    </Folder>
    <Folder>
      <name>Tracks</name>
      <Placemark>
        <name>2018-03-13T13:44:45+01:00</name>
        <gx:Track>
          <when>2018-03-13T13:44:45+01:00</when>
          <when>2018-03-13T13:44:50+01:00</when>
          <gx:coord>6.07367 44.68095 998</gx:coord>
          <gx:coord>6.07367 44.68091 998</gx:coord>
        </gx:Track>
      </Placemark>        
    </Folder>
  </Document>
</kml>
"""


kml_track_points_part_1 = """
          <when>2018-03-13T13:43:45+01:00</when>
          <gx:coord/>
          <when>2018-03-13T13:44:45+01:00</when>
          <gx:coord>6.07367 44.68095 998</gx:coord>
          <when>2018-03-13T13:44:50+01:00</when>
          <gx:coord>6.07367 44.68091 998</gx:coord>
          <when>2018-03-13T13:45:00+01:00</when>
          <gx:coord>6.07364 44.6808 994</gx:coord>
          <when>2018-03-13T13:45:05+01:00</when>
          <gx:coord>6.07364 44.68075 994</gx:coord>
          <when>2018-03-13T13:45:10+01:00</when>
          <gx:coord>6.07364 44.68071 994</gx:coord>
          <when>2018-03-13T13:45:30+01:00</when>
          <gx:coord>6.07361 44.68049 993</gx:coord>
          <when>2018-03-13T13:45:55+01:00</when>
          <gx:coord>6.07356 44.68019 992</gx:coord>
          <when>2018-03-13T13:46:00+01:00</when>
          <gx:coord>6.07355 44.68014 992</gx:coord>
          <when>2018-03-13T13:46:15+01:00</when>
          <gx:coord>6.07358 44.67995 987</gx:coord>
"""
kml_track_points_part_2 = """
          <when>2018-03-13T13:46:30+01:00</when>
          <gx:coord>6.07364 44.67977 987</gx:coord>
          <when>2018-03-13T13:46:35+01:00</when>
          <gx:coord>6.07367 44.67972 987</gx:coord>
          <when>2018-03-13T13:46:40+01:00</when>
          <gx:coord>6.07368 44.67966 987</gx:coord>
          <when>2018-03-13T13:46:45+01:00</when>
          <gx:coord>6.0737 44.67961 986</gx:coord>
          <when>2018-03-13T13:47:05+01:00</when>
          <gx:coord>6.07377 44.67938 986</gx:coord>
          <when>2018-03-13T13:47:10+01:00</when>
          <gx:coord>6.07381 44.67933 986</gx:coord>
          <when>2018-03-13T13:47:20+01:00</when>
          <gx:coord>6.07385 44.67922 985</gx:coord>
          <when>2018-03-13T13:47:30+01:00</when>
          <gx:coord>6.0739 44.67911 985</gx:coord>
          <when>2018-03-13T13:47:40+01:00</when>
          <gx:coord>6.07399 44.679 980</gx:coord>
          <when>2018-03-13T13:47:45+01:00</when>
          <gx:coord>6.07402 44.67896 980</gx:coord>
          <when>2018-03-13T13:47:55+01:00</when>
          <gx:coord>6.07408 44.67884 979</gx:coord>
          <when>2018-03-13T13:48:15+01:00</when>
          <gx:coord>6.07423 44.67863 981</gx:coord>
          <when>2018-03-13T13:48:20+01:00</when>
          <gx:coord>6.07425 44.67858 980</gx:coord>
          <when>2018-03-13T13:48:35+01:00</when>
          <gx:coord>6.07434 44.67842 979</gx:coord>
          <when>2018-03-13T13:48:40+01:00</when>
          <gx:coord>6.07435 44.67837 979</gx:coord>
          <when>2018-03-13T13:48:55+01:00</when>
          <gx:coord>6.07442 44.67822 975</gx:coord>
"""


@pytest.fixture()
def kml_2_2_with_one_track() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <open>1</open>
    <visibility>1</visibility>
    <name><![CDATA[just a workout]]></name>
    <atom:generator><![CDATA[OpenTracks]]></atom:generator>
    <Style id="track">
      <LineStyle>
        <color>7f0000ff</color>
        <width>4</width>
      </LineStyle>
      <IconStyle>
        <scale>1.3</scale>
        <Icon/>
      </IconStyle>
    </Style>
    <Style id="waypoint">
      <IconStyle>
        <Icon/>
      </IconStyle>
    </Style>
    <Schema id="schema">
      <gx:SimpleArrayField name="speed" type="float">
        <displayName><![CDATA[Vitesse (m/s)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="power" type="float">
        <displayName><![CDATA[Puissance (W)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="cadence" type="float">
        <displayName><![CDATA[Cadence (tr/min)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="heart_rate" type="float">
        <displayName><![CDATA[Fréquence cardiaque (bpm)]]></displayName>
      </gx:SimpleArrayField>
    </Schema>
    <Placemark>
      <name><![CDATA[just a workout]]></name>
      <description><![CDATA[some description]]></description>
      <icon><![CDATA[WALK]]></icon>
      <opentracks:trackid>7ab3bdbd-6941-47be-9cbd-865b5cfe4f74 "
       </opentracks:trackid>
      <styleUrl>#track</styleUrl>
      <ExtendedData>
        <Data name="type">
          <value><![CDATA[marche]]></value>
        </Data>
      </ExtendedData>
      <gx:MultiTrack>
        <altitudeMode>absolute</altitudeMode>
        <gx:interpolate>1</gx:interpolate>
        <gx:Track>
"""
        + kml_track_points_part_1
        + kml_track_points_part_2
        + """
        </gx:Track>
      </gx:MultiTrack>
    </Placemark>
  </Document>
</kml>
"""
    )


@pytest.fixture()
def kml_2_2_with_two_tracks() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <open>1</open>
    <visibility>1</visibility>
    <name><![CDATA[just a workout]]></name>
    <atom:generator><![CDATA[OpenTracks]]></atom:generator>
    <Style id="track">
      <LineStyle>
        <color>7f0000ff</color>
        <width>4</width>
      </LineStyle>
      <IconStyle>
        <scale>1.3</scale>
        <Icon/>
      </IconStyle>
    </Style>
    <Style id="waypoint">
      <IconStyle>
        <Icon/>
      </IconStyle>
    </Style>
    <Schema id="schema">
      <gx:SimpleArrayField name="speed" type="float">
        <displayName><![CDATA[Vitesse (m/s)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="power" type="float">
        <displayName><![CDATA[Puissance (W)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="cadence" type="float">
        <displayName><![CDATA[Cadence (tr/min)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="heart_rate" type="float">
        <displayName><![CDATA[Fréquence cardiaque (bpm)]]></displayName>
      </gx:SimpleArrayField>
    </Schema>
    <Placemark>
      <name><![CDATA[just a workout]]></name>
      <description><![CDATA[some description]]></description>
      <icon><![CDATA[WALK]]></icon>
      <opentracks:trackid>7ab3bdbd-6941-47be-9cbd-865b5cfe4f74 "
       </opentracks:trackid>
      <styleUrl>#track</styleUrl>
      <ExtendedData>
        <Data name="type">
          <value><![CDATA[marche]]></value>
        </Data>
      </ExtendedData>
      <gx:MultiTrack>
        <altitudeMode>absolute</altitudeMode>
        <gx:interpolate>1</gx:interpolate>
        <gx:Track>
"""
        + kml_track_points_part_1
        + """
        </gx:Track>
        <gx:Track>
"""
        + kml_track_points_part_2
        + """
        </gx:Track>
      </gx:MultiTrack>
    </Placemark>
  </Document>
</kml>
"""
    )


@pytest.fixture()
def kml_2_2_with_extended_data() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <open>1</open>
    <visibility>1</visibility>
    <name><![CDATA[just a workout]]></name>
    <atom:generator><![CDATA[OpenTracks]]></atom:generator>
    <Style id="track">
      <LineStyle>
        <color>7f0000ff</color>
        <width>4</width>
      </LineStyle>
      <IconStyle>
        <scale>1.3</scale>
        <Icon/>
      </IconStyle>
    </Style>
    <Style id="waypoint">
      <IconStyle>
        <Icon/>
      </IconStyle>
    </Style>
    <Schema id="schema">
      <gx:SimpleArrayField name="speed" type="float">
        <displayName><![CDATA[Vitesse (m/s)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="power" type="float">
        <displayName><![CDATA[Puissance (W)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="cadence" type="float">
        <displayName><![CDATA[Cadence (tr/min)]]></displayName>
      </gx:SimpleArrayField>
      <gx:SimpleArrayField name="heart_rate" type="float">
        <displayName><![CDATA[Fréquence cardiaque (bpm)]]></displayName>
      </gx:SimpleArrayField>
    </Schema>
    <Placemark>
      <name><![CDATA[just a workout]]></name>
      <description><![CDATA[some description]]></description>
      <icon><![CDATA[WALK]]></icon>
      <opentracks:trackid>7ab3bdbd-6941-47be-9cbd-865b5cfe4f74 "
       </opentracks:trackid>
      <styleUrl>#track</styleUrl>
      <ExtendedData>
        <Data name="type">
          <value><![CDATA[marche]]></value>
        </Data>
      </ExtendedData>
      <gx:MultiTrack>
        <altitudeMode>absolute</altitudeMode>
        <gx:interpolate>1</gx:interpolate>
        <gx:Track>
"""
        + kml_track_points_part_1
        + kml_track_points_part_2
        + """
          <ExtendedData>
            <SchemaData schemaUrl="#schema_1">
              <gx:SimpleArrayData name="heartrate">
                <gx:value></gx:value>
                <gx:value>92</gx:value>
                <gx:value>87</gx:value>
                <gx:value>88</gx:value>
                <gx:value>90</gx:value>
                <gx:value>87</gx:value>
                <gx:value>85</gx:value>
                <gx:value>86</gx:value>
                <gx:value>84</gx:value>
                <gx:value>86</gx:value>
                <gx:value>88</gx:value>
                <gx:value>86</gx:value>
                <gx:value>83</gx:value>
                <gx:value>83</gx:value>
                <gx:value>85</gx:value>
                <gx:value>86</gx:value>
                <gx:value>85</gx:value>
                <gx:value>84</gx:value>
                <gx:value>86</gx:value>
                <gx:value>83</gx:value>
                <gx:value>83</gx:value>
                <gx:value>82</gx:value>
                <gx:value>85</gx:value>
                <gx:value>84</gx:value>
                <gx:value>84</gx:value>
                <gx:value>81</gx:value>
              </gx:SimpleArrayData>
              <gx:SimpleArrayData name="cadence">
                <gx:value>0</gx:value>
                <gx:value>0</gx:value>
                <gx:value>50</gx:value>
                <gx:value>51</gx:value>
                <gx:value>54</gx:value>
                <gx:value>53</gx:value>
                <gx:value>54</gx:value>
                <gx:value>54</gx:value>
                <gx:value>55</gx:value>
                <gx:value>56</gx:value>
                <gx:value>56</gx:value>
                <gx:value>55</gx:value>
                <gx:value>56</gx:value>
                <gx:value>54</gx:value>
                <gx:value>56</gx:value>
                <gx:value>53</gx:value>
                <gx:value>56</gx:value>
                <gx:value>55</gx:value>
                <gx:value>55</gx:value>
                <gx:value>55</gx:value>
                <gx:value>54</gx:value>
                <gx:value>57</gx:value>
                <gx:value>57</gx:value>
                <gx:value>52</gx:value>
                <gx:value>50</gx:value>
                <gx:value>50</gx:value>
              </gx:SimpleArrayData>
              <gx:SimpleArrayData name="power">
                <gx:value>0</gx:value>
                <gx:value>0</gx:value>
                <gx:value>101</gx:value>
                <gx:value>90</gx:value>
                <gx:value>120</gx:value>
                <gx:value>130</gx:value>
                <gx:value>100</gx:value>
                <gx:value>90</gx:value>
                <gx:value>102</gx:value>
                <gx:value>100</gx:value>
                <gx:value>90</gx:value>
                <gx:value>91</gx:value>
                <gx:value>99</gx:value>
                <gx:value>101</gx:value>
                <gx:value>101</gx:value>
                <gx:value>102</gx:value>
                <gx:value>99</gx:value>
                <gx:value>90</gx:value>
                <gx:value>90</gx:value>
                <gx:value>99</gx:value>
                <gx:value>90</gx:value>
                <gx:value>99</gx:value>
                <gx:value>103</gx:value>
                <gx:value>111</gx:value>
                <gx:value>100</gx:value>
                <gx:value>90</gx:value>
              </gx:SimpleArrayData>
            </SchemaData>
          </ExtendedData>        
        </gx:Track>
      </gx:MultiTrack>
    </Placemark>
  </Document>
</kml>
"""
    )


@pytest.fixture
def kml_2_2_with_only_one_extended_data_type() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<kml
  xmlns="http://www.opengis.net/kml/2.2"
  xmlns:gx="http://www.google.com/kml/ext/2.2"
  xmlns:atom="http://www.w3.org/2005/Atom"
  xmlns:opentracks="http://opentracksapp.com/xmlschemas/v1"
>
  <Document>
    <open>1</open>
    <visibility>1</visibility>
    <name><![CDATA[just a workout]]></name>
    <atom:generator><![CDATA[OpenTracks]]></atom:generator>
    <Style id="track">
      <LineStyle>
        <color>7f0000ff</color>
        <width>4</width>
      </LineStyle>
      <IconStyle>
        <scale>1.3</scale>
        <Icon/>
      </IconStyle>
    </Style>
    <Style id="waypoint">
      <IconStyle>
        <Icon/>
      </IconStyle>
    </Style>
    <Schema id="schema">
      <gx:SimpleArrayField name="heart_rate" type="float">
        <displayName><![CDATA[Fréquence cardiaque (bpm)]]></displayName>
      </gx:SimpleArrayField>
    </Schema>
    <Placemark>
      <name><![CDATA[just a workout]]></name>
      <description><![CDATA[some description]]></description>
      <icon><![CDATA[WALK]]></icon>
      <opentracks:trackid>7ab3bdbd-6941-47be-9cbd-865b5cfe4f74 "
       </opentracks:trackid>
      <styleUrl>#track</styleUrl>
      <ExtendedData>
        <Data name="type">
          <value><![CDATA[marche]]></value>
        </Data>
      </ExtendedData>
      <gx:MultiTrack>
        <altitudeMode>absolute</altitudeMode>
        <gx:interpolate>1</gx:interpolate>
        <gx:Track>
"""
        + kml_track_points_part_1
        + kml_track_points_part_2
        + """
          <ExtendedData>
            <SchemaData schemaUrl="#schema_1">
              <gx:SimpleArrayData name="heartrate">
                <gx:value></gx:value>
                <gx:value>92</gx:value>
                <gx:value>87</gx:value>
                <gx:value>88</gx:value>
                <gx:value>90</gx:value>
                <gx:value>87</gx:value>
                <gx:value>85</gx:value>
                <gx:value>86</gx:value>
                <gx:value>84</gx:value>
                <gx:value>86</gx:value>
                <gx:value>88</gx:value>
                <gx:value>86</gx:value>
                <gx:value>83</gx:value>
                <gx:value>83</gx:value>
                <gx:value>85</gx:value>
                <gx:value>86</gx:value>
                <gx:value>85</gx:value>
                <gx:value>84</gx:value>
                <gx:value>86</gx:value>
                <gx:value>83</gx:value>
                <gx:value>83</gx:value>
                <gx:value>82</gx:value>
                <gx:value>85</gx:value>
                <gx:value>84</gx:value>
                <gx:value>84</gx:value>
                <gx:value>81</gx:value>
              </gx:SimpleArrayData>
            </SchemaData>
          </ExtendedData>        
        </gx:Track>
      </gx:MultiTrack>
    </Placemark>
  </Document>
</kml>
"""
    )


def kml_2_2_to_kml_2_3(kml_content: str) -> str:
    return kml_content.replace('/2.2"', '/2.3"').replace("gx:", "")


@pytest.fixture()
def kml_2_3_with_one_track(kml_2_2_with_one_track: str) -> str:
    return kml_2_2_to_kml_2_3(kml_2_2_with_one_track)


@pytest.fixture()
def kml_2_3_with_two_tracks(kml_2_2_with_two_tracks: str) -> str:
    return kml_2_2_to_kml_2_3(kml_2_2_with_two_tracks)


@pytest.fixture()
def kml_2_3_wo_name_and_description(kml_2_2_with_one_track: str) -> str:
    return (
        kml_2_2_to_kml_2_3(kml_2_2_with_one_track)
        .replace("<name><![CDATA[just a workout]]></name>", "")
        .replace("<description><![CDATA[some description]]></description>", "")
    )


@pytest.fixture()
def invalid_tcx_file() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
    """


@pytest.fixture()
def tcx_file_wo_activities() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
</TrainingCenterDatabase>"""


@pytest.fixture()
def tcx_file_wo_laps() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
        </Activity>
    </Activities>
</TrainingCenterDatabase>"""


@pytest.fixture()
def tcx_file_wo_tracks() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>"""


tcx_track_points_part_1 = """        <Trackpoint>
          <Time>2018-03-13T12:44:45Z</Time>
          <Position>
            <LatitudeDegrees>44.68095000</LatitudeDegrees>
            <LongitudeDegrees>6.073670000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>997.00000</AltitudeMeters>
          <DistanceMeters>0.000</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:44:50Z</Time>
          <Position>
            <LatitudeDegrees>44.68091000</LatitudeDegrees>
            <LongitudeDegrees>6.073670000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>996.00000</AltitudeMeters>
          <DistanceMeters>4.449</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:45:00Z</Time>
          <Position>
            <LatitudeDegrees>44.68080000</LatitudeDegrees>
            <LongitudeDegrees>6.073640000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>996.00000</AltitudeMeters>
          <DistanceMeters>16.908</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:45:05Z</Time>
          <Position>
            <LatitudeDegrees>44.68075000</LatitudeDegrees>
            <LongitudeDegrees>6.073640000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>996.00000</AltitudeMeters>
          <DistanceMeters>22.467</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:45:10Z</Time>
          <Position>
            <LatitudeDegrees>44.68071000</LatitudeDegrees>
            <LongitudeDegrees>6.073640000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>996.00000</AltitudeMeters>
          <DistanceMeters>26.914</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:45:30Z</Time>
          <Position>
            <LatitudeDegrees>44.68049000</LatitudeDegrees>
            <LongitudeDegrees>6.073610000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>995.00000</AltitudeMeters>
          <DistanceMeters>51.492</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:45:55Z</Time>
          <Position>
            <LatitudeDegrees>44.68019000</LatitudeDegrees>
            <LongitudeDegrees>6.073560000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>993.00000</AltitudeMeters>
          <DistanceMeters>85.083</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:46:00Z</Time>
          <Position>
            <LatitudeDegrees>44.68014000</LatitudeDegrees>
            <LongitudeDegrees>6.073550000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>992.00000</AltitudeMeters>
          <DistanceMeters>90.698</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:46:15Z</Time>
          <Position>
            <LatitudeDegrees>44.67995000</LatitudeDegrees>
            <LongitudeDegrees>6.073580000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>991.00000</AltitudeMeters>
          <DistanceMeters>111.958</DistanceMeters>
        </Trackpoint>"""


tcx_track_points_part_2 = """<Trackpoint>
          <Time>2018-03-13T12:46:30Z</Time>
          <Position>
            <LatitudeDegrees>44.67977000</LatitudeDegrees>
            <LongitudeDegrees>6.073640000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>989.00000</AltitudeMeters>
          <DistanceMeters>132.527</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:46:35Z</Time>
          <Position>
            <LatitudeDegrees>44.67972000</LatitudeDegrees>
            <LongitudeDegrees>6.073670000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>988.00000</AltitudeMeters>
          <DistanceMeters>138.572</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:46:40Z</Time>
          <Position>
            <LatitudeDegrees>44.67966000</LatitudeDegrees>
            <LongitudeDegrees>6.073680000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>988.00000</AltitudeMeters>
          <DistanceMeters>145.290</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:46:45Z</Time>
          <Position>
            <LatitudeDegrees>44.67961000</LatitudeDegrees>
            <LongitudeDegrees>6.073700000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>987.00000</AltitudeMeters>
          <DistanceMeters>151.071</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:05Z</Time>
          <Position>
            <LatitudeDegrees>44.67938000</LatitudeDegrees>
            <LongitudeDegrees>6.073770000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>985.00000</AltitudeMeters>
          <DistanceMeters>177.238</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:10Z</Time>
          <Position>
            <LatitudeDegrees>44.67933000</LatitudeDegrees>
            <LongitudeDegrees>6.073810000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>985.00000</AltitudeMeters>
          <DistanceMeters>183.635</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:20Z</Time>
          <Position>
            <LatitudeDegrees>44.67922000</LatitudeDegrees>
            <LongitudeDegrees>6.073850000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>985.00000</AltitudeMeters>
          <DistanceMeters>196.269</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:30Z</Time>
          <Position>
            <LatitudeDegrees>44.67911000</LatitudeDegrees>
            <LongitudeDegrees>6.073900000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>984.00000</AltitudeMeters>
          <DistanceMeters>209.123</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:40Z</Time>
          <Position>
            <LatitudeDegrees>44.67900000</LatitudeDegrees>
            <LongitudeDegrees>6.073990000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>983.00000</AltitudeMeters>
          <DistanceMeters>223.274</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:45Z</Time>
          <Position>
            <LatitudeDegrees>44.67896000</LatitudeDegrees>
            <LongitudeDegrees>6.074020000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>983.00000</AltitudeMeters>
          <DistanceMeters>228.315</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:47:55Z</Time>
          <Position>
            <LatitudeDegrees>44.67884000</LatitudeDegrees>
            <LongitudeDegrees>6.074080000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>982.00000</AltitudeMeters>
          <DistanceMeters>242.477</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:48:15Z</Time>
          <Position>
            <LatitudeDegrees>44.67863000</LatitudeDegrees>
            <LongitudeDegrees>6.074230000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>979.00000</AltitudeMeters>
          <DistanceMeters>268.667</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:48:20Z</Time>
          <Position>
            <LatitudeDegrees>44.67858000</LatitudeDegrees>
            <LongitudeDegrees>6.074250000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>979.00000</AltitudeMeters>
          <DistanceMeters>274.448</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:48:35Z</Time>
          <Position>
            <LatitudeDegrees>44.67842000</LatitudeDegrees>
            <LongitudeDegrees>6.074340000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>978.00000</AltitudeMeters>
          <DistanceMeters>293.610</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:48:40Z</Time>
          <Position>
            <LatitudeDegrees>44.67837000</LatitudeDegrees>
            <LongitudeDegrees>6.074350000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>978.00000</AltitudeMeters>
          <DistanceMeters>299.225</DistanceMeters>
        </Trackpoint>
        <Trackpoint>
          <Time>2018-03-13T12:48:55Z</Time>
          <Position>
            <LatitudeDegrees>44.67822000</LatitudeDegrees>
            <LongitudeDegrees>6.074420000</LongitudeDegrees>
          </Position>
          <AltitudeMeters>976.00000</AltitudeMeters>
          <DistanceMeters>316.798</DistanceMeters>
        </Trackpoint>"""


@pytest.fixture()
def tcx_with_one_lap_and_one_track() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
"""
        + tcx_track_points_part_1
        + tcx_track_points_part_2
        + """
                </Track>
            </Lap>
          <Creator xsi:type="Device_t">
            <Name>vívoactive</Name>
          </Creator>
        </Activity>
    </Activities>
    <Author xsi:type="Application_t">
      <Name>Garmin Connect API</Name>
    </Author>
</TrainingCenterDatabase>
"""
    )


@pytest.fixture()
def tcx_with_calories() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Calories>86</Calories>
                <Track>
"""
        + tcx_track_points_part_1
        + tcx_track_points_part_2
        + """
                </Track>
            </Lap>
          <Creator xsi:type="Device_t">
            <Name>vívoactive</Name>
          </Creator>
        </Activity>
    </Activities>
    <Author xsi:type="Application_t">
      <Name>Garmin Connect API</Name>
    </Author>
</TrainingCenterDatabase>
"""
    )


@pytest.fixture()
def gpx_file_from_tcx_with_one_lap_and_one_track() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<gpx xmlns="http://www.topografix.com/GPX/1/1" xmlns:gpxtpx="http://www.garmin.com/xmlschemas/TrackPointExtension/v1" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd" version="1.1" creator="vívoactive">
  <trk>
    <trkseg>
      <trkpt lat="44.68095" lon="6.07367">
        <ele>997.0</ele>
        <time>2018-03-13T12:44:45Z</time>
      </trkpt>
      <trkpt lat="44.68091" lon="6.07367">
        <ele>996.0</ele>
        <time>2018-03-13T12:44:50Z</time>
      </trkpt>
      <trkpt lat="44.6808" lon="6.07364">
        <ele>996.0</ele>
        <time>2018-03-13T12:45:00Z</time>
      </trkpt>
      <trkpt lat="44.68075" lon="6.07364">
        <ele>996.0</ele>
        <time>2018-03-13T12:45:05Z</time>
      </trkpt>
      <trkpt lat="44.68071" lon="6.07364">
        <ele>996.0</ele>
        <time>2018-03-13T12:45:10Z</time>
      </trkpt>
      <trkpt lat="44.68049" lon="6.07361">
        <ele>995.0</ele>
        <time>2018-03-13T12:45:30Z</time>
      </trkpt>
      <trkpt lat="44.68019" lon="6.07356">
        <ele>993.0</ele>
        <time>2018-03-13T12:45:55Z</time>
      </trkpt>
      <trkpt lat="44.68014" lon="6.07355">
        <ele>992.0</ele>
        <time>2018-03-13T12:46:00Z</time>
      </trkpt>
      <trkpt lat="44.67995" lon="6.07358">
        <ele>991.0</ele>
        <time>2018-03-13T12:46:15Z</time>
      </trkpt>
      <trkpt lat="44.67977" lon="6.07364">
        <ele>989.0</ele>
        <time>2018-03-13T12:46:30Z</time>
      </trkpt>
      <trkpt lat="44.67972" lon="6.07367">
        <ele>988.0</ele>
        <time>2018-03-13T12:46:35Z</time>
      </trkpt>
      <trkpt lat="44.67966" lon="6.07368">
        <ele>988.0</ele>
        <time>2018-03-13T12:46:40Z</time>
      </trkpt>
      <trkpt lat="44.67961" lon="6.0737">
        <ele>987.0</ele>
        <time>2018-03-13T12:46:45Z</time>
      </trkpt>
      <trkpt lat="44.67938" lon="6.07377">
        <ele>985.0</ele>
        <time>2018-03-13T12:47:05Z</time>
      </trkpt>
      <trkpt lat="44.67933" lon="6.07381">
        <ele>985.0</ele>
        <time>2018-03-13T12:47:10Z</time>
      </trkpt>
      <trkpt lat="44.67922" lon="6.07385">
        <ele>985.0</ele>
        <time>2018-03-13T12:47:20Z</time>
      </trkpt>
      <trkpt lat="44.67911" lon="6.0739">
        <ele>984.0</ele>
        <time>2018-03-13T12:47:30Z</time>
      </trkpt>
      <trkpt lat="44.679" lon="6.07399">
        <ele>983.0</ele>
        <time>2018-03-13T12:47:40Z</time>
      </trkpt>
      <trkpt lat="44.67896" lon="6.07402">
        <ele>983.0</ele>
        <time>2018-03-13T12:47:45Z</time>
      </trkpt>
      <trkpt lat="44.67884" lon="6.07408">
        <ele>982.0</ele>
        <time>2018-03-13T12:47:55Z</time>
      </trkpt>
      <trkpt lat="44.67863" lon="6.07423">
        <ele>979.0</ele>
        <time>2018-03-13T12:48:15Z</time>
      </trkpt>
      <trkpt lat="44.67858" lon="6.07425">
        <ele>979.0</ele>
        <time>2018-03-13T12:48:20Z</time>
      </trkpt>
      <trkpt lat="44.67842" lon="6.07434">
        <ele>978.0</ele>
        <time>2018-03-13T12:48:35Z</time>
      </trkpt>
      <trkpt lat="44.67837" lon="6.07435">
        <ele>978.0</ele>
        <time>2018-03-13T12:48:40Z</time>
      </trkpt>
      <trkpt lat="44.67822" lon="6.07442">
        <ele>976.0</ele>
        <time>2018-03-13T12:48:55Z</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>"""


@pytest.fixture()
def tcx_with_one_lap_and_two_tracks() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
"""
        + tcx_track_points_part_1
        + """
                </Track>
                <Track>
"""
        + tcx_track_points_part_2
        + """
                </Track>
            </Lap>
        </Activity>
    </Activities>
    <Author xsi:type="Application_t">
      <Name>Garmin Connect API</Name>
    </Author>
</TrainingCenterDatabase>
"""
    )


@pytest.fixture()
def tcx_with_two_laps() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
"""
        + tcx_track_points_part_1
        + """
                </Track>
            </Lap>
            <Lap StartTime="2018-03-13T12:46:30Z">
                <Track>
"""
        + tcx_track_points_part_2
        + """
                </Track>
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>
"""
    )


@pytest.fixture()
def tcx_with_two_activities() -> str:
    return (
        """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
"""
        + tcx_track_points_part_1
        + """
                </Track>
            </Lap>
        </Activity>
        <Activity Sport="Biking">
            <Id>2018-03-13T12:46:30Z</Id>
            <Lap StartTime="2018-03-13T12:46:30Z">
                <Track>
"""
        + tcx_track_points_part_2
        + """
                </Track>
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>
"""
    )


@pytest.fixture()
def tcx_with_invalid_elevation() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
    xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
>
    <Activities>
        <Activity Sport="Other">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:45Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68095000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>10000.00</AltitudeMeters>
                      <DistanceMeters>0.000</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:50Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68091000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>10000.00</AltitudeMeters>
                      <DistanceMeters>4.449</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68080000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>11000.00</AltitudeMeters>
                      <DistanceMeters>16.908</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:05Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68075000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>12000.00</AltitudeMeters>
                      <DistanceMeters>22.467</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:10Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68071000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>13000.00</AltitudeMeters>
                      <DistanceMeters>26.914</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:30Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68049000</LatitudeDegrees>
                        <LongitudeDegrees>6.073610000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>-10000.00</AltitudeMeters>
                      <DistanceMeters>51.492</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:55Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68019000</LatitudeDegrees>
                        <LongitudeDegrees>6.073560000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>-12000.00</AltitudeMeters>
                      <DistanceMeters>85.083</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68014000</LatitudeDegrees>
                        <LongitudeDegrees>6.073550000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>-1200000</AltitudeMeters>
                      <DistanceMeters>90.698</DistanceMeters>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:15Z</Time>
                      <Position>
                        <LatitudeDegrees>44.67995000</LatitudeDegrees>
                        <LongitudeDegrees>6.073580000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>1200000</AltitudeMeters>
                      <DistanceMeters>111.958</DistanceMeters>
                    </Trackpoint>
                </Track>
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>
"""


@pytest.fixture()
def tcx_with_heart_rate_cadence_and_ns3_power() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
  xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
  xmlns:ns5="http://www.garmin.com/xmlschemas/ActivityGoals/v1"
  xmlns:ns3="http://www.garmin.com/xmlschemas/ActivityExtension/v2"
  xmlns:ns2="http://www.garmin.com/xmlschemas/UserProfile/v2"
  xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xmlns:ns4="http://www.garmin.com/xmlschemas/ProfileExtension/v1"
>
    <Activities>
        <Activity Sport="Biking">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:45Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68095000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>997.00000</AltitudeMeters>
                      <DistanceMeters>0.000</DistanceMeters>
                      <HeartRateBpm>
                        <Value>92</Value>
                      </HeartRateBpm>
                      <Cadence>0</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>0</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:50Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68091000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>4.449</DistanceMeters>
                      <HeartRateBpm>
                        <Value>87</Value>
                      </HeartRateBpm>
                      <Cadence>50</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>101</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68080000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>16.908</DistanceMeters>
                      <HeartRateBpm>
                        <Value>88</Value>
                      </HeartRateBpm>
                      <Cadence>51</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>90</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:05Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68075000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>22.467</DistanceMeters>
                      <HeartRateBpm>
                        <Value>90</Value>
                      </HeartRateBpm>
                      <Cadence>54</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>120</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:10Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68071000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>26.914</DistanceMeters>
                      <HeartRateBpm>
                        <Value>87</Value>
                      </HeartRateBpm>
                      <Cadence>53</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>130</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:30Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68049000</LatitudeDegrees>
                        <LongitudeDegrees>6.073610000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>995.00000</AltitudeMeters>
                      <DistanceMeters>51.492</DistanceMeters>
                      <HeartRateBpm>
                        <Value>85</Value>
                      </HeartRateBpm>
                      <Cadence>54</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>100</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:55Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68019000</LatitudeDegrees>
                        <LongitudeDegrees>6.073560000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>993.00000</AltitudeMeters>
                      <DistanceMeters>85.083</DistanceMeters>
                      <HeartRateBpm>
                        <Value>86</Value>
                      </HeartRateBpm>
                      <Cadence>54</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>90</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68014000</LatitudeDegrees>
                        <LongitudeDegrees>6.073550000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>992.00000</AltitudeMeters>
                      <DistanceMeters>90.698</DistanceMeters>
                      <HeartRateBpm>
                        <Value>84</Value>
                      </HeartRateBpm>
                      <Cadence>55</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>102</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:15Z</Time>
                      <Position>
                        <LatitudeDegrees>44.67995000</LatitudeDegrees>
                        <LongitudeDegrees>6.073580000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>991.00000</AltitudeMeters>
                      <DistanceMeters>111.958</DistanceMeters>
                      <HeartRateBpm>
                        <Value>86</Value>
                      </HeartRateBpm>
                      <Cadence>53</Cadence>
                      <Extensions>
                        <ns3:TPX xmlns="http://www.garmin.com/xmlschemas/ActivityExtension/v2">
                          <ns3:Watts>100</ns3:Watts>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                </Track>
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>
"""


@pytest.fixture()
def tcx_with_heart_rate_cadence_and_power(
    tcx_with_heart_rate_cadence_and_ns3_power: str,
) -> str:
    return tcx_with_heart_rate_cadence_and_ns3_power.replace("ns3:", "")


@pytest.fixture()
def tcx_with_heart_rate_and_ns3_run_cadence() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
<TrainingCenterDatabase
  xsi:schemaLocation="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2 http://www.garmin.com/xmlschemas/TrainingCenterDatabasev2.xsd"
  xmlns:ns5="http://www.garmin.com/xmlschemas/ActivityGoals/v1"
  xmlns:ns3="http://www.garmin.com/xmlschemas/ActivityExtension/v2"
  xmlns:ns2="http://www.garmin.com/xmlschemas/UserProfile/v2"
  xmlns="http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xmlns:ns4="http://www.garmin.com/xmlschemas/ProfileExtension/v1"
>
    <Activities>
        <Activity Sport="Running">
            <Id>2018-03-13T12:44:45Z</Id>
            <Lap StartTime="2018-03-13T12:44:45Z">
                <Track>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:45Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68095000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>997.00000</AltitudeMeters>
                      <DistanceMeters>0.000</DistanceMeters>
                      <HeartRateBpm>
                        <Value>92</Value>
                      </HeartRateBpm>                      
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>0</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:44:50Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68091000</LatitudeDegrees>
                        <LongitudeDegrees>6.073670000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>4.449</DistanceMeters>
                      <HeartRateBpm>
                        <Value>87</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>50</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68080000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>16.908</DistanceMeters>
                      <HeartRateBpm>
                        <Value>88</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>51</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:05Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68075000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>22.467</DistanceMeters>
                      <HeartRateBpm>
                        <Value>90</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>54</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:10Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68071000</LatitudeDegrees>
                        <LongitudeDegrees>6.073640000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>996.00000</AltitudeMeters>
                      <DistanceMeters>26.914</DistanceMeters>
                      <HeartRateBpm>
                        <Value>87</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>53</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:30Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68049000</LatitudeDegrees>
                        <LongitudeDegrees>6.073610000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>995.00000</AltitudeMeters>
                      <DistanceMeters>51.492</DistanceMeters>
                      <HeartRateBpm>
                        <Value>85</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>54</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:45:55Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68019000</LatitudeDegrees>
                        <LongitudeDegrees>6.073560000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>993.00000</AltitudeMeters>
                      <DistanceMeters>85.083</DistanceMeters>
                      <HeartRateBpm>
                        <Value>86</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>54</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:00Z</Time>
                      <Position>
                        <LatitudeDegrees>44.68014000</LatitudeDegrees>
                        <LongitudeDegrees>6.073550000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>992.00000</AltitudeMeters>
                      <DistanceMeters>90.698</DistanceMeters>
                      <HeartRateBpm>
                        <Value>84</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>55</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                    <Trackpoint>
                      <Time>2018-03-13T12:46:15Z</Time>
                      <Position>
                        <LatitudeDegrees>44.67995000</LatitudeDegrees>
                        <LongitudeDegrees>6.073580000</LongitudeDegrees>
                      </Position>
                      <AltitudeMeters>991.00000</AltitudeMeters>
                      <DistanceMeters>111.958</DistanceMeters>
                      <HeartRateBpm>
                        <Value>86</Value>
                      </HeartRateBpm>
                      <Extensions>
                        <ns3:TPX>
                          <ns3:RunCadence>53</ns3:RunCadence>
                        </ns3:TPX>
                      </Extensions>
                    </Trackpoint>
                </Track>
            </Lap>
        </Activity>
    </Activities>
</TrainingCenterDatabase>
"""


@pytest.fixture()
def tcx_with_heart_rate_and_run_cadence(
    tcx_with_heart_rate_and_ns3_run_cadence: str,
) -> str:
    return tcx_with_heart_rate_and_ns3_run_cadence.replace("ns3:", "")


@pytest.fixture()
def tcx_without_coordinates(
    tcx_with_one_lap_and_one_track: str,
) -> str:
    return re.sub(
        r"<Position>([\r\n\W\S]*)</Position>",
        "",
        tcx_with_one_lap_and_one_track,
    )


@pytest.fixture()
def nominatim_response() -> List:
    return [
        {
            "place_id": 89081766,
            "licence": "Data © OpenStreetMap contributors, ODbL 1.0. http://osm.org/copyright",
            "osm_type": "relation",
            "osm_id": 7444,
            "lat": "48.8588897",
            "lon": "2.3200410",
            "category": "boundary",
            "type": "administrative",
            "place_rank": 15,
            "importance": 0.8845663630228834,
            "addresstype": "suburb",
            "name": "Paris",
            "display_name": "Paris, Île-de-France, France métropolitaine, France",
            "boundingbox": [
                "48.8155755",
                "48.9021560",
                "2.2241220",
                "2.4697602",
            ],
        },
        {
            "place_id": 309913673,
            "licence": "Data © OpenStreetMap contributors, ODbL 1.0. http://osm.org/copyright",
            "osm_type": "relation",
            "osm_id": 115357,
            "lat": "33.6617962",
            "lon": "-95.5555130",
            "category": "boundary",
            "type": "administrative",
            "place_rank": 16,
            "importance": 0.5299938695221221,
            "addresstype": "town",
            "name": "Paris",
            "display_name": "Paris, Lamar County, Texas, Etas-Unis d'Amérique",
            "boundingbox": [
                "33.6206345",
                "33.7383866",
                "-95.6279396",
                "-95.4354115",
            ],
        },
    ]


OPEN_ELEVATION_RESPONSE = {
    "results": [
        {"elevation": 994.0, "longitude": 6.07367, "latitude": 44.68095},
        {"latitude": 44.68091, "longitude": 6.07367, "elevation": 994.0},
        {"elevation": 994.0, "longitude": 6.07364, "latitude": 44.6808},
        {"elevation": 994.0, "longitude": 6.07364, "latitude": 44.68075},
        {"latitude": 44.68071, "longitude": 6.07364, "elevation": 994.0},
        {"latitude": 44.68049, "longitude": 6.07361, "elevation": 994.0},
        {"latitude": 44.68019, "longitude": 6.07356, "elevation": 994.0},
        {"latitude": 44.68014, "longitude": 6.07355, "elevation": 994.0},
        {"elevation": 994.0, "longitude": 6.07358, "latitude": 44.67995},
        {"elevation": 994.0, "longitude": 6.07364, "latitude": 44.67977},
        {"elevation": 994.0, "longitude": 6.07367, "latitude": 44.67972},
        {"elevation": 994.0, "longitude": 6.07368, "latitude": 44.67966},
        {"elevation": 994.0, "longitude": 6.0737, "latitude": 44.67961},
        {"elevation": 994.0, "longitude": 6.07377, "latitude": 44.67938},
        {"elevation": 994.0, "longitude": 6.07381, "latitude": 44.67933},
        {"elevation": 994.0, "longitude": 6.07385, "latitude": 44.67922},
        {"latitude": 44.67911, "longitude": 6.0739, "elevation": 969.0},
        {"latitude": 44.679, "longitude": 6.07399, "elevation": 969.0},
        {"latitude": 44.67896, "longitude": 6.07402, "elevation": 969.0},
        {"latitude": 44.67884, "longitude": 6.07408, "elevation": 969.0},
        {"latitude": 44.67863, "longitude": 6.07423, "elevation": 969.0},
        {"latitude": 44.67858, "longitude": 6.07425, "elevation": 969.0},
        {"latitude": 44.67842, "longitude": 6.07434, "elevation": 969.0},
        {"latitude": 44.67837, "longitude": 6.07435, "elevation": 969.0},
        {"latitude": 44.67822, "longitude": 6.07442, "elevation": 969.0},
    ]
}
OPEN_ELEVATION_VALUES = [
    int(r["elevation"]) for r in OPEN_ELEVATION_RESPONSE["results"]
]

VALHALLA_VALUES = [
    996,
    996,
    995,
    995,
    995,
    995,
    993,
    992,
    990,
    989,
    988,
    987,
    987,
    985,
    985,
    984,
    983,
    983,
    982,
    981,
    979,
    978,
    977,
    977,
    976,
]
VALHALLA_RESPONSE: Dict = {
    "shape": [
        {"lat": 44.68095, "lon": 6.07367},
        {"lat": 44.68091, "lon": 6.07367},
        {"lat": 44.6808, "lon": 6.07364},
        {"lat": 44.68075, "lon": 6.07364},
        {"lat": 44.68071, "lon": 6.07364},
        {"lat": 44.68049, "lon": 6.07361},
        {"lat": 44.68019, "lon": 6.07356},
        {"lat": 44.68014, "lon": 6.07355},
        {"lat": 44.67995, "lon": 6.07358},
        {"lat": 44.67977, "lon": 6.07364},
        {"lat": 44.67972, "lon": 6.07367},
        {"lat": 44.67966, "lon": 6.07368},
        {"lat": 44.67961, "lon": 6.0737},
        {"lat": 44.67938, "lon": 6.07377},
        {"lat": 44.67933, "lon": 6.07381},
        {"lat": 44.67922, "lon": 6.07385},
        {"lat": 44.67911, "lon": 6.0739},
        {"lat": 44.679, "lon": 6.07399},
        {"lat": 44.67896, "lon": 6.07402},
        {"lat": 44.67884, "lon": 6.07408},
        {"lat": 44.67863, "lon": 6.07423},
        {"lat": 44.67858, "lon": 6.07425},
        {"lat": 44.67842, "lon": 6.07434},
        {"lat": 44.67837, "lon": 6.07435},
        {"lat": 44.67822, "lon": 6.07442},
    ],
    "height": [*VALHALLA_VALUES],
}


ELEVATIONS = [
    998.0,
    998.0,
    994.0,
    994.0,
    994.0,
    1124.0,
    1124.0,
    1124.0,
    1124.0,
]
SMOOTHED_ELEVATION_WITH_FLAT_WINDOW = [
    1009,
    1024,
    1038,
    1052,
    1066,
    1080,
    1095,
    1095,
    1095,
]

FILE_STATS_WITH_DATA = {
    "ascent": 0.1,
    "ave_cadence": 70,
    "ave_hr": 85,
    "ave_power": 248,
    "ave_speed": 1.0,
    "calories": 50,
    "descent": 22.0,
    "distance": 320,
    "duration": 260,
    "max_cadence": 75,
    "max_hr": 92,
    "max_power": 326,
    "max_speed": 3,
    "moving": 259,
    "pauses": 1,
    "start_time": datetime(
        2018, 3, 13, hour=12, minute=44, second=45, tzinfo=timezone.utc
    ),
}

FILE_STATS_WITH_NONE = {
    "ascent": None,
    "ave_cadence": None,
    "ave_hr": None,
    "ave_power": None,
    "ave_speed": None,
    "calories": None,
    "descent": None,
    "distance": None,
    "duration": None,
    "max_cadence": None,
    "max_hr": None,
    "max_power": None,
    "max_speed": None,
    "moving": None,
    "pauses": None,
    "start_time": None,
}


FILE_FIRST_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 998.0,
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
FILE_LAST_POINT = {
    "distance": 320.12787035769946,
    "duration": 250,
    "elevation": 975.0,
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.831408776,
    "speed": 4.33,
    "time": "2018-03-13 12:48:55+00:00",
}
FILE_FIRST_POINT_W_EXTENSIONS = {
    **FILE_FIRST_POINT,
    "cadence": 0,
    "heart_rate": 92,
    "power": 0,
}
FILE_FIRST_POINT_WO_ELEVATION = {
    **FILE_FIRST_POINT,
    "elevation": None,
}
FILE_LAST_POINT_WO_ELEVATION = {
    **FILE_LAST_POINT,
    "distance": 317.15294405358054,
    "elevation": None,
    "pace": 0.8530805687,
    "speed": 4.22,
}
FILE_FIRST_SMOOTHED_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 991.0,
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
FILE_LAST_SMOOTHED_POINT = {
    "distance": 317.5933987948165,
    "duration": 250,
    "elevation": 981.0,
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.8530805687,
    "speed": 4.22,
    "time": "2018-03-13 12:48:55+00:00",
}
OPEN_ELEVATION_FIRST_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 994.0,
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
OPEN_ELEVATION_LAST_POINT = {
    "distance": 332.4018384319535,
    "duration": 250,
    "elevation": 969,
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.8530805687,
    "speed": 4.22,
    "time": "2018-03-13 12:48:55+00:00",
}
OPEN_ELEVATION_SMOOTHED_FIRST_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 993,  # smoothed
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
OPEN_ELEVATION_SMOOTHED_LAST_POINT = {
    "distance": 318.10946707808796,
    "duration": 250,
    "elevation": 976.0,  # smoothed
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.8530805687,
    "speed": 4.22,
    "time": "2018-03-13 12:48:55+00:00",
}
VALHALLA_FIRST_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 996.0,
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
VALHALLA_LAST_POINT = {
    "distance": 318.1188938989862,
    "duration": 250,
    "elevation": 976,
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.8510638298,
    "speed": 4.23,
    "time": "2018-03-13 12:48:55+00:00",
}
VALHALLA_SMOOTHED_FIRST_POINT = {
    "distance": 0.0,
    "duration": 0,
    "elevation": 991,  # smoothed
    "latitude": 44.68095,
    "longitude": 6.07367,
    "pace": None,
    "speed": 0.0,
    "time": "2018-03-13 12:44:45+00:00",
}
VALHALLA_SMOOTHED_LAST_POINT = {
    "distance": 317.6981479954701,
    "duration": 250,
    "elevation": 981,  # smoothed
    "latitude": 44.67822,
    "longitude": 6.07442,
    "pace": 0.8530805687,
    "speed": 4.22,
    "time": "2018-03-13 12:48:55+00:00",
}
