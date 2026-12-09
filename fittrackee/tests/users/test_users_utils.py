import time
from calendar import timegm
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional
from unittest.mock import patch
from uuid import uuid4

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from flask import Flask
from flask_jwt_extended import decode_token
from time_machine import travel

from fittrackee import db
from fittrackee.users.exceptions import InvalidJWT
from fittrackee.users.models import BlacklistedToken, User
from fittrackee.users.utils.controls import (
    check_password,
    check_username,
    is_valid_email,
    register_controls,
)
from fittrackee.users.utils.tokens import (
    check_auth_token,
    clean_blacklisted_tokens,
    decode_password_reset_token,
    get_password_reset_token,
    get_token_lifespan,
    get_token_refresh,
    get_user_token,
)

from ..mixins import ApiTestCaseMixin
from ..utils import random_int, random_string


class TestIsValidEmail:
    @pytest.mark.parametrize(
        ("input_email",),
        [
            (None,),
            ("",),
            ("foo",),
            ("foo@",),
            ("@foo.fr",),
            ("foo@foo",),
            (".",),
            ("./",),
        ],
    )
    def test_it_returns_false_if_email_is_invalid(
        self, input_email: str
    ) -> None:
        assert is_valid_email(input_email) is False

    @pytest.mark.parametrize(
        ("input_email",),
        [
            ("admin@example.com",),
            ("admin@test.example.com",),
            ("admin.site@test.example.com",),
            ("admin-site@test-example.com",),
        ],
    )
    def test_it_returns_true_if_email_is_valid(self, input_email: str) -> None:
        assert is_valid_email(input_email) is True


class TestCheckPasswords:
    @pytest.mark.parametrize(
        ("input_password_length",),
        [
            (0,),
            (3,),
            (7,),
        ],
    )
    def test_it_returns_error_message_string_if_password_length_is_below_8_characters(  # noqa
        self, input_password_length: int
    ) -> None:
        password = random_string(input_password_length)
        assert check_password(password) == (
            "password: 8 characters required\n"
        )

    @pytest.mark.parametrize(
        ("input_password_length",),
        [
            (8,),
            (10,),
        ],
    )
    def test_it_returns_empty_string_when_password_length_exceeds_7_characters(
        self, input_password_length: int
    ) -> None:
        password = random_string(input_password_length)
        assert check_password(password) == ""


class TestIsUsernameValid:
    @pytest.mark.parametrize(
        ("input_username_length",),
        [
            (2,),
            (31,),
        ],
    )
    def test_it_returns_error_message_when_username_length_is_invalid(
        self, input_username_length: int
    ) -> None:
        assert (
            check_username(
                username=random_string(31),
            )
            == "username: 3 to 30 characters required\n"
        )

    @pytest.mark.parametrize(
        ("input_invalid_character",),
        [
            (".",),
            ("/",),
            ("$",),
        ],
    )
    def test_it_returns_error_message_when_username_has_invalid_character(
        self, input_invalid_character: str
    ) -> None:
        username = random_string() + input_invalid_character
        assert check_username(username=username) == (
            "username: only alphanumeric characters and the "
            'underscore character "_" allowed\n'
        )

    def test_it_returns_empty_string_when_username_is_valid(self) -> None:
        assert check_username(username=random_string()) == ""

    def test_it_returns_multiple_errors(self) -> None:
        username = random_string(31) + "."
        assert check_username(username=username) == (
            "username: 3 to 30 characters required\n"
            "username: only alphanumeric characters and the underscore "
            'character "_" allowed\n'
        )


class TestRegisterControls:
    module_path = "fittrackee.users.utils.controls."
    valid_username = random_string()
    valid_email = f"{random_string()}@example.com"
    valid_password = random_string()

    def test_it_calls_all_validators(self) -> None:
        with (
            patch(self.module_path + "check_password") as check_passwords_mock,
            patch(self.module_path + "check_username") as check_username_mock,
            patch(self.module_path + "is_valid_email") as is_valid_email_mock,
        ):
            register_controls(
                self.valid_username,
                self.valid_email,
                self.valid_password,
            )

        check_passwords_mock.assert_called_once_with(self.valid_password)
        check_username_mock.assert_called_once_with(self.valid_username)
        is_valid_email_mock.assert_called_once_with(self.valid_email)

    def test_it_returns_empty_string_when_inputs_are_valid(self) -> None:
        assert (
            register_controls(
                self.valid_username,
                self.valid_email,
                self.valid_password,
            )
            == ""
        )

    def test_it_returns_multiple_errors_when_inputs_are_invalid(self) -> None:
        invalid_username = random_string(31)
        assert register_controls(
            username=invalid_username,
            email=invalid_username,
            password=random_string(8),
        ) == (
            "username: 3 to 30 characters required\n"
            "email: valid email must be provided\n"
        )


class TestGetUserToken:
    def test_token_contains_user_id(self, app: Flask) -> None:
        user_id = 1
        token = get_user_token(user_id=user_id, version=1)

        decoded_token = decode_token(token)
        assert decoded_token["sub"] == str(user_id)

    def test_token_contains_auth_type(self, app: Flask) -> None:
        token = get_user_token(user_id=1, version=1)

        decoded_token = decode_token(token)
        assert decoded_token["type"] == "auth"

    def test_token_contains_version(self, app: Flask) -> None:
        token_version = 10
        token = get_user_token(user_id=1, version=token_version)

        decoded_token = decode_token(token)
        assert decoded_token["version"] == token_version


class TestCheckAuthToken(ApiTestCaseMixin):
    def test_it_raises_error_when_token_type_is_invalid(
        self, app: Flask, user_1: User
    ) -> None:
        app.config["JWT_SECRET_KEY"] = app.config["SECRET_KEY"]
        token = get_password_reset_token(user_1.id)

        with (
            app.test_request_context(
                headers={"Cookie": f"access_token_cookie={token}"}
            ),
            pytest.raises(InvalidJWT),
        ):
            check_auth_token(optional_auth_user=False)

    def test_it_raises_error_when_token_version_is_invalid(
        self, app: Flask, user_1: User
    ) -> None:
        _, auth_token, _ = self.get_test_client_and_tokens(app, user_1.email)
        user_1.token_version += 1

        with (
            app.test_request_context(
                headers={"Cookie": f"access_token_cookie={auth_token}"}
            ),
            pytest.raises(InvalidJWT),
        ):
            check_auth_token(optional_auth_user=False)

    def test_it_returns_user_when_auth_token_is_valid(
        self, app: Flask, user_1: User
    ) -> None:
        _, auth_token, _ = self.get_test_client_and_tokens(app, user_1.email)
        with app.test_request_context(
            headers={"Cookie": f"access_token_cookie={auth_token}"}
        ):
            auth_user = check_auth_token(optional_auth_user=False)

        assert auth_user == user_1

    def test_it_returns_none_when_optional_auth_user_is_true(
        self, app: Flask, user_1: User
    ) -> None:
        with app.test_request_context():
            auth_user = check_auth_token(optional_auth_user=True)

        assert auth_user is None


class TestGetPasswordResetToken:
    @staticmethod
    def decode_reset_token(app: "Flask", auth_token: str) -> Dict:
        payload = jwt.decode(
            auth_token,
            app.config["SECRET_KEY"],
            algorithms=["HS256"],
        )
        return payload

    def test_token_contains_user_id(self, app: Flask) -> None:
        user_id = 1
        token = get_password_reset_token(user_id=user_id)

        decoded_token = self.decode_reset_token(app, token)
        assert decoded_token["sub"] == str(user_id)

    def test_token_contains_password_reset_type(self, app: Flask) -> None:
        user_id = 1
        token = get_password_reset_token(user_id=user_id)

        decoded_token = self.decode_reset_token(app, token)
        assert decoded_token["type"] == "password_reset"

    def test_token_contains_timestamp_of_when_it_is_issued(
        self, app: Flask
    ) -> None:
        user_id = 1
        iat = datetime.now(timezone.utc)
        with travel(iat, tick=False):
            token = get_password_reset_token(user_id=user_id)

        decoded_token = self.decode_reset_token(app, token)
        assert decoded_token["iat"] == timegm(iat.utctimetuple())

    def test_password_token_contains_timestamp_of_when_it_expired(
        self, app: Flask
    ) -> None:
        user_id = 1
        iat = datetime.now(timezone.utc)
        expiration = timedelta(
            seconds=app.config["PASSWORD_TOKEN_EXPIRATION_SECONDS"],
        )
        with travel(iat, tick=False):
            token = get_password_reset_token(user_id=user_id)

        decoded_token = self.decode_reset_token(app, token)
        assert decoded_token["exp"] == timegm(
            (iat + expiration).utctimetuple()
        )


class TestDecodePasswordToken:
    @staticmethod
    def generate_token(
        user_id: int, now: datetime, type_claim: str = "password_reset"
    ) -> str:
        with travel(now, tick=False):
            token = get_password_reset_token(user_id, type_claim)
        return token

    def test_it_raises_error_when_token_is_invalid(self, app: Flask) -> None:
        invalid_token = random_string()

        with pytest.raises(jwt.exceptions.DecodeError):
            decode_password_reset_token(invalid_token)

    def test_it_raises_error_when_token_body_is_invalid(
        self, app: Flask
    ) -> None:
        token = self.generate_token(user_id=1, now=datetime.now(timezone.utc))
        header, _, signature = token.split(".")
        modified_token = f"{header}.{random_string()}.{signature}"
        with pytest.raises(jwt.exceptions.DecodeError):
            decode_password_reset_token(modified_token)

    def test_it_raises_error_when_secret_key_is_invalid(
        self, app: Flask
    ) -> None:
        now = datetime.now(timezone.utc)
        token = jwt.encode(
            {
                "exp": now + timedelta(minutes=1),
                "iat": now,
                "jti": str(uuid4()),
                "sub": 1,
            },
            random_string(length=32),
            algorithm="HS256",
        )
        with pytest.raises(
            jwt.exceptions.InvalidSignatureError,
            match="Signature verification failed",
        ):
            decode_password_reset_token(token)

    def test_it_raises_error_when_algorithm_is_not_hs256(
        self, app: Flask
    ) -> None:
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        private_key = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
        now = datetime.now(timezone.utc)
        token = jwt.encode(
            {
                "exp": now + timedelta(minutes=1),
                "iat": now,
                "jti": str(uuid4()),
                "sub": 1,
            },
            private_key.decode(),
            algorithm="RS256",
        )
        with pytest.raises(jwt.exceptions.InvalidAlgorithmError):
            decode_password_reset_token(token)

    def test_it_raises_error_when_type_is_not_password_reset(
        self, app: Flask
    ) -> None:
        token = self.generate_token(
            user_id=1, now=datetime.now(timezone.utc), type_claim="invalid"
        )
        with pytest.raises(
            InvalidJWT,
            match="invalid token, please request a new token",
        ):
            decode_password_reset_token(token)

    def test_it_raises_error_when_token_is_expired(self, app: Flask) -> None:
        now = datetime.now(timezone.utc) - timedelta(minutes=10)
        token = self.generate_token(user_id=1, now=now)
        with pytest.raises(
            jwt.exceptions.ExpiredSignatureError, match="Signature has expired"
        ):
            decode_password_reset_token(token)

    def test_it_returns_token_payload(self, app: Flask) -> None:
        expected_user_id = 1
        now = datetime.now(timezone.utc)
        token = self.generate_token(user_id=expected_user_id, now=now)

        payload = decode_password_reset_token(token)

        assert set(payload.keys()) == {"exp", "iat", "jti", "sub", "type"}
        assert payload["iat"] == int(now.timestamp())
        assert payload["sub"] == f"{expected_user_id}"
        assert payload["type"] == "password_reset"


class TestBlacklistedTokensCleanup:
    @staticmethod
    def blacklisted_token(expiration_days: Optional[int] = None) -> str:
        token = get_user_token(user_id=random_int(), version=1)
        payload = decode_token(token)
        blacklisted_token = BlacklistedToken(
            jti=payload["jti"],
            expired_at=payload["exp"],
        )
        if expiration_days is not None:
            blacklisted_token.expired_at = int(time.time()) - (
                expiration_days * 86400
            )
        db.session.add(blacklisted_token)
        db.session.commit()
        return payload["jti"]

    def test_it_returns_0_as_count_when_no_blacklisted_token_deleted(
        self, app: Flask, user_1: User
    ) -> None:
        count = clean_blacklisted_tokens(days=30)

        assert count == 0

    def test_it_does_not_delete_blacklisted_token_when_not_expired(
        self, app: Flask, user_1: User
    ) -> None:
        jti = self.blacklisted_token()

        clean_blacklisted_tokens(days=10)

        existing_token = BlacklistedToken.query.filter_by(jti=jti).first()
        assert existing_token is not None

    def test_it_deletes_blacklisted_token_when_expired_more_then_provided_days(
        self, app: Flask, user_1: User
    ) -> None:
        jti = self.blacklisted_token(expiration_days=40)

        clean_blacklisted_tokens(days=30)

        existing_token = BlacklistedToken.query.filter_by(jti=jti).first()
        assert existing_token is None

    def test_it_does_not_delete_blacklisted_token_when_expired_below_provided_days(  # noqa
        self, app: Flask, user_1: User
    ) -> None:
        jti = self.blacklisted_token(expiration_days=30)

        clean_blacklisted_tokens(days=40)

        existing_token = BlacklistedToken.query.filter_by(jti=jti).first()
        assert existing_token is not None

    def test_it_returns_deleted_rows_count(
        self, app: Flask, user_1: User
    ) -> None:
        self.blacklisted_token()
        for _ in range(3):
            self.blacklisted_token(expiration_days=30)

        count = clean_blacklisted_tokens(days=5)

        assert count == 3


class TestGetTokenLifespan:
    @pytest.mark.parametrize(
        "input_value,expected_value",
        [
            ("", 60),
            ("0", 60),
            ("15", 15),
            ("60", 60),
            ("1439", 1439),
            ("1440", 1440),
            ("1441", 1440),
        ],
    )
    def test_it_returns_token_lifespan(
        self,
        monkeypatch: pytest.MonkeyPatch,
        input_value: str,
        expected_value: int,
    ) -> None:
        monkeypatch.setenv("JWT_SESSION_DURATION", input_value)

        assert get_token_lifespan() == expected_value


class TestGetTokenRefresh:
    @pytest.mark.parametrize(
        "input_value,expected_value",
        [
            ("", 30),
            ("0", 30),
            ("15", 8),
            ("60", 30),
            ("1440", 720),
        ],
    )
    def test_it_returns_token_lifespan(
        self,
        monkeypatch: pytest.MonkeyPatch,
        input_value: str,
        expected_value: int,
    ) -> None:
        monkeypatch.setenv("JWT_SESSION_DURATION", input_value)

        assert get_token_refresh(get_token_lifespan()) == expected_value
