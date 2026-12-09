import json
import os
import shutil
import tempfile
import time
from datetime import datetime, timedelta, timezone
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union
from unittest.mock import Mock, patch
from urllib.parse import parse_qs
from uuid import uuid4

import jwt
from flask import Flask, current_app
from flask.testing import FlaskClient
from flask_jwt_extended import decode_token
from geoalchemy2.shape import to_shape
from shapely import to_geojson
from shapely.geometry.multilinestring import MultiLineString
from sqlalchemy.dialects.postgresql import insert
from urllib3.util import parse_url
from werkzeug.datastructures import FileStorage
from werkzeug.test import TestResponse

from fittrackee import db
from fittrackee.comments.models import Comment
from fittrackee.federation.models import Actor
from fittrackee.files import get_absolute_file_path
from fittrackee.media.models import Media
from fittrackee.oauth2.client import create_oauth2_client
from fittrackee.oauth2.models import OAuth2Client, OAuth2Token
from fittrackee.oauth2.server import CustomResourceProtector
from fittrackee.reports.models import Report, ReportAction, ReportActionAppeal
from fittrackee.users.models import (
    User,
    UserSportPreferenceEquipment,
    UserTask,
)
from fittrackee.utils import encode_uuid
from fittrackee.workouts.models import Workout

from .custom_asserts import (
    assert_errored_response,
    assert_oauth_errored_response,
)
from .utils import (
    TEST_OAUTH_CLIENT_METADATA,
    get_date_string,
    random_email,
    random_int,
    random_string,
    random_uri,
)

if TYPE_CHECKING:
    from geoalchemy2.elements import WKBElement
    from requests.structures import CaseInsensitiveDict

    from fittrackee.equipments.models import Equipment
    from fittrackee.users.models import UserSportPreference


class BaseTestMixin:
    @staticmethod
    def assert_call_kwargs_keys_equal(mock: Mock, expected_keys: List) -> None:
        _, call_kwargs = mock.call_args
        assert list(call_kwargs.keys()) == expected_keys

    @staticmethod
    def assert_dict_contains_subset(container: Dict, subset: Dict) -> None:
        assert subset.items() <= container.items()


class RandomMixin:
    @staticmethod
    def random_string(
        length: Optional[int] = None,
        prefix: Optional[str] = None,
        suffix: Optional[str] = None,
    ) -> str:
        return random_string(length, prefix, suffix)

    @staticmethod
    def random_uri(scheme: str = "https://", tld: str = ".social") -> str:
        return random_uri(scheme, tld)

    @staticmethod
    def random_email() -> str:
        return random_email()

    @staticmethod
    def random_int(min_value: int = 0, max_value: int = 999999) -> int:
        return random_int(min_value, max_value)

    @staticmethod
    def random_short_id() -> str:
        return encode_uuid(uuid4())

    @staticmethod
    def get_date_string(
        *,
        date_format: Optional[str] = None,
        date: Optional[datetime] = None,
    ) -> str:
        return get_date_string(
            date_format if date_format else "%a, %d %b %Y %H:%M:%S GMT", date
        )


class OAuth2Mixin(RandomMixin):
    @staticmethod
    def create_oauth2_client(
        user: User,
        metadata: Optional[Dict] = None,
        scope: Optional[str] = None,
    ) -> OAuth2Client:
        client_metadata = (
            TEST_OAUTH_CLIENT_METADATA if metadata is None else metadata
        )
        if scope is not None:
            client_metadata["scope"] = scope
        oauth_client = create_oauth2_client(client_metadata, user)
        db.session.add(oauth_client)
        db.session.commit()
        return oauth_client

    def create_oauth2_token(
        self,
        oauth_client: OAuth2Client,
        issued_at: Optional[int] = None,
        access_token_revoked_at: Optional[int] = 0,
        expires_in: Optional[int] = 1000,
    ) -> OAuth2Token:
        issued_at = issued_at if issued_at else int(time.time())
        token = OAuth2Token(
            client_id=oauth_client.client_id,
            access_token=self.random_string(),
            refresh_token=self.random_string(),
            issued_at=issued_at,
            access_token_revoked_at=access_token_revoked_at,
            expires_in=expires_in,
        )
        db.session.add(token)
        db.session.commit()
        return token


class ApiTestCaseMixin(OAuth2Mixin, RandomMixin):
    @staticmethod
    def _get_client_and_login_response(
        app: Flask, user_email: Optional[str]
    ) -> Tuple[FlaskClient, TestResponse]:
        if not user_email:
            raise Exception("Invalid user email")
        client = app.test_client()
        login_response = client.post(
            "/api/auth/login",
            data=json.dumps(
                dict(
                    email=user_email,
                    password="12345678",
                )
            ),
            content_type="application/json",
        )
        return client, login_response

    @staticmethod
    def get_response_tokens(
        response: TestResponse, tokens_name: List[str]
    ) -> List[str]:
        tokens = []
        for header in response.headers.getlist("Set-Cookie"):
            for token_name in tokens_name:
                if header.startswith(token_name):
                    tokens.append(
                        header.split(";")[0].replace(f"{token_name}=", "")
                    )
        return tokens

    @staticmethod
    def get_client_tokens(
        client: "FlaskClient", cookie_names: List[str]
    ) -> List[str]:
        if not client._cookies:
            return []
        return [
            cookie.value
            for cookie in client._cookies.values()
            if cookie.key in cookie_names
        ]

    def get_test_client_and_tokens(
        self, app: Flask, user_email: Optional[str]
    ) -> Tuple[FlaskClient, str, str]:
        if not user_email:
            raise Exception("Invalid user email")
        client, resp_login = self._get_client_and_login_response(
            app, user_email
        )

        access_token_cookie, csrf_access_token = self.get_response_tokens(
            resp_login, ["access_token_cookie", "csrf_access_token"]
        )

        return client, access_token_cookie, csrf_access_token

    def get_test_client_and_auth_token(
        self, app: Flask, user_email: Optional[str]
    ) -> Tuple[FlaskClient, str]:
        """To rename"""
        if not user_email:
            raise Exception("Invalid user email")
        client, resp_login = self._get_client_and_login_response(
            app, user_email
        )
        token = self.get_response_tokens(resp_login, ["csrf_access_token"])
        return client, token[0]

    @staticmethod
    def authorize_client(
        client: FlaskClient,
        oauth_client: OAuth2Client,
        auth_token: str,
        scope: Optional[str] = None,
        code_challenge: Optional[Dict] = None,
    ) -> Union[List[str], str]:
        if code_challenge is None:
            code_challenge = {}
        response = client.post(
            "/api/oauth/authorize",
            data={
                "client_id": oauth_client.client_id,
                "confirm": True,
                "response_type": "code",
                "scope": "read" if not scope else scope,
                **code_challenge,
            },
            headers={
                "X-CSRF-TOKEN": auth_token,
                "content_type": "multipart/form-data",
            },
        )
        data = json.loads(response.data.decode())
        parsed_url = parse_url(data["redirect_url"])
        code = parse_qs(parsed_url.query).get("code", "")
        return code

    def create_oauth2_client_and_issue_token(
        self, app: Flask, user: User, scope: Optional[str] = None
    ) -> Tuple[FlaskClient, OAuth2Client, str, str]:
        client, auth_token = self.get_test_client_and_auth_token(
            app, user.email
        )
        oauth_client = self.create_oauth2_client(user, scope=scope)
        code = self.authorize_client(
            client, oauth_client, auth_token, scope=scope
        )
        response = client.post(
            "/api/oauth/token",
            data={
                "client_id": oauth_client.client_id,
                "client_secret": oauth_client.client_secret,
                "grant_type": "authorization_code",
                "code": code,
            },
            headers=dict(content_type="multipart/form-data"),
        )
        data = json.loads(response.data.decode())
        return client, oauth_client, data.get("access_token"), auth_token

    @staticmethod
    def assert_400(
        response: TestResponse,
        error_message: Optional[str] = "invalid payload",
        status: Optional[str] = "error",
    ) -> Dict:
        return assert_errored_response(
            response, 400, error_message=error_message, status=status
        )

    @staticmethod
    def assert_401(
        response: TestResponse,
        error_message: Optional[str] = "provide a valid auth token",
    ) -> Dict:
        return assert_errored_response(
            response, 401, error_message=error_message
        )

    @staticmethod
    def assert_403(
        response: TestResponse,
        error_message: Optional[str] = "you do not have permissions",
    ) -> Dict:
        return assert_errored_response(response, 403, error_message)

    @staticmethod
    def assert_404(response: TestResponse) -> Dict:
        return assert_errored_response(response, 404, status="not found")

    @staticmethod
    def assert_404_with_entity(response: TestResponse, entity: str) -> Dict:
        error_message = f"{entity} does not exist"
        return assert_errored_response(
            response, 404, error_message=error_message, status="not found"
        )

    @staticmethod
    def assert_404_with_message(
        response: TestResponse, error_message: str
    ) -> Dict:
        return assert_errored_response(
            response, 404, error_message=error_message, status="not found"
        )

    @staticmethod
    def assert_413(
        response: TestResponse,
        error_message: Optional[str] = None,
        match: Optional[str] = None,
    ) -> Dict:
        return assert_errored_response(
            response,
            413,
            error_message=error_message,
            status="fail",
            match=match,
        )

    @staticmethod
    def assert_500(
        response: TestResponse,
        error_message: Optional[str] = (
            "error, please try again or contact the administrator"
        ),
        status: Optional[str] = "error",
    ) -> Dict:
        return assert_errored_response(
            response, 500, error_message=error_message, status=status
        )

    @staticmethod
    def assert_response_is_success(response: "TestResponse") -> None:
        assert response.status_code == 200
        data = json.loads(response.data.decode())
        assert data["status"] == "success"

    @staticmethod
    def assert_unsupported_grant_type(response: TestResponse) -> Dict:
        return assert_oauth_errored_response(
            response, 400, error="unsupported_grant_type"
        )

    @staticmethod
    def assert_invalid_client(response: TestResponse) -> Dict:
        return assert_oauth_errored_response(
            response,
            400,
            error="invalid_client",
        )

    @staticmethod
    def assert_invalid_grant(
        response: TestResponse, error_description: Optional[str] = None
    ) -> Dict:
        return assert_oauth_errored_response(
            response,
            400,
            error="invalid_grant",
            error_description=error_description,
        )

    @staticmethod
    def assert_invalid_request(
        response: TestResponse, error_description: Optional[str] = None
    ) -> Dict:
        return assert_oauth_errored_response(
            response,
            400,
            error="invalid_request",
            error_description=error_description,
        )

    @staticmethod
    def assert_invalid_token(response: TestResponse) -> Dict:
        return assert_oauth_errored_response(
            response,
            401,
            error="invalid_token",
            error_description=(
                "The access token provided is expired, revoked, malformed, "
                "or invalid for other reasons."
            ),
        )

    def assert_response_scope(
        self,
        *,
        app: "Flask",
        user: "User",
        client_method: str,
        endpoint: str,
        invalid_scope: str,
        expected_endpoint_scope: str,
    ) -> None:
        (
            client,
            _,
            access_token,
            _,
        ) = self.create_oauth2_client_and_issue_token(
            app, user, scope=invalid_scope
        )

        with patch.object(
            CustomResourceProtector,
            "acquire_token",
            return_value=OAuth2Token(),
        ) as acquire_token_mock:
            getattr(client, client_method)(
                endpoint,
                headers=dict(Authorization=f"Bearer {access_token}"),
            )

        acquire_token_mock.assert_called_once_with([expected_endpoint_scope])

    @staticmethod
    def assert_return_not_found(
        url: str, client: FlaskClient, auth_token: str, message: str
    ) -> None:
        response = client.post(
            url,
            content_type="application/json",
            headers={"X-CSRF-TOKEN": auth_token},
        )

        assert response.status_code == 404
        data = json.loads(response.data.decode())
        assert data["status"] == "not found"
        assert data["message"] == message

    def assert_return_user_not_found(
        self, url: str, client: FlaskClient, auth_token: str
    ) -> None:
        self.assert_return_not_found(
            url, client, auth_token, "user does not exist"
        )


class ReportMixin(RandomMixin):
    def create_report(
        self,
        *,
        reporter: User,
        reported_object: Union[Comment, User, Workout],
        note: Optional[str] = None,
    ) -> Report:
        report = Report(
            note=note if note else self.random_string(),
            reported_by=reporter.id,
            reported_object=reported_object,
        )
        db.session.add(report)
        db.session.commit()
        return report

    def create_user_report(self, reporter: User, user: User) -> Report:
        return self.create_report(reporter=reporter, reported_object=user)

    @staticmethod
    def create_report_action(
        moderator: User,
        user: User,
        report_id: int,
        *,
        action_type: Optional[str] = None,
        comment_id: Optional[int] = None,
        workout_id: Optional[int] = None,
    ) -> ReportAction:
        report_action = ReportAction(
            moderator_id=moderator.id,
            action_type=action_type if action_type else "user_suspension",
            comment_id=(
                comment_id
                if (
                    comment_id
                    and action_type
                    and action_type.startswith("comment_")
                )
                else None
            ),
            report_id=report_id,
            user_id=user.id,
            workout_id=(
                workout_id
                if (
                    workout_id
                    and action_type
                    and action_type.startswith("workout_")
                )
                else None
            ),
        )
        db.session.add(report_action)
        db.session.commit()
        return report_action

    def create_report_user_action(
        self,
        admin: User,
        user: User,
        action_type: str = "user_suspension",
        report_id: Optional[int] = None,
    ) -> ReportAction:
        report_id = (
            report_id if report_id else self.create_user_report(admin, user).id
        )
        report_action = self.create_report_action(
            admin, user, action_type=action_type, report_id=report_id
        )
        user.suspended_at = (
            datetime.now(timezone.utc)
            if action_type == "user_suspension"
            else None
        )
        db.session.commit()
        return report_action

    def create_report_workout_action(
        self,
        admin: User,
        user: User,
        workout: Workout,
        action_type: str = "workout_suspension",
    ) -> ReportAction:
        report_action = ReportAction(
            action_type=action_type,
            moderator_id=admin.id,
            report_id=self.create_report(
                reporter=admin, reported_object=workout
            ).id,
            workout_id=workout.id,
            user_id=user.id,
        )
        db.session.add(report_action)
        return report_action

    def create_report_comment_action(
        self,
        admin: User,
        user: User,
        comment: Comment,
        action_type: str = "comment_suspension",
    ) -> ReportAction:
        report_action = ReportAction(
            action_type=action_type,
            moderator_id=admin.id,
            comment_id=comment.id,
            report_id=self.create_report(
                reporter=admin, reported_object=comment
            ).id,
            user_id=user.id,
        )
        db.session.add(report_action)
        comment.suspended_at = (
            datetime.now(timezone.utc)
            if action_type == "comment_suspension"
            else None
        )
        return report_action

    def create_report_comment_actions(
        self, admin: User, user: User, comment: Comment
    ) -> ReportAction:
        for n in range(2):
            action_type = (
                "comment_suspension" if n % 2 == 0 else "comment_unsuspension"
            )
            report_action = self.create_report_comment_action(
                admin, user, comment, action_type
            )
            db.session.add(report_action)
        report_action = self.create_report_comment_action(
            admin, user, comment, "comment_suspension"
        )
        db.session.add(report_action)
        return report_action

    def create_action_appeal(
        self, action_id: int, user: User, with_commit: bool = True
    ) -> ReportActionAppeal:
        report_action_appeal = ReportActionAppeal(
            action_id=action_id,
            user_id=user.id,
            text=self.random_string(),
        )
        db.session.add(report_action_appeal)
        if with_commit:
            db.session.commit()
        return report_action_appeal


class UserTaskMixin:
    @staticmethod
    def create_user_data_export_task(
        user: "User",
        *,
        created_at: Optional[datetime] = None,
        progress: int = 0,
        errored: bool = False,
        file_path: Optional[str] = None,
        file_size: Optional[int] = None,
        message_id: Optional[str] = None,
    ) -> "UserTask":
        data_export_task = UserTask(
            user_id=user.id,
            created_at=created_at,
            task_type="user_data_export",
        )
        data_export_task.progress = progress
        data_export_task.errored = errored
        data_export_task.file_path = file_path
        data_export_task.file_size = file_size
        data_export_task.message_id = message_id
        db.session.add(data_export_task)
        db.session.commit()
        return data_export_task

    @staticmethod
    def generate_temporary_data_export(
        user_id: int,
        file: str,
    ) -> str:
        file_path = get_absolute_file_path(
            os.path.join("exports", str(user_id), file)
        )
        export_file = Path(file_path)
        export_file.parent.mkdir(exist_ok=True, parents=True)
        export_file.write_text("some text")
        return file_path

    @staticmethod
    def create_workouts_upload_task(
        user: "User",
        *,
        workouts_data: Optional[Dict] = None,
        files_to_process: Optional[List[str]] = None,
        equipment_ids: Optional[List[int]] = None,
        file_path: str = "",
        file_size: Optional[int] = None,
        progress: int = 0,
        new_workouts_count: int = 0,
        errored: bool = False,
        original_file_name: Optional[str] = None,
        aborted: bool = False,
        message_id: Optional[str] = None,
        updated_at: Optional[datetime] = None,
    ) -> "UserTask":
        upload_task = UserTask(
            user_id=user.id,
            task_type="workouts_archive_upload",
            data={
                "new_workouts_count": new_workouts_count,
                "workouts_data": workouts_data if workouts_data else {},
                "files_to_process": files_to_process
                if files_to_process
                else [],
                "equipment_ids": equipment_ids,
                "original_file_name": original_file_name,
            },
            file_path=file_path,
        )
        upload_task.aborted = aborted
        upload_task.progress = progress
        upload_task.errored = errored
        upload_task.file_size = file_size
        upload_task.message_id = message_id
        upload_task.updated_at = updated_at
        db.session.add(upload_task)
        db.session.commit()
        return upload_task

    @staticmethod
    def generate_temporary_archive(
        zip_archive: str = "tests/files/gpx_test.zip",
    ) -> str:
        _, file_path = tempfile.mkstemp(prefix="archive_", suffix=".zip")
        shutil.copyfile(
            os.path.join(current_app.root_path, zip_archive), file_path
        )
        return file_path


class WorkoutMixin:
    @staticmethod
    def update_workout_with_file_data(
        workout: Workout,
        map_id: Optional[str] = None,
        gpx_path: Optional[str] = None,
        bounds: Optional[List[float]] = None,
        ascent: Optional[int] = 26,
        descent: Optional[int] = 12,
        max_alt: Optional[int] = 260,
        min_alt: Optional[int] = 236,
        ave_pace_seconds: int = 781,
        max_pace_seconds: int = 704,
    ) -> Workout:
        workout.map_id = map_id
        workout.map = random_string() if map_id is None else map_id
        workout.original_file = (
            random_string() if gpx_path is None else gpx_path
        )
        workout.bounds = [1.0, 2.0, 3.0, 4.0] if bounds is None else bounds
        workout.pauses = timedelta(minutes=15)
        workout.ascent = ascent
        workout.descent = descent
        workout.max_alt = max_alt
        workout.min_alt = min_alt
        workout.ave_pace = timedelta(seconds=ave_pace_seconds)
        workout.best_pace = timedelta(seconds=max_pace_seconds)
        return workout


class ImageMixin:
    @staticmethod
    def get_image_content(
        app: "Flask", file_name: str = "image_without_exif.png"
    ) -> BytesIO:
        file_path = os.path.join(app.root_path, f"tests/files/{file_name}")
        with open(file_path, "rb") as image_file:
            return BytesIO(image_file.read())

    def get_image_file_storage(
        self, app: "Flask", file_name: str = "image_without_exif.png"
    ) -> "FileStorage":
        return FileStorage(
            filename="profile.png",
            stream=self.get_image_content(app, file_name),
        )


class EquipmentMixin:
    @staticmethod
    def add_user_sport_preference_equipement(
        equipement_list: List["Equipment"],
        user_sport_preference: "UserSportPreference",
    ) -> None:
        user_sport_preference_equipement = []
        for equipement in equipement_list:
            user_sport_preference_equipement.append(
                {
                    "equipment_id": equipement.id,
                    "equipment_type_id": equipement.equipment_type_id,
                    "sport_id": user_sport_preference.sport_id,
                    "user_id": user_sport_preference.user_id,
                }
            )
        if user_sport_preference_equipement:
            db.session.execute(
                insert(UserSportPreferenceEquipment).values(
                    user_sport_preference_equipement
                )
            )


class GeometryMixin:
    @staticmethod
    def get_geojson_from_geom(geometry: "WKBElement") -> Dict:
        return json.loads(to_geojson(to_shape(geometry)))

    @staticmethod
    def get_multilinestring_geojson_from_geom(
        geometries: List["WKBElement"],
    ) -> Dict:
        line_strings = [to_shape(geometry) for geometry in geometries]
        return json.loads(to_geojson(MultiLineString(line_strings)))


class ResponseMockMixin:
    @staticmethod
    def get_response(
        json_response: Union[List, Dict, None],
        *,
        content: Optional[bytes] = None,
        status_code: int = 200,
        headers: Optional[Union[Dict, "CaseInsensitiveDict"]] = None,
    ) -> "Mock":
        response_mock = Mock()
        response_mock.status_code = status_code
        response_mock.content = content or b""
        response_mock.headers = headers or {}
        response_mock.raise_for_status = Mock()
        response_mock.json = Mock()
        response_mock.json.return_value = json_response or {}
        return response_mock


class MediaMixin:
    @staticmethod
    def create_media(
        user: "User",
        *,
        file_name: Optional[str] = None,
        file_size: int = 1000,
        workout_id: Optional[int] = None,
        description: str = "",
        with_coordinates: bool = False,
    ) -> "Media":
        if not file_name:
            image_name = uuid4().hex
            file_name = f"{image_name}.jpg"
            thumbnail = f"{image_name}.thumbnail.jpg"
        else:
            image_name, extension = file_name.split()
            thumbnail = f"{image_name}.thumbnail.{extension}"
        media = Media(
            user_id=user.id,
            file_name=file_name,
            file_size=file_size,
            file_content_type="image/jpeg",
        )
        db.session.add(media)
        media.workout_id = workout_id
        media.description = description
        media.meta = {
            "coordinates": {
                "latitude": 45.755833333333335,
                "longitude": 4.8308333333333335,
            }
            if with_coordinates
            else None,
            "thumbnail": {"file_name": thumbnail, "file_size": 10},
        }
        db.session.commit()
        return media

    def create_and_store_media(
        self, app: "Flask", user: "User", workout_id: Optional[int] = None
    ) -> Tuple["Media", str, str]:
        media = self.create_media(user, workout_id=workout_id)
        os.makedirs(
            os.path.join(app.config["UPLOAD_FOLDER"], "media", str(user.id)),
            exist_ok=True,
        )
        expected_paths = []
        for path in [media.file_path, media.thumbnail_file_path]:
            expected_path = os.path.join(app.config["UPLOAD_FOLDER"], path)
            with open(expected_path, "w") as f:
                f.write("image_content")
            expected_paths.append(expected_path)
        return media, expected_paths[0], expected_paths[1]


class TokenMixin:
    @staticmethod
    def _encode_token_payload(payload: Dict, key: str) -> str:
        return jwt.encode(payload, key, algorithm="HS256")

    def generate_user_token_without_jti(
        self, app: "Flask", user_id: int
    ) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "exp": now + timedelta(hours=1),
            "iat": now,
            "sub": str(user_id),
        }
        return self._encode_token_payload(
            payload, app.config["JWT_SECRET_KEY"]
        )

    def generate_password_token_without_type(
        self, app: "Flask", user_id: int
    ) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "exp": now + timedelta(hours=1),
            "iat": now,
            "jti": str(uuid4()),
            "sub": str(user_id),
        }
        return self._encode_token_payload(payload, app.config["SECRET_KEY"])

    @staticmethod
    def decode_user_token(auth_token: str) -> Dict:
        return decode_token(auth_token)

    @staticmethod
    def decode_password_token(auth_token: str) -> Dict:
        return jwt.decode(
            auth_token,
            current_app.config["SECRET_KEY"],
            algorithms=["HS256"],
        )


class UserInboxTestMixin(BaseTestMixin):
    def assert_send_to_remote_inbox_called_once(
        self,
        send_to_remote_inbox_mock: Mock,
        local_actor: Actor,
        remote_actor: Actor,
        base_object: Any,
        activity_args: Optional[Dict] = None,
    ) -> None:
        send_to_remote_inbox_mock.send.assert_called_once()
        self.assert_call_kwargs_keys_equal(
            send_to_remote_inbox_mock.send,
            ["sender_id", "activity", "recipients"],
        )
        _, call_kwargs = send_to_remote_inbox_mock.send.call_args
        assert call_kwargs["sender_id"] == local_actor.id
        assert call_kwargs["recipients"] == [remote_actor.inbox_url]
        activity = base_object.get_activity(
            {} if activity_args is None else activity_args
        )
        del activity["id"]
        self.assert_dict_contains_subset(call_kwargs["activity"], activity)
