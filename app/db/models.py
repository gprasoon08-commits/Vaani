from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, TypeDecorator
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    """SQLite stores a wall time. Always use UTC for that wall time."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.utcoffset() is None:
            raise ValueError("A timezone is required")
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if value.utcoffset() is None:
            return value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)


class Base(DeclarativeBase):
    type_annotation_map = {datetime: UTCDateTime()}


class Room(Base):
    __tablename__ = "rooms"
    __table_args__ = (CheckConstraint("status IN ('open', 'closed')"),)

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    room_code: Mapped[str] = mapped_column(unique=True)
    status: Mapped[str] = mapped_column(server_default="open")
    created_at: Mapped[datetime] = mapped_column(default=utc_now)
    closed_at: Mapped[datetime | None]


class Participant(Base):
    __tablename__ = "participants"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    room_id: Mapped[UUID] = mapped_column(ForeignKey("rooms.id"))
    display_name: Mapped[str]
    spoken_language: Mapped[str]
    joined_at: Mapped[datetime] = mapped_column(default=utc_now)
    rejoin_key_hash: Mapped[str | None]


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    room_id: Mapped[UUID] = mapped_column(ForeignKey("rooms.id"))
    speaker_id: Mapped[UUID] = mapped_column(ForeignKey("participants.id"))
    source_language: Mapped[str]
    target_language: Mapped[str]
    original_text: Mapped[str]
    translated_text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utc_now)


class TurnEvent(Base):
    __tablename__ = "turn_events"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    room_id: Mapped[UUID] = mapped_column(ForeignKey("rooms.id"))
    participant_id: Mapped[UUID] = mapped_column(ForeignKey("participants.id"))
    event_type: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=utc_now)
