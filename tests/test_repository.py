"""Tests for SQLiteRepository persistence, isolation, atomicity, and stale-write protection."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from agri_navigator.repository import (
    SessionNotFoundError,
    SQLiteRepository,
    StaleSessionStateError,
)
from agri_navigator.schemas import TurnTrace


def _trace(session_id: str, turn: int, trace_id: str | None = None) -> TurnTrace:
    return TurnTrace(
        trace_id=trace_id or f"tr-{session_id}-{turn}",
        session_id=session_id,
        turn_number=turn,
        normalized_input="q",
        intent="crop_care_query",
        selected_action="RETRIEVE_AND_ANSWER",
        validation_result="passed",
        latency_ms=1.0,
    )


def _record(repo: SQLiteRepository, sid: str, turn: int, crop: str | None = "wheat", **kw) -> None:
    repo.record_turn(
        session_id=sid,
        turn_number=turn,
        user_message=f"user {turn}",
        assistant_message=f"assistant {turn}",
        active_crop_type=crop,
        pending_clarification=kw.get("pending", False),
        pending_query=kw.get("pending_query"),
        trace=kw.get("trace") or _trace(sid, turn),
    )


def test_state_survives_new_repository_instance(tmp_path: Path) -> None:
    db = tmp_path / "state.db"
    repo = SQLiteRepository(db)
    sid = repo.create_session().session_id
    _record(repo, sid, 1, crop=None, pending=True, pending_query="Why are leaves yellow?")

    reopened = SQLiteRepository(db)  # simulates a server restart
    state = reopened.get_session_state(sid)
    assert state.pending_clarification is True
    assert state.pending_query == "Why are leaves yellow?"
    assert state.turn_count == 1
    assert len(reopened.get_traces(sid)) == 1


def test_sessions_are_isolated(tmp_path: Path) -> None:
    repo = SQLiteRepository(tmp_path / "iso.db")
    a = repo.create_session().session_id
    b = repo.create_session().session_id
    _record(repo, a, 1, crop="wheat")

    assert repo.get_session_state(a).active_crop_type == "wheat"
    assert repo.get_session_state(b).active_crop_type is None
    assert repo.get_recent_messages(b) == []
    assert repo.get_traces(b) == []


def test_record_turn_on_unknown_session_raises_and_writes_nothing(tmp_path: Path) -> None:
    db = tmp_path / "unknown.db"
    repo = SQLiteRepository(db)
    with pytest.raises(SessionNotFoundError):
        _record(repo, "sess-missing", 1)
    with sqlite3.connect(db) as conn:
        assert conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM trace_events").fetchone()[0] == 0


def test_failed_trace_insert_rolls_back_state_and_messages(tmp_path: Path) -> None:
    repo = SQLiteRepository(tmp_path / "atomic.db")
    sid = repo.create_session().session_id
    _record(repo, sid, 1, crop="wheat", trace=_trace(sid, 1, trace_id="tr-dup"))

    # Turn 2 reuses an existing trace_id -> the final INSERT fails; the whole turn must roll back.
    with pytest.raises(sqlite3.IntegrityError):
        _record(repo, sid, 2, crop="rice", trace=_trace(sid, 2, trace_id="tr-dup"))

    state = repo.get_session_state(sid)
    assert state.turn_count == 1
    assert state.active_crop_type == "wheat"
    assert len(repo.get_recent_messages(sid)) == 2


def test_stale_turn_write_is_rejected(tmp_path: Path) -> None:
    repo = SQLiteRepository(tmp_path / "stale.db")
    sid = repo.create_session().session_id
    _record(repo, sid, 1, crop="wheat")

    # Two requests both read turn_count=1; the second writer must not overwrite the first.
    _record(repo, sid, 2, crop="rice")
    with pytest.raises(StaleSessionStateError):
        _record(repo, sid, 2, crop="maize", trace=_trace(sid, 2, trace_id="tr-other"))

    state = repo.get_session_state(sid)
    assert state.turn_count == 2
    assert state.active_crop_type == "rice"
    assert len(repo.get_recent_messages(sid)) == 4


def test_recent_messages_limit_and_chronological_order(tmp_path: Path) -> None:
    repo = SQLiteRepository(tmp_path / "limit.db", max_history_turns=2)
    sid = repo.create_session().session_id
    for turn in range(1, 5):
        _record(repo, sid, turn)

    default = repo.get_recent_messages(sid)  # bound = 2 * max_history_turns = 4 rows
    assert [m.turn_number for m in default] == [3, 3, 4, 4]
    assert [m.role for m in default] == ["user", "assistant", "user", "assistant"]
    assert repo.get_recent_messages(sid, limit=0) == []
    assert len(repo.get_recent_messages(sid, limit=1)) == 1
