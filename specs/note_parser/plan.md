# Plan — note_parser

Spec: [spec.md](spec.md) · Build order: **4 of 9** · Depends on: models, dates (`parse_meeting_date`) · Status: Draft

## Goal
Turn one file's bytes into a `ParsedNote` (header, raw checkbox lines, warnings) or a `SkippedNote`.
It must never raise for content problems.

## Files
| File | Action |
|---|---|
| `src/actiontrack/note_parser.py` | create |
| `tests/unit/test_note_parser.py` | create (reads fixture bytes via `conftest.FIXTURES`) |

## Internal design
- `parse_note` runs: `_decode` → `_split_header` → `_parse_frontmatter` | `_parse_line_header` → `_scan_body`.
- A content failure raises a private `_Skip(reason)`, which `parse_note` catches and turns into a `SkippedNote`.
  All other exceptions propagate, and ingest wraps them (REQ-2.5).
- `_scan_body` is a small state machine (`in_fence: str | None`, `in_comment: bool`, `table_header: list[str] | None`).
  It yields `RawItem`s and `Warning_`s. Line numbers are absolute (counting header lines).
- Regexes: `CHECKBOX_RE`, `FENCE_RE`, `ACTION_RE`, `TABLE_SEP_RE`. The header keys `date|attendees|title` are matched case-insensitively.

## Steps (test-first)
1. **P1** Write fixture tests for the 4 skip reasons. Implement `_decode` and the fatal checks (P-1).
2. **P2** Line header (P-2): title, `Date:`, attendees, preamble boundary. Tests for `9 September 2026`, `Monday, 14 September 2026`, and missing attendees (warning).
3. **P3** Frontmatter (P-2): YAML mapping, attendees as list or string, invalid YAML → `invalid frontmatter` (synthetic test).
4. **P4** Checkbox extraction (P-3): `-`/`*`/`+`, `[ ]`/`[x]`/`[X]`, nested indent, CRLF, BOM.
5. **P5** Ignored regions: blockquote, fenced code (both ``` and ~~~, unclosed fence), single- and multi-line HTML comments.
6. **P6** Non-item warnings (P-4): table rows under an owner/action/task header, `ACTION:` lines.
7. **P7** Fixture sweep test: parse all 35 `.md` fixtures. Exactly 4 are skipped, and the rest parse without exceptions.

## REQ coverage
REQ-1.1, 1.2 (P2, P3) · REQ-1.3 (P1, P4) · REQ-1.5, 1.6 (P4) · REQ-1.7 (P5) · REQ-1.8 (P6) · REQ-2.1 (P1) · REQ-2.3 (P2).

## Done when
- The spec test list passes, including the exact item counts for the incident-review (4), security-review (4) and q4-offsite (7) fixtures.
- The module does no file I/O (it takes bytes). mypy and ruff are clean. Branch coverage is ≥ 90%.

## Risks / notes
- **Unrecognised header keys**: in YAML frontmatter, `date` may load as a `datetime.date`, and `parse_meeting_date` accepts both. Other frontmatter keys are ignored.
- **Preamble end**: the preamble ends at the first `## ` heading. A note whose `Date:` appears after the first `##` is treated as having no header, which is acceptable per REQ-2.1.
