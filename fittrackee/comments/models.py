from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Set, Tuple
from uuid import UUID, uuid4

from sqlalchemy.dialects import postgresql
from sqlalchemy.engine.base import Connection
from sqlalchemy.event import listens_for
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.orm.mapper import Mapper
from sqlalchemy.orm.session import Session
from sqlalchemy.sql import select
from sqlalchemy.sql import text as sql_text
from sqlalchemy.types import Enum

from fittrackee import BaseModel, db
from fittrackee.database import TZDateTime
from fittrackee.dates import aware_utc_now
from fittrackee.utils import encode_uuid
from fittrackee.visibility_levels import VisibilityLevel, can_view

from .exceptions import CommentForbiddenException

if TYPE_CHECKING:
    from fittrackee.reports.models import Report, ReportAction
    from fittrackee.users.models import User
    from fittrackee.workouts.models import Workout


def get_comments(workout_id: int, user: Optional["User"]) -> List["Comment"]:
    if user:
        sql = """
        SELECT comments.*
        FROM comments
        JOIN users ON users.id = comments.user_id
        LEFT OUTER JOIN mentions ON mentions.comment_id = comments.id
        WHERE comments.workout_id = :workout_id
          AND (
            users.id = :user_id
            OR :is_moderator IS TRUE
            OR users.suspended_at IS NULL
          )
          AND comments.user_id NOT IN (
            SELECT blocked_users.user_id
            FROM blocked_users
            WHERE blocked_users.by_user_id = :user_id
          )
          AND comments.user_id NOT IN (
            SELECT blocked_users.by_user_id
            FROM blocked_users
            WHERE blocked_users.user_id = :user_id
          )
          AND (comments.user_id = :user_id
            OR (
              mentions.user_id = :user_id
              OR comments.text_visibility = 'PUBLIC'
              OR (comments.text_visibility = 'FOLLOWERS' AND :user_id IN (
                SELECT follower_user_id
                FROM follow_requests
                WHERE follower_user_id = :user_id
                  AND followed_user_id = comments.user_id
                  AND is_approved IS TRUE
              ))
            )
          )
        ORDER BY comments.created_at;"""

        stmt = sql_text(sql).bindparams(
            workout_id=workout_id,
            user_id=user.id,
            is_moderator=bool(user.has_moderator_rights),
        )
        return (
            db.session.scalars(  # type: ignore
                select(Comment).from_statement(stmt)
            )
            .unique()
            .all()
        )

    # only public comments from users that are not suspended
    from fittrackee.users.models import User

    return (
        Comment.query.filter(
            Comment.workout_id == workout_id,
            Comment.text_visibility == VisibilityLevel.PUBLIC,
            User.suspended_at.is_(None),
        )
        .join(User, User.id == Comment.user_id)
        .order_by(Comment.created_at.asc())
        .all()
    )


class Comment(BaseModel):
    __tablename__ = "comments"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    uuid: Mapped[UUID] = mapped_column(
        postgresql.UUID(as_uuid=True),
        default=uuid4,
        unique=True,
        nullable=False,
    )
    user_id: Mapped[int] = mapped_column(
        db.ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    workout_id: Mapped[Optional[int]] = mapped_column(
        db.ForeignKey("workouts.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        TZDateTime, default=aware_utc_now
    )
    modification_date: Mapped[Optional[datetime]] = mapped_column(
        TZDateTime, nullable=True
    )
    text: Mapped[str] = mapped_column(db.String(), nullable=False)
    text_visibility: Mapped[VisibilityLevel] = mapped_column(
        Enum(VisibilityLevel, name="visibility_levels"),
        server_default="PRIVATE",
        nullable=False,
    )
    suspended_at: Mapped[Optional[datetime]] = mapped_column(
        TZDateTime, nullable=True
    )

    user: Mapped["User"] = relationship(
        "User", lazy="select", single_parent=True
    )
    workout: Mapped["Workout"] = relationship(
        "Workout", lazy="select", single_parent=True
    )
    mentions: Mapped[List["Mention"]] = relationship(
        "Mention",
        lazy=True,
        cascade="all, delete",
        back_populates="comment",
    )
    mentioned_users = relationship(
        "User",
        secondary="mentions",
        primaryjoin="Comment.id == Mention.comment_id",
        secondaryjoin="Mention.user_id == User.id",
        lazy="dynamic",
        viewonly=True,
    )
    likes = relationship(
        "User",
        secondary="comment_likes",
        primaryjoin="Comment.id == CommentLike.comment_id",
        secondaryjoin="CommentLike.user_id == User.id",
        lazy="dynamic",
        viewonly=True,
    )

    def __repr__(self) -> str:
        return f"<Comment {self.id}>"

    def __init__(
        self,
        user_id: int,
        workout_id: int,
        text: str,
        text_visibility: VisibilityLevel,
        created_at: Optional[datetime] = None,
    ) -> None:
        self.user_id = user_id
        self.workout_id = workout_id
        self.text = text
        self.text_visibility = text_visibility
        self.created_at = (
            datetime.now(timezone.utc) if created_at is None else created_at
        )

    @property
    def short_id(self) -> str:
        return encode_uuid(self.uuid)

    @property
    def suspension_action(self) -> Optional["ReportAction"]:
        if self.suspended_at is None:
            return None

        from fittrackee.reports.models import ReportAction

        return (
            ReportAction.query.filter(
                ReportAction.comment_id == self.id,
                ReportAction.action_type == "comment_suspension",
            )
            .order_by(ReportAction.created_at.desc())
            .first()
        )

    def suspends(self, suspended_at: datetime | None = None) -> None:
        if not suspended_at:
            suspended_at = datetime.now(tz=timezone.utc)
        self.suspended_at = suspended_at

    def unsuspends(self) -> None:
        self.suspended_at = None

    def handle_mentions(self) -> Tuple[str, Set["User"]]:
        from .utils import handle_mentions

        return handle_mentions(self.text)

    def create_mentions(self) -> Tuple[str, Set["User"]]:
        linkified_text, mentioned_users = self.handle_mentions()
        for user in mentioned_users:
            mention = Mention(comment_id=self.id, user_id=user.id)
            db.session.add(mention)
            db.session.flush()
        return linkified_text, mentioned_users

    def update_mentions(self) -> None:
        from fittrackee.users.models import Notification, User

        existing_mentioned_users = set(
            db.session.query(User)
            .join(Mention, User.id == Mention.user_id)
            .all()
        )
        _, updated_mentioned_users = self.handle_mentions()
        unchanged_mentions = updated_mentioned_users.intersection(
            existing_mentioned_users
        )

        # delete removed mentions
        deleted_mentioned_users = existing_mentioned_users - unchanged_mentions
        mentions_to_delete = {user.id for user in deleted_mentioned_users}
        Mention.query.filter(
            Mention.comment_id == self.id,
            Mention.user_id.in_(mentions_to_delete),
        ).delete()
        Notification.query.filter(
            Notification.to_user_id.in_(mentions_to_delete),
            Notification.event_type == "mention",
            Notification.event_object_id == self.id,
        ).delete()
        db.session.flush()

        # create new mentions
        for user in updated_mentioned_users - unchanged_mentions:
            mention = Mention(comment_id=self.id, user_id=user.id)
            db.session.add(mention)
        db.session.flush()

    def liked_by(self, user: "User") -> bool:
        return user in self.likes.all()

    @property
    def reports(self) -> List["Report"]:
        from fittrackee.reports.models import Report

        return Report.query.filter_by(reported_comment_id=self.id).all()

    def _can_display_content(
        self, user: Optional["User"], can_view_comment: bool, for_report: bool
    ) -> bool:
        if user and user.id == self.user_id:
            return True

        if not self.suspended_at:
            return True

        if not user or not user.has_moderator_rights:
            return False

        return can_view_comment or for_report

    def serialize(
        self,
        user: Optional["User"] = None,
        for_report: bool = False,
    ) -> Dict:
        can_view_comment = can_view(self, "text_visibility", user, for_report)
        if not can_view_comment:
            raise CommentForbiddenException

        # suspended comment content is only visible to its owner or
        # to user with moderation rights (for report or if the visibility
        # allows it)
        suspension: Dict[str, Any] = {}
        if self.suspended_at:
            suspension["suspended"] = True
            if user and user.id == self.user_id and self.suspension_action:
                suspension["suspension"] = self.suspension_action.serialize(
                    current_user=user, full=False
                )
        if user and (user.id == self.user_id or user.has_moderator_rights):
            suspension["suspended_at"] = self.suspended_at
        display_content = self._can_display_content(
            user,
            can_view_comment,
            for_report,
        )

        return {
            "id": self.short_id,
            "user": self.user.serialize(current_user=user),
            "workout_id": (
                self.workout.short_id
                if self.workout
                and can_view(self.workout, "workout_visibility", user)
                else None
            ),
            "text": self.text if display_content else None,
            "text_html": (
                self.handle_mentions()[0] if display_content else None
            ),
            "text_visibility": self.text_visibility,
            "created_at": self.created_at,
            "modification_date": self.modification_date,
            "mentions": (
                [
                    mentioned_user.serialize()
                    for mentioned_user in self.mentioned_users
                ]
                if display_content
                else []
            ),
            "likes_count": self.likes.count() if display_content else 0,
            "liked": self.liked_by(user) if user else False,
            **suspension,
        }


class Mention(BaseModel):
    __tablename__ = "mentions"

    comment_id: Mapped[int] = mapped_column(
        db.ForeignKey("comments.id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        db.ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        TZDateTime, nullable=False, default=aware_utc_now
    )

    comment: Mapped["Comment"] = relationship(
        "Comment", lazy="joined", single_parent=True
    )

    def __init__(
        self,
        comment_id: int,
        user_id: int,
        created_at: Optional[datetime] = None,
    ):
        self.comment_id = comment_id
        self.user_id = user_id
        self.created_at = (
            datetime.now(timezone.utc) if created_at is None else created_at
        )


@listens_for(Comment, "after_insert")
def on_comment_insert(
    mapper: Mapper, connection: Connection, new_comment: Comment
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Connection) -> None:
        from fittrackee.users.models import FollowRequest, Notification, User
        from fittrackee.workouts.models import Workout

        # it creates notification on comment creation only when:
        # - the comment author (notification.from_user_id) is not the recipient
        #   (notification.to_user)
        # - the comment is public
        # - the recipient follows the comment author if privacy level is only
        #   followers

        create_notification = False
        if new_comment.text_visibility == VisibilityLevel.PUBLIC:
            create_notification = True

        workout = Workout.query.filter_by(id=new_comment.workout_id).first()
        if not workout:
            return

        to_user_id = workout.user_id

        if new_comment.user_id == to_user_id:
            return

        to_user = User.query.filter_by(id=to_user_id).first()
        if not to_user or not to_user.is_notification_enabled(
            "workout_comment"
        ):
            return

        if (
            not create_notification
            and new_comment.text_visibility == VisibilityLevel.FOLLOWERS
        ):
            create_notification = (
                FollowRequest.query.filter_by(
                    follower_user_id=to_user_id,
                    followed_user_id=new_comment.user_id,
                    is_approved=True,
                ).first()
                is not None
            )

        if not create_notification:
            return

        notification = Notification(
            from_user_id=new_comment.user_id,
            to_user_id=to_user_id,
            created_at=new_comment.created_at,
            event_type="workout_comment",
            event_object_id=new_comment.id,
        )
        session.add(notification)


@listens_for(Comment, "after_delete")
def on_comment_delete(
    mapper: Mapper, connection: Connection, old_comment: Comment
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Any) -> None:
        from fittrackee.users.models import Notification

        # delete all notifications related to deleted comment
        Notification.query.filter(
            Notification.event_object_id == old_comment.id,
            Notification.event_type.in_(
                [
                    "comment_like",
                    "mention",
                    "workout_comment",
                ]
            ),
        ).delete()


@listens_for(Mention, "after_insert")
def on_mention_insert(
    mapper: Mapper, connection: Connection, new_mention: Mention
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Connection) -> None:
        from fittrackee.users.models import Notification, User

        comment = Comment.query.filter_by(id=new_mention.comment_id).first()
        if not comment:
            return

        # `mention` notification is not created when:

        # - mentioned user is comment author
        if new_mention.user_id == comment.user_id:
            return

        to_user = User.query.filter_by(id=new_mention.user_id).first()
        if not to_user or not to_user.is_notification_enabled("mention"):
            return

        # - mentioned user is workout owner and 'workout_comment'
        # notification does not exist
        notification = (
            Notification.query.join(
                Comment, Comment.id == Notification.event_object_id
            )
            .filter(
                Comment.id == comment.id,
                Notification.event_type == "workout_comment",
                Notification.to_user_id == new_mention.user_id,
            )
            .first()
        )
        if notification:
            return

        notification = Notification(
            from_user_id=comment.user_id,
            to_user_id=new_mention.user_id,
            created_at=new_mention.created_at,
            event_type="mention",
            event_object_id=comment.id,
        )
        session.add(notification)


@listens_for(Mention, "after_delete")
def on_mention_delete(
    mapper: Mapper, connection: Connection, old_mention: Mention
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Any) -> None:
        from fittrackee.users.models import Notification

        Notification.query.filter_by(
            to_user_id=old_mention.user_id,
            event_type="mention",
            event_object_id=old_mention.comment_id,
        ).delete()


class CommentLike(BaseModel):
    __tablename__ = "comment_likes"
    __table_args__ = (
        db.UniqueConstraint(
            "user_id", "comment_id", name="user_id_comment_id_unique"
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    created_at: Mapped[datetime] = mapped_column(TZDateTime, nullable=False)
    user_id: Mapped[int] = mapped_column(
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    comment_id: Mapped[int] = mapped_column(
        db.ForeignKey("comments.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    user: Mapped["User"] = relationship("User", lazy=True)
    comment: Mapped["Comment"] = relationship("Comment", lazy=True)

    def __init__(
        self,
        user_id: int,
        comment_id: int,
        created_at: Optional[datetime] = None,
    ) -> None:
        self.user_id = user_id
        self.comment_id = comment_id
        self.created_at = (
            datetime.now(timezone.utc) if created_at is None else created_at
        )


@listens_for(CommentLike, "after_insert")
def on_comment_like_insert(
    mapper: Mapper, connection: Connection, new_comment_like: CommentLike
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Connection) -> None:
        from fittrackee.users.models import Notification, User

        comment = Comment.query.filter_by(
            id=new_comment_like.comment_id
        ).first()
        if not comment:
            return

        if new_comment_like.user_id != comment.user_id:
            to_user = User.query.filter_by(id=comment.user_id).first()
            if not to_user or not to_user.is_notification_enabled(
                "comment_like"
            ):
                return

            notification = Notification(
                from_user_id=new_comment_like.user_id,
                to_user_id=comment.user_id,
                created_at=new_comment_like.created_at,
                event_type="comment_like",
                event_object_id=comment.id,
            )
            session.add(notification)


@listens_for(CommentLike, "after_delete")
def on_comment_like_delete(
    mapper: Mapper, connection: Connection, old_comment_like: CommentLike
) -> None:
    @listens_for(db.Session, "after_flush", once=True)
    def receive_after_flush(session: Session, context: Any) -> None:
        from fittrackee.users.models import Notification

        comment = Comment.query.filter_by(
            id=old_comment_like.comment_id
        ).first()
        if not comment:
            return
        Notification.query.filter_by(
            from_user_id=old_comment_like.user_id,
            to_user_id=comment.user_id,
            event_type="comment_like",
            event_object_id=comment.id,
        ).delete()
