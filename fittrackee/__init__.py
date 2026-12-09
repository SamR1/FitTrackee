import logging
import os
import re
from datetime import datetime, timezone
from importlib import import_module, reload
from typing import TYPE_CHECKING, Any, Dict, Optional, Tuple

import redis
from dramatiq.brokers.stub import StubBroker
from dramatiq_abort import Abortable, backends
from flask import (
    Flask,
    Response,
    render_template,
    request,
    send_file,
    send_from_directory,
)
from flask_babel import Babel
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager,
    get_current_user,
    get_jwt,
    set_access_cookies,
)
from flask_limiter import Limiter
from flask_limiter.errors import RateLimitExceeded
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

from fittrackee.dramatiq_broker import init_dramatiq_broker
from fittrackee.emails.emails import EmailService
from fittrackee.exceptions import EmailConfigException
from fittrackee.request import CustomRequest

VERSION = __version__ = "1.4.0"
DEFAULT_PRIVACY_POLICY_DATA = "2026-10-11 13:30:00"
REDIS_URL = os.getenv("REDIS_URL", "redis://")
API_RATE_LIMITS = os.environ.get("API_RATE_LIMITS")

stream_handler = logging.StreamHandler()
stream_handler.setFormatter(logging.Formatter(fmt="%(message)s"))
log_handlers: list = [stream_handler]

log_file = os.getenv("APP_LOG")
if log_file:
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            datefmt="%Y/%m/%d %H:%M:%S",
        )
    )
    log_handlers.extend([logging.FileHandler(log_file)])

logging.basicConfig(handlers=log_handlers)
appLog = logging.getLogger("fittrackee")


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(
    model_class=Base,
    engine_options={
        "future": True,
        # to avoid errors due to stale connections
        "pool_pre_ping": True,
    },
    session_options={"future": True},
)

# workaround with mypy
# see https://github.com/pallets-eco/flask-sqlalchemy/issues/1327
if TYPE_CHECKING:
    from flask_sqlalchemy.model import Model

    BaseModel = Model
else:
    BaseModel = db.Model

babel = Babel()
bcrypt = Bcrypt()
jwt = JWTManager()
migrate = Migrate()
email_service = EmailService()
redis_client = redis.from_url(REDIS_URL)
redis_available = True
try:
    redis_client.ping()
except redis.exceptions.ConnectionError:
    redis_available = False

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=(
        API_RATE_LIMITS.split(",")  # type: ignore
        if isinstance(API_RATE_LIMITS, str)
        else None
    ),
    default_limits_per_method=True,
    headers_enabled=True,
    storage_uri=REDIS_URL,
    strategy="fixed-window",
)
if not API_RATE_LIMITS:
    limiter.enabled = False
elif not redis_available:
    limiter.enabled = False
    appLog.warning("Redis not available, API rate limits are disabled.")

backend = backends.RedisBackend(client=redis_client)
abortable = Abortable(backend=backend)


class CustomFlask(Flask):
    # add custom Request to handle user-agent parsing
    # (removed in Werkzeug 2.1)
    request_class = CustomRequest


def create_app(init_email: bool = True) -> Flask:
    # instantiate the app
    app = CustomFlask(
        __name__, static_folder="dist/static", template_folder="dist"
    )

    # set config
    with app.app_context():
        app_settings = os.getenv(
            "APP_SETTINGS", "fittrackee.config.ProductionConfig"
        )
        if app_settings == "fittrackee.config.TestingConfig":
            # reload config on tests
            config = import_module("fittrackee.config")
            reload(config)
        app.config.from_object(app_settings)

    # set up extensions
    babel.init_app(app)
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)

    init_dramatiq_broker(app, abortable, REDIS_URL)

    # set oauth2
    from fittrackee.oauth2.config import config_oauth

    config_oauth(app)

    # check if dramatiq broker is available
    app.config["TASKS_PROCESSING_AVAILABLE"] = (
        issubclass(app.config["DRAMATIQ_BROKER"], StubBroker)  # tests
        or redis_available  # dev/prod
    )

    # set up email if 'EMAIL_URL' is initialized and redis available
    if init_email:
        if app.config["EMAIL_URL"]:
            if not app.config["TASKS_PROCESSING_AVAILABLE"]:
                raise EmailConfigException(
                    "EMAIL_URL is set, but Redis is not available. Please "
                    "check application configuration or Redis status."
                )
            if not app.config["SENDER_EMAIL"]:
                raise EmailConfigException(
                    "EMAIL_URL is set, but not SENDER_EMAIL. Please "
                    "check application configuration."
                )
            email_service.init_email(app)
            app.config["CAN_SEND_EMAILS"] = True
        else:
            appLog.warning(
                "EMAIL_URL is not provided, email sending is deactivated."
            )

    # get configuration from database
    from .application.utils import (
        get_or_init_config,
        update_app_config_from_database,
    )

    with app.app_context():
        # Note: check if "app_config" table exist to avoid errors when
        # dropping tables on dev environments
        try:
            with db.engine.connect() as conn:
                if db.engine.dialect.has_table(conn, "app_config"):
                    db_app_config = get_or_init_config()
                    update_app_config_from_database(app, db_app_config)
        except ProgrammingError as e:
            # avoid error on AppConfig migration
            if re.match(
                r"psycopg2.errors.UndefinedColumn(.*)app_config.", str(e)
            ):
                pass

    from .workouts.tasks import upload_workouts_archive  # noqa

    from .application.app_config import config_blueprint
    from .application.health_check import health_check_blueprint
    from .comments.comments import comments_blueprint
    from .equipments.equipment_types import equipment_types_blueprint
    from .equipments.equipments import equipments_blueprint
    from .feeds.routes import feeds_blueprint
    from .geocode.routes import geocode_blueprint
    from .media.routes import api_media_blueprint, media_blueprint
    from .oauth2.routes import oauth2_blueprint
    from .reports.reports import reports_blueprint
    from .responses import InvalidTokenErrorResponse, UnauthorizedErrorResponse
    from .users.auth import auth_blueprint
    from .users.follow_requests import follow_requests_blueprint
    from .users.models import BlacklistedToken, User
    from .users.notifications import notifications_blueprint
    from .users.queued_tasks import queued_tasks_blueprint
    from .users.users import users_blueprint
    from .workouts.records import records_blueprint
    from .workouts.sports import sports_blueprint
    from .workouts.stats import stats_blueprint
    from .workouts.timeline import timeline_blueprint
    from .workouts.workouts import workouts_blueprint

    app.register_blueprint(auth_blueprint, url_prefix="/api")
    app.register_blueprint(equipment_types_blueprint, url_prefix="/api")
    app.register_blueprint(equipments_blueprint, url_prefix="/api")
    app.register_blueprint(oauth2_blueprint, url_prefix="/api")
    app.register_blueprint(comments_blueprint, url_prefix="/api")
    app.register_blueprint(config_blueprint, url_prefix="/api")
    app.register_blueprint(health_check_blueprint, url_prefix="/api")
    app.register_blueprint(records_blueprint, url_prefix="/api")
    app.register_blueprint(sports_blueprint, url_prefix="/api")
    app.register_blueprint(stats_blueprint, url_prefix="/api")
    app.register_blueprint(queued_tasks_blueprint, url_prefix="/api")
    app.register_blueprint(users_blueprint, url_prefix="/api")
    app.register_blueprint(workouts_blueprint, url_prefix="/api")
    app.register_blueprint(follow_requests_blueprint, url_prefix="/api")
    app.register_blueprint(timeline_blueprint, url_prefix="/api")
    app.register_blueprint(notifications_blueprint, url_prefix="/api")
    app.register_blueprint(reports_blueprint, url_prefix="/api")
    app.register_blueprint(feeds_blueprint, url_prefix="")
    app.register_blueprint(geocode_blueprint, url_prefix="/api")
    app.register_blueprint(api_media_blueprint, url_prefix="/api")
    app.register_blueprint(media_blueprint, url_prefix="/")

    # ActivityPub federation
    from .federation.federation import ap_federation_blueprint
    from .federation.nodeinfo import ap_nodeinfo_blueprint
    from .federation.webfinger import ap_webfinger_blueprint

    app.register_blueprint(ap_federation_blueprint, url_prefix="/federation")
    app.register_blueprint(ap_nodeinfo_blueprint)
    app.register_blueprint(ap_webfinger_blueprint, url_prefix="/.well-known")

    if app.debug:
        logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
        logging.getLogger("sqlalchemy").handlers = logging.getLogger(
            "werkzeug"
        ).handlers
        logging.getLogger("sqlalchemy.orm").setLevel(logging.WARNING)
        logging.getLogger("flake8").propagate = False
        appLog.setLevel(logging.DEBUG)

    @app.after_request
    def after_request(response: "Response") -> "Response":

        from fittrackee.users.utils.tokens import get_user_token

        if app_settings == "fittrackee.config.ProductionConfig":
            response.headers["Content-Security-Policy"] = (
                "font-src 'self'; "
                "script-src 'self'; "
                "style-src 'self' 'unsafe-inline'; "  # for inline style on map
                "frame-ancestors 'none'; "
                "object-src 'none';"
            )
            response.headers["X-Frame-Options"] = "DENY"
            response.headers["X-Content-Type-Options"] = "nosniff"

        else:  # dev or tests config (Enable CORS)
            response.headers.add("Access-Control-Allow-Origin", "*")
            response.headers.add(
                "Access-Control-Allow-Headers", "Content-Type,Authorization"
            )
            response.headers.add(
                "Access-Control-Allow-Methods",
                "GET,PUT,POST,DELETE,PATCH,OPTIONS",
            )
            response.headers.add("Access-Control-Allow-Credentials", "true")
        try:
            payload = get_jwt()
            exp_timestamp = payload["exp"]
            now = datetime.now(timezone.utc)
            token_refresh = app.config["JWT_ACCESS_TOKEN_REFRESH"]
            target_timestamp = datetime.timestamp(now + token_refresh)
            if target_timestamp > exp_timestamp:
                auth_user = get_current_user()
                if payload.get("version") != auth_user.token_version:
                    return response

                auth_token = get_user_token(
                    user_id=auth_user.id, version=auth_user.token_version
                )
                set_access_cookies(response, auth_token)
            return response
        except (RuntimeError, KeyError):
            return response

    @app.errorhandler(429)
    def rate_limit_handler(error: RateLimitExceeded) -> Tuple[Dict, int]:
        return {
            "status": "error",
            "message": f"rate limit exceeded ({error.description})",
        }, 429

    @jwt.user_lookup_loader
    def user_lookup_callback(
        _jwt_header: Dict, jwt_data: Dict
    ) -> Optional["User"]:
        user_id = int(jwt_data["sub"])
        return User.query.filter_by(id=user_id).one_or_none()

    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header: Dict, jwt_payload: dict) -> bool:
        jti = jwt_payload.get("jti")
        query = db.session.query(BlacklistedToken.id)
        if jti:
            return query.filter_by(jti=jti).scalar() is not None
        # to remove in a next version (all new tokens contain 'jti' claim)
        auth_token = request.headers.get("Authorization", "").replace(
            "Bearer ", ""
        )
        return query.filter_by(token=auth_token).scalar() is not None

    @jwt.expired_token_loader
    def expired_token_callback(
        jwt_header: Dict, jwt_payload: Dict
    ) -> InvalidTokenErrorResponse:
        return InvalidTokenErrorResponse()

    @jwt.revoked_token_loader
    def revoked_token_callback(
        jwt_header: Dict, jwt_payload: Dict
    ) -> InvalidTokenErrorResponse:
        return InvalidTokenErrorResponse()

    @jwt.unauthorized_loader
    def unauthorized_callback(
        *args: Tuple, **kwargs: Dict
    ) -> UnauthorizedErrorResponse:
        return UnauthorizedErrorResponse("provide a valid auth token")

    @app.route("/favicon.ico")
    @limiter.exempt
    def favicon() -> Any:
        return send_file(
            os.path.join(app.root_path, "dist/favicon.ico")  # type: ignore
        )

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    @limiter.exempt
    def catch_all(path: str) -> Any:
        # workaround to serve images (not in static directory)
        if path.startswith("img/"):
            return send_from_directory(
                directory=os.path.join(
                    app.root_path,  # type: ignore
                    "dist",
                ),
                path=path,
            )
        else:
            return render_template("index.html")

    # to get headers when the application is running behind a proxy server,
    # especially:
    # - 'X-Forwarded-Proto' for scheme needed by Authlib
    # - 'X-Forwarded-For' for Flask-Limiter if enabled
    app.wsgi_app = ProxyFix(app.wsgi_app)  # type: ignore

    return app
