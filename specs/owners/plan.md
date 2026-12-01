# Plan — owners

Spec: [spec.md](spec.md) · Build order: **3 of 9** (can run in parallel with dates) · Depends on: models · Status: Draft

## Goal
Pure functions that split the owner phrase from item text and resolve it against attendees and the roster.

## Files
| File | Action |
|---|---|
| `src/actiontrack/owners.py` | create |
| `tests/unit/test_owners.py` | create |

## Internal design
- Regexes:
  - `HANDLE_RE` (O-1 rule 1)
  - `NAME_GROUP = r"(?:[A-Z][a-zA-Z'’-]*|[A-Z]\.)(?:\s+(?:[A-Z][a-zA-Z'’-]*|[A-Z]\.)){0,2}"`
  - `OWNER_EXPR_RE` = names joined by `\s*&\s*|\s+and\s+`, plus an optional `\s*\((with [^)]+)\)`
- `PLACEHOLDERS = frozenset({"everyone", "team", "someone", "tbd"})`.
- `_candidates(pred, people) -> list[str]`, with the attendee-then-roster fallback in one helper.
- `_canonical(name, people)` returns the stored spelling.

## Steps (test-first)
1. **O1** Write all spec test cases in `test_owners.py`, using the roster R from the spec.
2. **O2** `split_owner`: handle rule, first ` to ` split, placeholders → `()`.
3. **O3** Owner-expression validation. Invalid → the whole line is unassigned (`Send slides to Bob`, `Book the venue`).
4. **O4** `(with X)` suffix moved into the task. Split on `&` / ` and `.
5. **O5** `resolve_owner` steps 1–5 + 7 (initial, handle, full name, attendee first name, roster first name, not found).
6. **O6** Ambiguity outcome (step 6), candidates sorted. RESOLVED-with-raw for not in roster.
7. **O7** `first_name` helper. Then a property-style test: every attendee full name from the fixture headers resolves to itself.

## REQ coverage
REQ-1.9, 1.10 (O-1) · REQ-3.2, 3.6 (O-2) · REQ-3.3, 3.4, 3.5 (O-1 rules 3–5) · REQ-3.1 (roster passed in by ingest).

## Done when
- The spec test list passes, including every fixture-derived case (`Priya N.`, `@anita`, `Anita & Rahul`, `Lena (with Priya)`, `Everyone`/`Team`/`Someone`/`TBD`).
- No I/O. mypy and ruff are clean. Branch coverage is ≥ 95%.

## Risks / notes
- **Capitalised task words**: "Acme to confirm…" would read as an owner "Acme" that is not in the roster. This is accepted; it produces a warning and stays visible.
- **Lower-case names**: "priya to …" is not a valid owner expression, so the item becomes unassigned. The fixtures don't contain this. Revisit only through the requirements.
