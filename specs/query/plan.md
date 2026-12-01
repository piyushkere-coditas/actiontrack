# Plan — query

Spec: [spec.md](spec.md) · Build order: **7 of 9** · Depends on: models, owners (`first_name`), store (Item loading) · Status: Draft

## Goal
Owner-argument matching shared by `list`, `assign` and `followup`, plus `list` filtering, sorting,
and table and JSON rendering.

## Files
| File | Action |
|---|---|
| `src/actiontrack/query.py` | create |
| `tests/unit/test_query.py` | create (Items built in memory, no DB) |

## Internal design
- `known_owners(store_roster, items) -> set[str]`: a helper that builds the `known` set for Q-1.
- `match_owner` is pure. Its exceptions carry `candidates` so the CLI can print them.
- `select_items` is a single generator applying the three predicates. `sort_items` uses the Q-3 key.
- `to_json` builds plain dicts (`_item_dict`) and calls `json.dumps(..., ensure_ascii=False, indent=2)`.
- `render_table` takes an injected `rich.Console`, so tests use `Console(record=True, width=200)`.

## Steps (test-first)
1. **Q1** `match_owner` tests and implementation (full name, unique first name, ambiguous, unknown, `unassigned` with and without allow).
2. **Q2** `select_items` for each filter and combinations. Ambiguous items are excluded from an owner filter. `due_before` is strict and excludes no-due items.
3. **Q3** `sort_items`: due ascending, no-due last, ties by id.
4. **Q4** `to_json` with an exact key set and a round-trip test. An empty result gives `[]`.
5. **Q5** `render_table`: the columns, `—` / dim due_raw display, the overdue `bold red` style, done `dim`, and "No items match.".

## REQ coverage
REQ-7.1 (Q3) · REQ-7.2 (Q5) · REQ-7.3 (Q4) · REQ-7.4 (Q1, Q2) · REQ-7.5, 7.6, 7.7 (Q2; invalid-value handling is in cli) · REQ-9.1, 10.1 (Q1 reused).

## Done when
- The spec test list passes. Rendering tests assert on the recorded console text and styles.
- mypy and ruff are clean. Branch coverage is ≥ 90%.

## Risks / notes
- **Spec decisions (confirmed, recorded as D20/D21)**: two spec decisions refine REQ-7.4 but are not in the requirements Decision log (D1–D19): (a) an `--owner` that matches nobody exits 1 rather than showing an empty list; (b) ambiguous items are excluded from `--owner` even when the name is a candidate. Under CLAUDE.md they must be confirmed and recorded in `requirements.md` §12 (as D20/D21) before Q1 starts. If you change either, Q1, Q2 and cli C4 change.
- **Table width**: rich wraps the table differently by terminal width. Tests fix `width=200`.
