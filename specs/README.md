# Module specs — actiontrack

Each module under `src/actiontrack/` has one `specs/<module>/spec.md`. A spec defines the module's
public interface, its behaviour rules and its test cases, and traces every rule to `requirements.md`.
Specs refine requirements. They never contradict or extend them. If a spec needs something the
requirements don't say, change `requirements.md` first (SDD rule, see CLAUDE.md).

## Module map

| Module | File | Responsibility | Depends on |
|---|---|---|---|
| [models](models/spec.md) | `models.py` | Shared dataclasses, enums, warning codes | — |
| [dates](dates/spec.md) | `dates.py` | Meeting-date parsing, due-phrase extraction and resolution | models |
| [owners](owners/spec.md) | `owners.py` | Owner-phrase splitting and resolution against attendees and the roster | models |
| [note_parser](note_parser/spec.md) | `note_parser.py` | One file → `ParsedNote` or `SkippedNote`; header, regions, checkbox lines | models, dates |
| [store](store/spec.md) | `store.py` | SQLite schema, normalization, dedup/upsert, done, assign/merge, queries | models |
| [ingest](ingest/spec.md) | `ingest.py` | Folder scan, two-pass orchestration, ingest summary | note_parser, owners, dates, store |
| [query](query/spec.md) | `query.py` | Owner-argument matching, `list` filters, sorting, table/JSON rendering | store, models |
| [followup](followup/spec.md) | `followup.py` | Item selection, email rendering, draft JSON, `/followup` command | query, store, config |
| [cli](cli/spec.md) | `cli.py`, `config.py` | Typer app, global options, env vars, people.yaml, exit codes, UTF-8 output | all |

Dependency rule: arrows point one way only (models ← dates/owners ← note_parser ← ingest ← cli).
Pure modules (`dates`, `owners`, `note_parser` parsing functions, `store.normalize`) do no I/O.

## Requirement traceability

| Requirement | Specs |
|---|---|
| REQ-1.1–1.8 note format | note_parser, dates (1.4) |
| REQ-1.9–1.10 item grammar | owners, dates |
| REQ-2 malformed notes | note_parser, ingest |
| REQ-3 owner resolution | owners, ingest (roster) |
| REQ-4 due dates | dates |
| REQ-5 storage/dedup/status | store, ingest (5.10–5.11) |
| REQ-6 ingest | ingest, cli |
| REQ-7 list | query, cli |
| REQ-8 done | store, cli |
| REQ-9 assign | store, query (owner matching), cli |
| REQ-10 followup | followup, cli |
| REQ-11 configuration | cli |
| REQ-12 non-functional | cli (12.2), all (12.3), ingest (12.1), every spec's test section (12.4) |

## Implementation plans
Each module also has a `specs/<module>/plan.md`. A plan lists the files to create, the internal design,
test-first steps with ids (e.g. `D3`, `S5`), REQ coverage, done criteria and risks.

### Build order
```
1 models (+ scaffold) ──┬── 2 dates ──┐
                        ├── 3 owners ─┼── 4 note_parser ──┐
                        └── 5 store ──┴───────────────────┴── 6 ingest ── 7 query ── 8 followup ── 9 cli
```
- 2, 3 and 5 can run in parallel once 1 is done. cli step C1 (config) must land before 8 (followup
  needs `People`).
- Every step is test-first: write the step's failing tests, make them pass, then run ruff and mypy.
- Tests carry `@pytest.mark.req("REQ-x.y")`. The cli plan's final step adds a check that every
  REQ id has at least one test.

| # | Module | Steps | Main REQs |
|---|---|---|---|
| 1 | [models](models/plan.md) | M1–M5 | scaffold, shared types |
| 2 | [dates](dates/plan.md) | D1–D6 | REQ-1.4, REQ-4 |
| 3 | [owners](owners/plan.md) | O1–O7 | REQ-1.9–1.10, REQ-3 |
| 4 | [note_parser](note_parser/plan.md) | P1–P7 | REQ-1, REQ-2.1, 2.3 |
| 5 | [store](store/plan.md) | S1–S8 | REQ-5, 8, 9.2–9.3 |
| 6 | [ingest](ingest/plan.md) | I1–I8 | REQ-2, 3.1, 5.10–5.11, 6, 12.1 |
| 7 | [query](query/plan.md) | Q1–Q5 | REQ-7, 9.1, 10.1 |
| 8 | [followup](followup/plan.md) | F1–F8 | REQ-10 |
| 9 | [cli](cli/plan.md) | C1–C9 | REQ-6–11, 12.2–12.3 |

## Status
All specs and plans: **Draft for review**. Implementation starts only after the user approves.
