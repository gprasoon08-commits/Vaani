import asyncio
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError, StatementError

from app.db.models import Message, Participant, Room, TurnEvent
from app.db.session import Database


def test_lifespan_creates_tables(client, tmp_path):
    path = tmp_path / "test.db"
    assert path.is_file()
    with closing(sqlite3.connect(path)) as conn, conn:
        names = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        assert {row[0] for row in names} == {"rooms", "participants", "messages", "turn_events"}


def test_records_and_utc(client):
    factory = client.app.state.db.SessionLocal

    async def round_trip():
        local = datetime(2026, 1, 1, 2, 30, tzinfo=timezone(timedelta(hours=5, minutes=30)))
        async with factory.begin() as session:
            room = Room(room_code="ABC", created_at=local)
            session.add(room)
            await session.flush()
            speaker = Participant(room_id=room.id, display_name="A", spoken_language="en-IN")
            session.add(speaker)
            await session.flush()
            message = Message(
                room_id=room.id, speaker_id=speaker.id, source_language="en-IN",
                target_language="hi-IN", original_text="Hello", translated_text="नमस्ते",
            )
            event = TurnEvent(room_id=room.id, participant_id=speaker.id, event_type="start")
            session.add_all([message, event])

        # A new session forces a read from SQLite instead of reusing cached objects.
        async with factory() as session:
            stored = await session.get(Room, room.id)
            assert stored.status == "open" and stored.closed_at is None
            assert stored.created_at.isoformat() == "2025-12-31T21:00:00+00:00"
            person = await session.get(Participant, speaker.id)
            assert person.joined_at.tzinfo == timezone.utc
            assert person.rejoin_key_hash is None
            saved = await session.get(Message, message.id)
            assert saved.translated_text == "नमस्ते" and saved.speaker_id == person.id
            assert (await session.get(TurnEvent, event.id)).participant_id == person.id

    asyncio.run(round_trip())


def test_constraints(client):
    factory = client.app.state.db.SessionLocal

    async def check():
        async with factory.begin() as session:
            session.add(Room(room_code="ABC"))
        for invalid in (
            Room(room_code="ABC"),
            Room(room_code="XYZ", status="unknown"),
            Participant(room_id=uuid4(), display_name="B", spoken_language="te-IN"),
        ):
            with pytest.raises(IntegrityError):
                async with factory.begin() as session:
                    session.add(invalid)
        with pytest.raises(StatementError, match="timezone is required"):
            async with factory.begin() as session:
                session.add(Room(room_code="DEF", created_at=datetime(2026, 1, 1)))

    asyncio.run(check())


def migrate(path):
    async def run():
        db = Database(f"sqlite+aiosqlite:///{path.as_posix()}")
        try:
            await db.create_tables()
        finally:
            await db.engine.dispose()

    asyncio.run(run())


def test_additive_migration_preserves_rows(tmp_path):
    path = tmp_path / "legacy.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executescript("""
            CREATE TABLE rooms (id TEXT PRIMARY KEY, room_code TEXT UNIQUE, created_at DATETIME);
            INSERT INTO rooms VALUES ('r', 'ABC', '2025-01-01 00:00:00');
            CREATE TABLE participants (id TEXT PRIMARY KEY, room_id TEXT, display_name TEXT,
                                       spoken_language TEXT, joined_at DATETIME);
            INSERT INTO participants VALUES ('p', 'r', 'A', 'en-IN', '2025-01-01 00:00:00');
        """)
    migrate(path)
    migrate(path)
    with closing(sqlite3.connect(path)) as conn, conn:
        assert conn.execute("SELECT room_code,status,closed_at FROM rooms").fetchall() == [
            ("ABC", "open", None)
        ]
        rows = conn.execute("SELECT display_name,rejoin_key_hash FROM participants")
        assert rows.fetchall() == [("A", None)]


def test_unsafe_migration_rolls_back(tmp_path):
    path = tmp_path / "legacy.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("CREATE TABLE rooms (id TEXT PRIMARY KEY, room_code TEXT UNIQUE)")
        conn.execute("INSERT INTO rooms VALUES ('r', 'ABC')")
    with pytest.raises(RuntimeError, match="rooms.created_at"):
        migrate(path)
    with closing(sqlite3.connect(path)) as conn, conn:
        assert conn.execute("SELECT * FROM rooms").fetchall() == [("r", "ABC")]
        assert conn.execute("PRAGMA table_info(messages)").fetchall() == []
