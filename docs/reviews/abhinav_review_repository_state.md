# Cross-module review: `repository.py` (SQLite state) and its integration

- **Reviewer:** Abhinav (`2025aa05473`), owner of `retrieval.py` / `grounded_answer.py`
- **Module owner:** Siddarth (`2025aa05446`), commit `f4582df` (PR #1)
- **Date:** 10 Dec 2026
- **Scope:** `SQLiteRepository` (schema, `record_turn` compare-and-set, history and trace reads), the retry loop in `AgriNavigatorOrchestrator.handle_turn`, and how a failed retry reaches the API. Reviewed on `main` at `d2dd90d`.
- **How:** read the code and tests, then reproduced the behaviour with the tests listed below. Prepared with AI assistance (Claude); see `docs/ai_use_disclosure.md`.

## What works
1. **Atomic turns.** `record_turn` updates the session row, inserts both messages and the trace inside one `with conn:` transaction. `test_failed_trace_insert_rolls_back_state_and_messages` shows a failing trace insert rolls back the state and the messages.
2. **Stale-write protection.** The `UPDATE … WHERE session_id = ? AND turn_count = ?` compare-and-set rejects a turn computed from an old snapshot, and the follow-up `SELECT` tells "unknown session" apart from "stale". Because the `UPDATE` is the first statement, the transaction takes SQLite's write lock before any insert, so two writers cannot both pass the check.
3. **Retry is safe to repeat.** Nothing from a failed attempt is saved, so `handle_turn` can rerun `_run_turn` against fresh state. `test_concurrent_turn_is_retried_against_fresh_state` shows the re-run sees the other request's crop and takes the next turn number.
4. **SQL is parameterised** everywhere; no string-built queries.

## Findings

### S-1: Exhausted retries surface as HTTP 500 (bug, medium) — fixed in PR #6
After `MAX_TURN_ATTEMPTS` (3) the orchestrator re-raises `StaleSessionStateError`, but `POST /chat` only handled `InvalidInputError` and `SessionNotFoundError`, so the client got an unhandled 500. This is an integration gap between the repository and API layers rather than a repository bug: the repository's behaviour is correct. PR #6 maps it to **HTTP 409** ("nothing was saved, send it again") and adds `test_chat_returns_409_when_session_conflict_retries_are_exhausted`, which forces three stale writes and checks that `turn_count` stays 0 and a resend succeeds.

### S-2: Session detail is read from two connections (minor)
`get_session_detail` calls `get_session_state` and `get_recent_messages`, each on its own connection. A turn committed between the two reads can return `turn_count = N` with messages from turn `N+1`. Harmless for Phase I (the endpoint is read-only and the next call is consistent), but reading both in one connection would give a consistent snapshot.

### S-3: No database-level guard on turn numbers (minor, defence in depth)
Uniqueness of `(session_id, turn_number)` in `trace_events` and `messages` relies only on the compare-and-set. A `UNIQUE(session_id, turn_number)` index on `trace_events` would make the database refuse a duplicate turn even if a future code path skipped the check. Needs a schema migration for existing databases, so I suggest it for Phase II.

### S-4: Readers can wait behind a writer (minor, Phase II)
The default rollback journal is used (no `PRAGMA journal_mode=WAL`), and every call opens a new connection with a 15 s timeout. Under concurrent load, reads wait while a turn is being written. WAL mode would let reads continue during writes. Not needed at Phase I traffic.

### S-5: `repository.py` fails `ruff format --check` (style)
`get_recent_messages` (line ~160) is wrapped differently from what `ruff format` produces. `ruff check` passes. One-line fix with `ruff format src/agri_navigator/repository.py`; left for the owner.

## Not changed
Apart from the API mapping in S-1 (PR #6, in `api.py`), I did not edit `repository.py`. S-2 to S-5 are for the module owner.
