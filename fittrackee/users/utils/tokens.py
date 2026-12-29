import hashlib
import math
import os
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Optional
from uuid import uuid4

import jwt
from flask import current_app
from flask_jwt_extended import (
    create_access_token,
    get_current_user,
    get_jwt,
    verify_jwt_in_request,
)

from fittrackee.utils import clean

from ..exceptions import InvalidJWT

if TYPE_CHECKING:
    from fittrackee.users.models import User

DEFAULT_SESSION_LIFETIME = 60  # 60 minutes
MAX_SESSION_LIFETIME = 60 * 24  # 1 day


def get_user_token(*, user_id: int, version: int) -> str:
    token = create_access_token(
        identity=str(user_id),
        additional_claims={"type": "auth", "version": version},
    )
    return token


def check_auth_token(optional_auth_user: bool) -> Optional["User"]:
    auth_user = None
    try:
        verify_jwt_in_request(optional=optional_auth_user)
        auth_user = get_current_user()
    except jwt.DecodeError:
        pass
    if auth_user:
        payload = get_jwt()
        if payload["type"] != "auth":
            raise InvalidJWT()
        if payload.get("version") != auth_user.token_version:
            raise InvalidJWT()
    return auth_user


def get_password_reset_token(
    user_id: int, type_claim: str = "password_reset"
) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "exp": (
            now
            + timedelta(
                seconds=current_app.config["PASSWORD_TOKEN_EXPIRATION_SECONDS"]
            )
        ),
        "iat": now,
        "jti": str(uuid4()),
        "sub": str(user_id),
        "type": type_claim,
    }
    return jwt.encode(
        payload,
        current_app.config["SECRET_KEY"],
        algorithm="HS256",
    )


def decode_password_reset_token(auth_token: str) -> dict:
    payload = jwt.decode(
        auth_token,
        current_app.config["SECRET_KEY"],
        algorithms=["HS256"],
    )
    if payload.get("type") != "password_reset":
        raise InvalidJWT()
    return payload


def clean_blacklisted_tokens(days: int) -> int:
    """
    Delete blacklisted tokens expired for more than provided number of days
    """
    sql = """
        DELETE FROM blacklisted_tokens
        WHERE blacklisted_tokens.expired_at < :limit;
    """
    return clean(sql, days)


def get_token_lifespan() -> int:
    try:
        token_lifespan = int(
            os.getenv("JWT_SESSION_DURATION", DEFAULT_SESSION_LIFETIME)
        )
    except ValueError:
        token_lifespan = DEFAULT_SESSION_LIFETIME
    if token_lifespan == 0:
        return DEFAULT_SESSION_LIFETIME
    if token_lifespan > MAX_SESSION_LIFETIME:
        return MAX_SESSION_LIFETIME
    return token_lifespan


def get_token_refresh(token_lifespan: int) -> int:
    return math.ceil(token_lifespan * 0.50)


def hash_confirmation_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
