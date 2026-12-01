# Plan — store

Spec: [spec.md](spec.md) · Build order: **5 of 9** (can start after models, in parallel with 2–4) · Depends on: models · Status: Draft

## Goal
SQLite persistence: the schema, normalization, the dedup upsert, sticky done status, assign with merge,
and loading items back out.

## Files
| File | Action |
|---|---|
| `src/actiontrack/store.py` | create |
| `tests/unit/test_store.py` | create (uses `tmp_path` DBs) |

## Internal design
- `sqlite3.connect(path, isolation_level=None)` with explicit `BEGIN`/`COMMIT` in `transaction()`. Run `PRAGMA foreign_keys=ON` on open.
- Schema DDL is a module constant applied when `user_version == 0`, then `user_version` is set to 1. Any other version → `StoreError`.
- `_recompute(item_id)` is a single SQL-backed helper used by both `upsert` and `assign`:
  - due = the latest mention with a due date, ordered by `(meeting_date, file, line)`;
  - else due_raw = the latest non-null due_raw;
  - status is never downgraded.
- Row ↔ `Item` mapping in `_row_to_item`. Candidates stored as JSON. Dates stored as ISO text.

## Steps (test-first)
1. **S1** Pure `normalize` and `owner_key` with their tests (S-2, S-3).
2. **S2** `Store.open` creates the directory and schema. Version check. `close`. `transaction` with rollback on exception.
3. **S3** Roster: `roster()`, `add_to_roster()` (case-insensitive, idempotent).
4. **S4** `upsert` NEW and ALREADY_SEEN paths. Idempotency test (REQ-5.9).
5. **S5** `upsert` MERGED path with `_recompute`: due ordering (including out-of-order inserts), checked → done, done is sticky, and the `changed` flag.
6. **S6** `get`, `all_items` with mentions ordered. `ItemNotFound`.
7. **S7** `mark_done` (S-5): returns True/False, closed_by=cli, done survives a later upsert.
8. **S8** `assign` (S-6): in-place update and the merge path (lower id survives, mentions moved, status/due recomputed). Ids are never reused after the merge delete.

## REQ coverage
REQ-5.1 (S2) · REQ-5.2 (AUTOINCREMENT, S8 test) · REQ-5.3 (schema) · REQ-5.4, 5.5 (S1, S4) · REQ-5.6–5.8 (S5, S7) · REQ-5.9 (S4) · REQ-8.1, 8.2 (S7) · REQ-9.2, 9.3 (S8).

## Done when
- The spec test list passes. Every write path runs inside a transaction.
- No SQL is built with string formatting from user data (parameters only).
- mypy and ruff are clean. Branch coverage is ≥ 90%.

## Risks / notes
- **Two owners on one line**: these mentions need distinct `line_text`. Ingest adds the `#<n>` suffix (ingest spec I-4), and a store test covers the suffixed case.
- **Windows file locks**: tests must `close()` the store, or use a fixture that does, so `tmp_path` cleanup works.
