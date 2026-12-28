from datetime import datetime, timezone
from typing import TYPE_CHECKING, Dict, List, Optional
from unittest.mock import mock_open, patch

import pytest
from flask import Flask

from fittrackee import db
from fittrackee.tests.comments.mixins import CommentMixin
from fittrackee.users.models import FollowRequest, User
from fittrackee.visibility_levels import VisibilityLevel
from fittrackee.workouts.models import Sport, Workout, WorkoutSegment

from ..mixins import GeometryMixin
from ..utils import jsonify_dict
from .mixins import WorkoutApiTestCaseMixin

if TYPE_CHECKING:
    from werkzeug.test import TestResponse


class GenericWorkoutTestCase(WorkoutApiTestCaseMixin, GeometryMixin):
    route = "/api/workouts/{workout_uuid}"

    def assert_workout_is_not_found(self, response: "TestResponse") -> None:
        data = self.assert_404(response)
        assert len(data["data"]["workouts"]) == 0

    @staticmethod
    def assert_workout_is_found(
        response: "TestResponse",
        workout: "Workout",
        user: Optional["User"] = None,
    ) -> dict:
        assert response.status_code == 200
        data = response.get_json()
        assert "success" in data["status"]
        assert len(data["data"]["workouts"]) == 1
        assert data["data"]["workouts"][0] == jsonify_dict(
            workout.serialize(user=user, light=False)
        )
        return data

    def assert_workout_file_is_not_found(
        self, response: "TestResponse", workout_short_id: str
    ) -> dict:
        return self.assert_404_with_message(
            response,
            f"no file for this workout (id: {workout_short_id})",
        )

    def assert_workout_for_geojson_is_not_found(
        self,
        response: "TestResponse",
        workout_short_id: str,
    ) -> None:
        data = self.assert_404_with_message(
            response, f"workout not found (id: {workout_short_id})"
        )

        assert data["data"]["geojson"] is None

    def assert_it_returns_geojson(
        self,
        response: "TestResponse",
        segment: "WorkoutSegment",
        *,
        as_list: bool = True,
    ) -> None:
        assert response.status_code == 200
        data = response.get_json()
        assert "success" in data["status"]
        assert (
            data["data"]["geojson"]
            == self.get_multilinestring_geojson_from_geom([segment.geom])
            if as_list
            else self.get_geojson_from_geom(segment.geom)
        )

    def assert_workout_for_chart_data_is_not_found(
        self,
        response: "TestResponse",
        workout_short_id: str,
    ) -> None:
        data = self.assert_404_with_message(
            response, f"workout not found (id: {workout_short_id})"
        )
        assert data["data"]["chart_data"] == ""

    @staticmethod
    def assert_it_returns_chart_data(
        response: "TestResponse", chart_data: List[Dict]
    ) -> None:
        assert response.status_code == 200
        data = response.get_json()
        assert "success" in data["status"]
        assert data["data"]["chart_data"] == chart_data


class GetWorkoutGpxAsFollowerMixin:
    @staticmethod
    def init_test_data_for_follower(
        workout: Workout,
        *,
        analysis_visibility: VisibilityLevel = VisibilityLevel.FOLLOWERS,
        map_visibility: VisibilityLevel,
        follower: User,
        followed: User,
    ) -> None:
        workout.original_file = "file.gpx"
        workout.workout_visibility = analysis_visibility
        workout.analysis_visibility = analysis_visibility
        workout.map_visibility = map_visibility
        followed.approves_follow_request_from(follower)


class GetWorkoutGpxPublicVisibilityMixin:
    @staticmethod
    def init_test_data_for_public_workout(
        workout: Workout,
        *,
        analysis_visibility: VisibilityLevel = VisibilityLevel.PUBLIC,
        map_visibility: VisibilityLevel,
    ) -> None:
        workout.original_file = "file.gpx"
        workout.workout_visibility = analysis_visibility
        workout.analysis_visibility = VisibilityLevel.PUBLIC
        workout.map_visibility = map_visibility


class TestGetWorkout(GenericWorkoutTestCase):
    """
    Generic tests, not associated with visibility levels
    """

    def test_it_returns_404_when_workout_is_not_found(
        self, app: Flask
    ) -> None:
        workout_short_id = self.random_short_id()
        client = app.test_client()

        response = client.get(self.route.format(workout_uuid=workout_short_id))

        self.assert_workout_is_not_found(response)

    def test_it_returns_404_when_workout_id_is_invalid(
        self, app: Flask
    ) -> None:
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid="invalid"),
        )

        self.assert_workout_is_not_found(response)

    def test_it_returns_403_when_auth_user_is_suspended(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)

    def test_it_returns_suspended_workout_when_auth_user_has_moderation_rights(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        user_2_moderator: User,
    ) -> None:
        """
        visibility levels allows moderator to access workout
        """
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(
            response, workout_cycling_user_1, user_2_moderator
        )

    def test_it_does_not_return_suspended_workout_when_visibilities_do_not_allow_it(  # noqa
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        user_2_moderator: User,
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)


class TestGetWorkoutAsWorkoutOwner(GenericWorkoutTestCase):
    def test_it_returns_owner_workout(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(response, workout_cycling_user_1, user_1)

    def test_it_returns_owner_workout_when_workout_is_suspended(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        workout_cycling_user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(response, workout_cycling_user_1, user_1)


class TestGetWorkoutAsFollower(CommentMixin, GenericWorkoutTestCase):
    @staticmethod
    def init_data_for_follower(
        workout: "Workout",
        *,
        follower_user: "User",
        followed_user: "User",
        workout_visibility: "VisibilityLevel" = VisibilityLevel.PRIVATE,
    ) -> None:
        followed_user.approves_follow_request_from(follower_user)
        workout.workout_visibility = workout_visibility

    def test_it_returns_404_when_workout_visibility_is_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
    ) -> None:
        self.init_data_for_follower(
            workout_cycling_user_2, followed_user=user_2, follower_user=user_1
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)

    @pytest.mark.parametrize(
        "input_desc,input_workout_level",
        [
            ("workout visibility: follower", VisibilityLevel.FOLLOWERS),
            ("workout visibility: public", VisibilityLevel.PUBLIC),
        ],
    )
    def test_it_returns_followed_user_workout(
        self,
        input_desc: str,
        input_workout_level: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
    ) -> None:
        self.init_data_for_follower(
            workout_cycling_user_2,
            followed_user=user_2,
            follower_user=user_1,
            workout_visibility=input_workout_level,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        data = self.assert_workout_is_found(
            response, workout_cycling_user_2, user_1
        )
        assert (
            data["data"]["workouts"][0]["workout_visibility"]
            == input_workout_level
        )

    def test_it_returns_404_when_workout_is_suspended_and_no_auth_user_comments(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        user_3: User,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
        follow_request_from_user_3_to_user_2: FollowRequest,
    ) -> None:
        self.init_data_for_follower(
            workout_cycling_user_2,
            followed_user=user_2,
            follower_user=user_1,
            workout_visibility=VisibilityLevel.FOLLOWERS,
        )
        user_2.approves_follow_request_from(user_3)
        self.create_comment(
            user_3,
            workout_cycling_user_2,
            text_visibility=VisibilityLevel.FOLLOWERS,
        )
        workout_cycling_user_2.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)

    def test_it_returns_workout_when_workout_is_suspended_and_auth_user_commented_workout(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
    ) -> None:
        """
        note: the workout is returned, but with limited data (see model)
        """
        self.init_data_for_follower(
            workout_cycling_user_2,
            followed_user=user_2,
            follower_user=user_1,
            workout_visibility=VisibilityLevel.FOLLOWERS,
        )
        self.create_comment(
            user_1,
            workout_cycling_user_2,
            text_visibility=VisibilityLevel.FOLLOWERS,
        )
        workout_cycling_user_2.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(response, workout_cycling_user_2, user_1)


class TestGetWorkoutAsUser(CommentMixin, GenericWorkoutTestCase):
    def test_it_returns_404_when_workout_is_suspended_and_no_auth_user_comments(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        user_3: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_2.suspends()
        self.create_comment(
            user_3,
            workout_cycling_user_2,
            text_visibility=VisibilityLevel.PUBLIC,
        )
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)

    def test_it_returns_another_user_workout_when_visibility_is_public(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(response, workout_cycling_user_2, user_1)

    def test_it_returns_404_when_workout_is_suspended_and_auth_user_commented_workout(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        """
        note: the workout is returned, but with limited data (see model)
        """
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        self.create_comment(
            user_1,
            workout_cycling_user_2,
            text_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_2.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_found(response, workout_cycling_user_2, user_1)

    @pytest.mark.parametrize(
        "input_desc,input_workout_level",
        [
            ("workout visibility: private", VisibilityLevel.PRIVATE),
            ("workout visibility: follower", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_workout_visibility_is_not_public(
        self,
        input_desc: str,
        input_workout_level: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = input_workout_level
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)

    def test_it_returns_404_when_auth_user_is_blocked_by_workout_owner(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_2: Workout,
    ) -> None:
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        user_2.blocks_user(user_1)
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_is_not_found(response)


class TestGetWorkoutAsUnauthenticatedUser(GenericWorkoutTestCase):
    @pytest.mark.parametrize(
        "input_desc,input_workout_level",
        [
            ("workout visibility: private", VisibilityLevel.PRIVATE),
            ("workout visibility: follower", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_workout_visibility_is_not_public(
        self,
        input_desc: str,
        input_workout_level: VisibilityLevel,
        app: Flask,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.workout_visibility = input_workout_level
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
        )

        self.assert_workout_is_not_found(response)

    def test_it_returns_workout_when_visibility_is_public(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
        )

        self.assert_workout_is_found(response, workout_cycling_user_1)


class TestGetWorkoutGpx(WorkoutApiTestCaseMixin):
    route = "/api/workouts/{workout_uuid}/gpx"

    def test_it_returns_410(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        assert response.status_code == 410


class GetWorkoutGeoJSONTestCase(GenericWorkoutTestCase):
    route = "/api/workouts/{workout_uuid}/geojson"


class TestGetWorkoutGeoJson(GetWorkoutGeoJSONTestCase):
    """
    Generic tests, not associated with visibility levels
    """

    def test_it_returns_404_when_workout_id_is_invalid(
        self, app: Flask
    ) -> None:
        random_short_id = "invalid"
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=random_short_id),
        )

        self.assert_workout_for_geojson_is_not_found(response, random_short_id)

    def test_it_returns_404_if_workout_does_not_exist(
        self, app: Flask
    ) -> None:
        random_short_id = self.random_short_id()
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=random_short_id),
        )

        self.assert_workout_for_geojson_is_not_found(response, random_short_id)

    def test_it_returns_404_when_workout_do_not_have_file(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_file_is_not_found(
            response, workout_cycling_user_1.short_id
        )

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
    ) -> None:
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        with patch(
            "builtins.open",
            new_callable=mock_open,
            read_data=self.random_string(),
        ) as open_mock:
            response = client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1_with_coordinates.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        self.assert_403(response)
        open_mock.assert_not_called()

    def test_it_returns_suspended_workout_geojson_when_auth_user_has_moderation_rights(  # noqa
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        user_2_moderator: User,
    ) -> None:
        """
        visibility levels allows moderator to access workout
        """
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.map_visibility = (
            VisibilityLevel.PUBLIC
        )
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response, workout_cycling_user_1_segment_0_with_coordinates
        )

    def test_it_does_not_return_suspended_workout_geojson_when_visibility_do_not_allow_it(  # noqa
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        user_2_moderator: User,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        workout_cycling_user_1_with_coordinates.map_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutGeoJsonAsWorkoutOwner(GetWorkoutGeoJSONTestCase):
    @pytest.mark.parametrize(
        "input_workout_suspended_at",
        [
            None,
            datetime(year=2026, month=12, day=1, tzinfo=timezone.utc),
        ],
    )
    def test_it_returns_owner_workout_geojson(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_workout_suspended_at: datetime | None,
    ) -> None:
        workout_cycling_user_1_with_coordinates.suspended_at = (
            input_workout_suspended_at
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response, workout_cycling_user_1_segment_0_with_coordinates
        )

    def test_it_returns_404_when_segment_has_no_coordinates(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "geojson not found")


class TestGetWorkoutGeoJsonAsFollower(
    GetWorkoutGeoJSONTestCase, GetWorkoutGpxAsFollowerMixin
):
    def test_it_returns_404_when_map_visibility_is_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
            ("map visibility: public", VisibilityLevel.PUBLIC),
        ],
    )
    def test_it_returns_followed_user_workout_geojson(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response, workout_cycling_user_1_segment_0_with_coordinates
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.FOLLOWERS,
            follower=user_2,
            followed=user_1,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.FOLLOWERS,
            follower=user_2,
            followed=user_1,
        )
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutGeoJsonAsUser(
    GetWorkoutGeoJSONTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: private", VisibilityLevel.PRIVATE),
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_geojson_when_map_visibility_is_public(
        self,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response, workout_cycling_user_1_segment_0_with_coordinates
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutGeoJsonAsUnauthenticatedUser(
    GetWorkoutGeoJSONTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: private", VisibilityLevel.PRIVATE),
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_gpx_when_map_visibility_is_public(
        self,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_it_returns_geojson(
            response, workout_cycling_user_1_segment_0_with_coordinates
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        user_1.suspends()
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class GetWorkoutSegmentGeoJSONTestCase(GenericWorkoutTestCase, GeometryMixin):
    route = "/api/workouts/{workout_uuid}/geojson/segment/{segment_id}"


class TestGetWorkoutSegmentGeoJson(GetWorkoutSegmentGeoJSONTestCase):
    """
    Generic tests, not associated with visibility levels
    """

    def test_it_returns_404_if_workout_does_not_exist(
        self, app: Flask, user_1: User
    ) -> None:
        random_short_id = self.random_short_id()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=random_short_id, segment_id=self.random_short_id()
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(response, random_short_id)

    def test_it_returns_404_if_segment_id_is_invalid(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id="invalid",
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "geojson not found")

    def test_it_returns_404_if_workout_does_not_have_file(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=self.random_short_id(),
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_file_is_not_found(
            response, workout_cycling_user_1.short_id
        )

    def test_it_returns_404_when_segment_does_not_have_coordinates(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=workout_cycling_user_1_segment.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "geojson not found")

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: Workout,
    ) -> None:
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=workout_cycling_user_1_segment.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)


class TestGetWorkoutSegmentGeoJsonAsWorkoutOwner(
    GetWorkoutSegmentGeoJSONTestCase
):
    def test_it_returns_owner_workout_geojson(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        workout_cycling_user_1_with_coordinates.original_file = "file.gpx"
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response,
            workout_cycling_user_1_segment_0_with_coordinates,
            as_list=False,
        )


class TestGetWorkoutSegmentGeoJsonAsFollower(
    GetWorkoutSegmentGeoJSONTestCase, GetWorkoutGpxAsFollowerMixin
):
    def test_it_returns_404_when_map_visibility_is_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
            ("map visibility: public", VisibilityLevel.PUBLIC),
        ],
    )
    def test_it_returns_followed_user_workout_gpx(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response,
            workout_cycling_user_1_segment_0_with_coordinates,
            as_list=False,
        )


class TestGetWorkoutSegmentGeoJsonAsUser(
    GetWorkoutSegmentGeoJSONTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: private", VisibilityLevel.PRIVATE),
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_geojson_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_geojson_when_map_visibility_is_public(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_geojson(
            response,
            workout_cycling_user_1_segment_0_with_coordinates,
            as_list=False,
        )


class TestGetWorkoutSegmentGeoJsonAsUnauthenticatedUser(
    GetWorkoutSegmentGeoJSONTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_map_visibility",
        [
            ("map visibility: private", VisibilityLevel.PRIVATE),
            ("map visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_map_visibility: VisibilityLevel,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=input_map_visibility,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
        )

        self.assert_workout_for_geojson_is_not_found(
            response,
            workout_cycling_user_1_with_coordinates.short_id,
        )

    def test_it_returns_gpx_when_map_visibility_is_public(
        self,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
        )

        self.assert_it_returns_geojson(
            response,
            workout_cycling_user_1_segment_0_with_coordinates,
            as_list=False,
        )


class GetWorkoutChartDataTestCase(GenericWorkoutTestCase):
    route = "/api/workouts/{workout_uuid}/chart_data"


class TestGetWorkoutChartData(GetWorkoutChartDataTestCase):
    """
    Generic tests, not associated with visibility levels
    """

    def test_it_returns_404_if_workout_does_not_exist(
        self, app: Flask, user_1: User
    ) -> None:
        random_short_id = self.random_short_id()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=random_short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, random_short_id
        )

    def test_it_returns_404_if_segment_id_is_invalid(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        workout_short_id = "invalid"
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_short_id
        )

    def test_it_returns_404_if_workout_does_not_have_file(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_file_is_not_found(
            response, workout_cycling_user_1.short_id
        )

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: Workout,
    ) -> None:
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=workout_cycling_user_1_segment.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)

    def test_it_returns_suspended_workout_chart_data_when_auth_user_has_moderation_rights(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2_moderator: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        """
        visibility levels allows moderator to access workout
        """
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )

    def test_it_does_not_return_suspended_workout_chart_data_when_visibilities_do_not_allow_it(  # noqa
        self,
        app: Flask,
        user_1: User,
        user_2_moderator: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.FOLLOWERS
        )
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2_moderator.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutChartDataAsWorkoutOwner(GetWorkoutChartDataTestCase):
    def test_it_returns_owner_workout_chart_data(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data: List[Dict],
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )
        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response, workout_cycling_user_1_segment_0_chart_data
        )


class TestGetWorkoutChartDataAsFollower(
    GetWorkoutChartDataTestCase, GetWorkoutGpxAsFollowerMixin
):
    def test_it_returns_404_when_analysis_visibility_is_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PRIVATE,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
            ("analysis visibility: public", VisibilityLevel.PUBLIC),
        ],
    )
    def test_it_returns_chart_data_when_visibility_to_follower(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr: List[Dict],
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.FOLLOWERS,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response, workout_cycling_user_1_segment_0_chart_data_wo_hr
        )

    def test_it_returns_chart_data_when_map_visibility_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.FOLLOWERS,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )

    @pytest.mark.parametrize(
        "input_hr_visibility,expected_can_see_heart_rate",
        [
            (VisibilityLevel.FOLLOWERS, True),
            (VisibilityLevel.PRIVATE, False),
        ],
    )
    def test_it_calls_get_chart_data_from_gpx_when_user_can_not_see_heart_rate(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
        input_hr_visibility: VisibilityLevel,
        expected_can_see_heart_rate: bool,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
            follower=user_2,
            followed=user_1,
        )
        user_1.hr_visibility = input_hr_visibility
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        with (
            patch(
                "fittrackee.workouts.workouts.get_chart_data",
                return_value=[],
            ) as get_chart_data_mock,
        ):
            client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1_with_coordinates.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        get_chart_data_mock.assert_called_once_with(
            workout_cycling_user_1_with_coordinates,
            user=user_2,
            can_see_heart_rate=expected_can_see_heart_rate,
            can_see_map_data=True,
            segment_short_id=None,
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
            follower=user_2,
            followed=user_1,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
            follower=user_2,
            followed=user_1,
        )
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutChartDataAsUser(
    GetWorkoutChartDataTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: private", VisibilityLevel.PRIVATE),
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_analysis_visibility_is_not_public(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.FOLLOWERS,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    @pytest.mark.parametrize(
        "input_hr_visibility,expected_can_see_heart_rate",
        [
            (VisibilityLevel.PUBLIC, True),
            (VisibilityLevel.FOLLOWERS, False),
        ],
    )
    def test_it_calls_get_chart_data_from_gpx_when_user_can_not_see_heart_rate(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_hr_visibility: VisibilityLevel,
        expected_can_see_heart_rate: bool,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        user_1.hr_visibility = input_hr_visibility
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        with (
            patch(
                "fittrackee.workouts.workouts.get_chart_data",
                return_value=[],
            ) as get_chart_data_mock,
        ):
            client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1_with_coordinates.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        get_chart_data_mock.assert_called_once_with(
            workout_cycling_user_1_with_coordinates,
            user=user_2,
            can_see_heart_rate=expected_can_see_heart_rate,
            can_see_map_data=False,
            segment_short_id=None,
        )

    def test_it_returns_chart_data_when_analysis_visibility_is_public(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.FOLLOWERS,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )

    def test_it_returns_chart_data_when_map_visibility_is_public(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr: List[Dict],
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response, workout_cycling_user_1_segment_0_chart_data_wo_hr
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutChartDataAsUnauthenticatedUser(
    GetWorkoutChartDataTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: private", VisibilityLevel.PRIVATE),
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    @pytest.mark.parametrize(
        "input_hr_visibility,expected_can_see_heart_rate",
        [
            (VisibilityLevel.PUBLIC, True),
            (VisibilityLevel.FOLLOWERS, False),
        ],
    )
    def test_it_calls_get_chart_data_when_user_can_not_see_heart_rate(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        input_hr_visibility: VisibilityLevel,
        expected_can_see_heart_rate: bool,
    ) -> None:
        workout_cycling_user_1_with_coordinates.workout_visibility = (
            VisibilityLevel.PUBLIC
        )
        workout_cycling_user_1_with_coordinates.analysis_visibility = (
            VisibilityLevel.PUBLIC
        )
        user_1.hr_visibility = input_hr_visibility
        client = app.test_client()

        with (
            patch(
                "fittrackee.workouts.workouts.get_chart_data",
                return_value=[],
            ) as get_chart_data_mock,
        ):
            client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1_with_coordinates.short_id
                )
            )

        get_chart_data_mock.assert_called_once_with(
            workout_cycling_user_1_with_coordinates,
            user=None,
            can_see_heart_rate=expected_can_see_heart_rate,
            can_see_map_data=False,
            segment_short_id=None,
        )

    def test_it_returns_chart_data_when_map_visibility_is_public(
        self,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        workout_cycling_user_1_with_coordinates.suspends()
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PUBLIC,
        )
        user_1.suspends()
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id
            ),
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )


class TestGetWorkoutSegmentGpx(WorkoutApiTestCaseMixin):
    route = "/api/workouts/{workout_uuid}/gpx/segment/{segment_id}"

    def test_it_returns_410(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id, segment_id=1
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )
        assert response.status_code == 410


class GetWorkoutSegmentChartDataTestCase(GenericWorkoutTestCase):
    route = "/api/workouts/{workout_uuid}/chart_data/segment/{segment_id}"


class TestGetWorkoutSegmentChartData(GetWorkoutSegmentChartDataTestCase):
    """
    Generic tests, not associated with visibility levels
    """

    def test_it_returns_404_if_workout_does_not_exist(
        self, app: Flask, user_1: User
    ) -> None:
        random_short_id = self.random_short_id()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=random_short_id, segment_id=self.random_short_id()
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, random_short_id
        )

    def test_it_returns_404_when_segment_id_is_invalid(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id="invalid",
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "workout segment not found")

    def test_it_returns_404_when_workout_have_no_chart_data(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_short_id = workout_cycling_user_1.short_id
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_short_id, segment_id=1),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response, f"no file for this workout (id: {workout_short_id})"
        )

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id, segment_id=1
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)


class TestGetWorkoutSegmentChartDataAsWorkoutOwner(
    GetWorkoutSegmentChartDataTestCase
):
    def test_it_returns_chart_data(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )
        chart_data: List = []
        workout_cycling_user_1.original_file = "file.gpx"
        with (
            patch("builtins.open", new_callable=mock_open),
            patch(
                "fittrackee.workouts.workouts.get_chart_data",
                return_value=chart_data,
            ),
        ):
            response = client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1.short_id, segment_id=1
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        self.assert_it_returns_chart_data(response, chart_data)


class TestGetWorkoutSegmentChartDataAsFollower(
    GetWorkoutSegmentChartDataTestCase, GetWorkoutGpxAsFollowerMixin
):
    def test_it_returns_404_when_analysis_visibility_is_private(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1,
            analysis_visibility=VisibilityLevel.PRIVATE,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=workout_cycling_user_1_segment.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1.short_id
        )

    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
            ("analysis visibility: public", VisibilityLevel.PUBLIC),
        ],
    )
    def test_it_returns_chart_data_for_follower_user_workout(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_1_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        self.init_test_data_for_follower(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.PRIVATE,
            follower=user_2,
            followed=user_1,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )
        workout_cycling_user_1_with_coordinates.original_file = "file.gpx"

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )


class TestGetWorkoutSegmentChartDataAsUser(
    GetWorkoutSegmentChartDataTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: private", VisibilityLevel.PRIVATE),
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_analysis_visibility_is_not_public(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1_with_coordinates.short_id
        )

    def test_it_returns_chart_data_when_analysis_visibility_is_public(
        self,
        app: Flask,
        user_2: User,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )
        workout_cycling_user_1_with_coordinates.original_file = "file.gpx"

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )


class TestGetWorkoutSegmentChartDataAsUnauthenticatedUser(
    GetWorkoutSegmentChartDataTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    @pytest.mark.parametrize(
        "input_desc,input_analysis_visibility",
        [
            ("analysis visibility: private", VisibilityLevel.PRIVATE),
            ("analysis visibility: followers_only", VisibilityLevel.FOLLOWERS),
        ],
    )
    def test_it_returns_404_when_map_visibility_is_not_public(
        self,
        input_desc: str,
        input_analysis_visibility: VisibilityLevel,
        app: Flask,
        workout_cycling_user_1: Workout,
        workout_cycling_user_1_segment: WorkoutSegment,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1,
            analysis_visibility=input_analysis_visibility,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1.short_id,
                segment_id=workout_cycling_user_1_segment.short_id,
            ),
        )

        self.assert_workout_for_chart_data_is_not_found(
            response, workout_cycling_user_1.short_id
        )

    def test_it_returns_chart_data_when_analysis_visibility_is_public(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1_with_coordinates: Workout,
        workout_cycling_user_1_segment_0_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_1_with_coordinates: WorkoutSegment,
        workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords: List[
            Dict
        ],
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1_with_coordinates,
            analysis_visibility=VisibilityLevel.PUBLIC,
            map_visibility=VisibilityLevel.PRIVATE,
        )
        client = app.test_client()

        response = client.get(
            self.route.format(
                workout_uuid=workout_cycling_user_1_with_coordinates.short_id,
                segment_id=workout_cycling_user_1_segment_0_with_coordinates.short_id,
            ),
        )

        self.assert_it_returns_chart_data(
            response,
            workout_cycling_user_1_segment_0_chart_data_wo_hr_and_wo_coords,
        )


class TestGetWorkoutMap(WorkoutApiTestCaseMixin):
    def test_it_returns_404_if_workout_has_no_map(self, app: Flask) -> None:
        client = app.test_client()
        response = client.get(f"/api/workouts/map/{self.random_string()}")

        self.assert_404_with_message(response, "Map file does not exist")

    def test_it_returns_403_if_user_is_suspended(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        workout_cycling_user_1.map_id = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            f"/api/workouts/map/{workout_cycling_user_1.map_id}",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)

    def test_it_calls_send_from_directory_if_workout_has_map(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        map_id = self.random_string()
        map_file_path = self.random_string()
        workout_cycling_user_1.map_id = map_id
        workout_cycling_user_1.map = map_file_path
        workout_cycling_user_1.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_1.map_visibility = VisibilityLevel.PUBLIC
        client = app.test_client()

        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            response = client.get(f"/api/workouts/map/{map_id}")

        assert response.status_code == 200
        mock.assert_called_once_with(
            app.config["UPLOAD_FOLDER"], map_file_path
        )

    def test_it_returns_404_if_map_file_not_found(
        self, app: Flask, user_1: User, workout_cycling_user_1: Workout
    ) -> None:
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            f"/api/workouts/map/{map_ip}",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "Map file does not exist")

    def test_it_returns_404_if_map_file_is_not_visible_for_unauthenticated_user(  # noqa
        self, app: Flask, workout_cycling_user_1: Workout
    ) -> None:
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        client = app.test_client()

        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            response = client.get(f"/api/workouts/map/{map_ip}")

        mock.assert_not_called()
        self.assert_404_with_message(response, "Map file does not exist")

    def test_it_returns_404_if_map_file_is_not_visible_for_authenticated_user(
        self,
        app: Flask,
        workout_cycling_user_1: Workout,
        user_2: User,
    ) -> None:
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            f"/api/workouts/map/{map_ip}",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            response = client.get(f"/api/workouts/map/{map_ip}")

        mock.assert_not_called()
        self.assert_404_with_message(response, "Map file does not exist")

    def test_it_returns_map_file_when_user_is_a_follower(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        user_1.approves_follow_request_from(user_2)
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )
        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            response = client.get(
                f"/api/workouts/map/{map_ip}",
                headers={"X-CSRF-TOKEN": auth_token},
            )

        mock.assert_called_once()
        assert response.status_code == 200

    def test_it_returns_404_when_workout_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        user_1.approves_follow_request_from(user_2)
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            f"/api/workouts/map/{map_ip}",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "Map file does not exist")

    def test_it_returns_404_when_workout_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        workout_cycling_user_1: Workout,
        follow_request_from_user_2_to_user_1: FollowRequest,
    ) -> None:
        user_1.approves_follow_request_from(user_2)
        map_ip = self.random_string()
        workout_cycling_user_1.map = self.random_string()
        workout_cycling_user_1.map_id = map_ip
        workout_cycling_user_1.workout_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.analysis_visibility = VisibilityLevel.FOLLOWERS
        workout_cycling_user_1.map_visibility = VisibilityLevel.FOLLOWERS
        user_1.suspends()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_2.email
        )

        response = client.get(
            f"/api/workouts/map/{map_ip}",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "Map file does not exist")


class TestWorkoutScope(WorkoutApiTestCaseMixin):
    @pytest.mark.parametrize(
        "endpoint",
        [
            "/api/workouts/{workout_short_id}",
            "/api/workouts/{workout_short_id}/gpx",
            "/api/workouts/{workout_short_id}/chart_data",
            "/api/workouts/{workout_short_id}/gpx/segment/1",
            "/api/workouts/{workout_short_id}/chart_data/segment/1",
            "/api/workouts/map/fa33f4d996844a5c73ecd1ae",
        ],
    )
    def test_expected_scope_is_workouts_read(
        self, app: Flask, user_1: User, endpoint: str
    ) -> None:
        self.assert_response_scope(
            app=app,
            user=user_1,
            client_method="get",
            endpoint=endpoint.format(workout_short_id=self.random_short_id()),
            invalid_scope="workouts:write",
            expected_endpoint_scope="workouts:read",
        )


class DownloadWorkoutGpxTestCase(WorkoutApiTestCaseMixin):
    route = "/api/workouts/{workout_uuid}/gpx/download"


class TestDownloadWorkoutGpxAsWorkoutOwner(DownloadWorkoutGpxTestCase):
    def test_it_returns_404_if_workout_does_not_have_file(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "no original file for workout")

    def test_it_returns_500_if_workout_has_no_segments(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.original_file = "file.tcx"
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_500(response, "No segments")

    def test_it_calls_send_from_directory_if_original_file_is_gpx(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        gpx_file_path = "file.gpx"
        workout_cycling_user_1.original_file = gpx_file_path
        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            client, auth_token = self.get_test_client_and_auth_token(
                app, user_1.email
            )

            client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        mock.assert_called_once_with(
            app.config["UPLOAD_FOLDER"],
            gpx_file_path,
            mimetype="application/gpx+xml",
            as_attachment=True,
        )

    def test_it_calls_generate_gpx_if_original_file_is_not_gpx(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        gpx_file: str,
    ) -> None:
        tcx_file_path = "file.tcx"
        workout_cycling_user_1.original_file = tcx_file_path
        with patch(
            "fittrackee.workouts.workouts.generate_gpx",
            return_value=gpx_file,
        ) as mock:
            client, auth_token = self.get_test_client_and_auth_token(
                app, user_1.email
            )

            response = client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        mock.assert_called_once_with(workout_cycling_user_1)
        assert response.status_code == 200
        assert response.mimetype == "application/gpx+xml"
        assert (
            response.headers["Content-Disposition"]
            == "attachment; filename=file.gpx"
        )
        assert response.data.decode() == gpx_file

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.original_file = "file.gpx"
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)

    def test_expected_scope_is_workouts_read(
        self, app: Flask, user_1: User
    ) -> None:
        self.assert_response_scope(
            app=app,
            user=user_1,
            client_method="get",
            endpoint=self.route.format(workout_uuid=self.random_short_id()),
            invalid_scope="workouts:write",
            expected_endpoint_scope="workouts:read",
        )


class TestDownloadWorkoutGpxAsFollower(DownloadWorkoutGpxTestCase):
    def test_it_returns_404_for_followed_user_workout(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
    ) -> None:
        user_2.approves_follow_request_from(user_1)
        workout_cycling_user_2.original_file = "file.gpx"
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_2.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_2.map_visibility = VisibilityLevel.PUBLIC
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response,
            f"workout not found (id: {workout_cycling_user_2.short_id})",
        )


class TestDownloadWorkoutGpxAsUser(
    DownloadWorkoutGpxTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    def test_it_returns_404_if_workout_does_not_exist(
        self,
        app: Flask,
        user_1: User,
    ) -> None:
        random_short_id = self.random_short_id()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=random_short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response, f"workout not found (id: {random_short_id})"
        )

    def test_it_returns_404_for_another_user_workout(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_2, map_visibility=VisibilityLevel.PUBLIC
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response,
            f"workout not found (id: {workout_cycling_user_2.short_id})",
        )


class TestDownloadWorkoutGpxAsUnauthenticatedUser(
    DownloadWorkoutGpxTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    def test_it_returns_401_when_user_is_not_authenticated(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1, map_visibility=VisibilityLevel.PUBLIC
        )
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
        )

        self.assert_401(response)


class DownloadWorkoutOriginalFileTestCase(WorkoutApiTestCaseMixin):
    route = "/api/workouts/{workout_uuid}/original/download"


class TestDownloadWorkoutOriginalFileAsWorkoutOwner(
    DownloadWorkoutOriginalFileTestCase
):
    def test_it_returns_404_if_workout_does_not_have_original_file(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(response, "no original file for workout")

    @pytest.mark.parametrize(
        "input_extension,expected_mimetype",
        [
            ("gpx", "application/gpx+xml"),
            ("kml", "application/vnd.google-earth.kml+xml"),
            ("kmz", "application/vnd.google-earth.kmz"),
            ("tcx", "application/vnd.garmin.tcx+xml"),
            ("fit", "application/vnd.ant.fit"),
        ],
    )
    def test_it_calls_send_from_directory_if_workout_has_original_file(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
        input_extension: str,
        expected_mimetype: str,
    ) -> None:
        workout_cycling_user_1.original_file = f"file.{input_extension}"
        with patch(
            "fittrackee.workouts.workouts.send_from_directory",
            return_value="file",
        ) as mock:
            client, auth_token = self.get_test_client_and_auth_token(
                app, user_1.email
            )

            client.get(
                self.route.format(
                    workout_uuid=workout_cycling_user_1.short_id
                ),
                headers={"X-CSRF-TOKEN": auth_token},
            )

        mock.assert_called_once_with(
            app.config["UPLOAD_FOLDER"],
            workout_cycling_user_1.original_file,
            mimetype=expected_mimetype,
            as_attachment=True,
        )

    def test_it_returns_403_when_auth_user_is_suspended(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        workout_cycling_user_1.original_file = "file.tcx"
        user_1.suspends()
        db.session.commit()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_403(response)

    def test_expected_scope_is_workouts_read(
        self, app: Flask, user_1: User
    ) -> None:
        self.assert_response_scope(
            app=app,
            user=user_1,
            client_method="get",
            endpoint=self.route.format(workout_uuid=self.random_short_id()),
            invalid_scope="workouts:write",
            expected_endpoint_scope="workouts:read",
        )


class TestDownloadWorkoutOriginalFileAsFollower(
    DownloadWorkoutOriginalFileTestCase
):
    def test_it_returns_404_for_followed_user_workout(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
        follow_request_from_user_1_to_user_2: FollowRequest,
    ) -> None:
        user_2.approves_follow_request_from(user_1)
        workout_cycling_user_2.original_file = "file.tcx"
        workout_cycling_user_2.workout_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_2.analysis_visibility = VisibilityLevel.PUBLIC
        workout_cycling_user_2.map_visibility = VisibilityLevel.PUBLIC
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response,
            f"workout not found (id: {workout_cycling_user_2.short_id})",
        )


class TestDownloadWorkoutOriginalFileAsUser(
    DownloadWorkoutGpxTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    def test_it_returns_404_if_workout_does_not_exist(
        self,
        app: Flask,
        user_1: User,
    ) -> None:
        random_short_id = self.random_short_id()
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=random_short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response, f"workout not found (id: {random_short_id})"
        )

    def test_it_returns_404_for_another_user_workout(
        self,
        app: Flask,
        user_1: User,
        user_2: User,
        sport_1_cycling: Sport,
        workout_cycling_user_2: Workout,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_2, map_visibility=VisibilityLevel.PUBLIC
        )
        client, auth_token = self.get_test_client_and_auth_token(
            app, user_1.email
        )

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_2.short_id),
            headers={"X-CSRF-TOKEN": auth_token},
        )

        self.assert_404_with_message(
            response,
            f"workout not found (id: {workout_cycling_user_2.short_id})",
        )


class TestDownloadWorkoutOriginalFileAsUnauthenticatedUser(
    DownloadWorkoutGpxTestCase, GetWorkoutGpxPublicVisibilityMixin
):
    def test_it_returns_404(
        self,
        app: Flask,
        user_1: User,
        sport_1_cycling: Sport,
        workout_cycling_user_1: Workout,
    ) -> None:
        self.init_test_data_for_public_workout(
            workout_cycling_user_1, map_visibility=VisibilityLevel.PUBLIC
        )
        client = app.test_client()

        response = client.get(
            self.route.format(workout_uuid=workout_cycling_user_1.short_id),
        )

        self.assert_401(response)
