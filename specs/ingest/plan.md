# Plan — ingest

Spec: [spec.md](spec.md) · Build order: **6 of 9** · Depends on: note_parser, owners, dates, store · Status: Draft

## Goal
Orchestrate the folder scan, pass 1 (parse), building the roster, and pass 2 (resolve and upsert), and
return an `IngestSummary`. This is the first module exercised end-to-end against the fixtures.

## Files
| File | Action |
|---|---|
| `src/actiontrack/ingest.py` | create |
| `tests/unit/test_ingest.py` | create (tmp folders with synthetic notes) |
| `tests/integration/test_ingest_fixtures.py` | create (the `tests/fixtures/notes` folder) |

## Internal design
- `_scan(folder) -> tuple[list[Path], int]`: sorted `.md` paths and the ignored count.
- `_parse_all(paths) -> tuple[list[ParsedNote], list[SkippedNote], list[Warning_]]`: wraps the read and
  `parse_note` calls per file (REQ-2.5).
- `_items_for(raw, note, roster) -> tuple[list[ParsedItem], list[Warning_]]`: the pure core of pass 2,
  unit-testable without a DB. Applies the `#<n>` line_text suffix for owner index ≥ 1.
- `run_ingest` wires these together. All upserts run in one `store.transaction()`.

## Steps (test-first)
1. **I1** Unit tests: missing folder, the ignored count (a `.txt` file and a subdir), all-bad folder → exit_code 1.
2. **I2** `_scan` and `_parse_all`, including a monkeypatched parser exception → `parse error:` skip.
3. **I3** Roster union with the store roster, persisted before pass 2. Test: a note without attendees resolves `Sam` from another note in the same batch.
4. **I4** `_items_for`: owner split × due extraction × resolution. Warnings for ambiguous, not-in-roster and unparsed-due owners (one due warning per line). Unit tests for `Anita & Rahul` and `Everyone`.
5. **I5** `run_ingest`: process notes in `(meeting_date, file)` order, tally outcomes into the summary, sort the warnings.
6. **I6** Integration test: assert every row of requirements §11 against `store.all_items()`, plus the 31/4/1 counts.
7. **I7** Integration test: re-ingest is idempotent (only `already_seen` grows). Timing < 2 s.
8. **I8** Record the exact fixture counts (new/updated/duplicate/warnings) as pinned assertions. Update the illustrative numbers in spec I-5 if they differ.

## REQ coverage
REQ-2.2, 2.4, 2.5 (I1, I2) · REQ-3.1 (I3) · REQ-5.10, 5.11 (I5) · REQ-6.1 (I2, I5) · REQ-12.1 (I7). Integration test I6 covers the whole of requirements §11.

## Done when
- The unit and integration tests pass. Every §11 row has an explicit assertion.
- A second ingest reports `0 new, 0 updated, 0 duplicate`.
- mypy and ruff are clean.

## Risks / notes
- Pinning the counts in I8 may expose a disagreement between §11 and the real parse. If it does, fix the code or raise a requirements change. Never silently edit the fixtures.
