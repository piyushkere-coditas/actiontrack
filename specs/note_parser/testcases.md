# Test cases — note_parser

Module: `note_parser` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today: not used by `parse_note` (no case depends on the clock)
Implements: REQ-1.1–1.8, REQ-2.1, REQ-2.3

Conventions used in every case:
- `parse_note(file_name, data)` is called with bytes only. Fixture bytes are read in the test with `Path.read_bytes()` from `tests/fixtures/notes/` (via `conftest.FIXTURES`); fixtures are never written.
- Synthetic notes use file name `synthetic.md`. `H` = `b"# Meeting: Synthetic\nDate: 2026-09-01\nAttendees: Anita Desai, Sam Okafor\n\n"` (4 lines; the first body line is line 5). With `H`, the note has title `Synthetic`, meeting_date 2026-09-01, attendees (Anita Desai, Sam Okafor) and no `MISSING_ATTENDEES` warning.
- An item is written `(line, text, checked)`; `line_text` is stated where it matters. A warning is written `CODE@line` (`Warning_.file` = the file name passed in). Warning `message` text is not asserted (the spec does not fix it).
- `parse_note` does not resolve owners or due dates: item `text` is the raw text after the checkbox (e.g. still contains `by Friday`).

## Coverage map
| Item | Covered by |
|---|---|
| REQ-1.1 (line header) | TC-PAR-001, TC-PAR-002, TC-PAR-020, TC-PAR-021, TC-PAR-023, TC-PAR-025, TC-PAR-026 |
| REQ-1.2 (YAML frontmatter) | TC-PAR-004, TC-PAR-029, TC-PAR-030, TC-PAR-031, TC-PAR-032, TC-PAR-033, TC-PAR-034 |
| REQ-1.3 (LF/CRLF, BOM) | TC-PAR-005, TC-PAR-019, TC-PAR-034, TC-PAR-038 |
| REQ-1.4 (meeting date forms) | TC-PAR-022, TC-PAR-033 |
| REQ-1.5 (checkbox anywhere, any indent, nested) | TC-PAR-002, TC-PAR-039, TC-PAR-040, TC-PAR-041, TC-PAR-042, TC-PAR-043, TC-PAR-044, TC-PAR-058 |
| REQ-1.6 (`[x]`/`[X]` done, `[ ]` open) | TC-PAR-005, TC-PAR-039 |
| REQ-1.7 (blockquote, fence, HTML comment ignored) | TC-PAR-001, TC-PAR-003, TC-PAR-045 – TC-PAR-053 |
| REQ-1.8 (table rows / ACTION: lines → warnings, not items) | TC-PAR-002, TC-PAR-052, TC-PAR-054, TC-PAR-055, TC-PAR-056 |
| REQ-2.1 (skip empty / binary / non-UTF-8 / no header / bad date) | TC-PAR-007 – TC-PAR-019, TC-PAR-025 |
| REQ-2.3 (no attendees → parsed + warning) | TC-PAR-006, TC-PAR-024, TC-PAR-026, TC-PAR-032 |
| Rule P-1 (decoding, fatal checks, reason strings, splitlines, 1-based lines) | TC-PAR-007 – TC-PAR-019, TC-PAR-038, TC-PAR-044 |
| Rule P-2 (frontmatter vs line header, preamble, attendees, title default) | TC-PAR-004, TC-PAR-006, TC-PAR-020 – TC-PAR-037 |
| Rule P-3 (region scanner, checkbox regex) | TC-PAR-001, TC-PAR-003, TC-PAR-039 – TC-PAR-053 |
| Rule P-4 (table-row and ACTION warnings, only outside ignored regions) | TC-PAR-002, TC-PAR-049, TC-PAR-052, TC-PAR-054 – TC-PAR-057 |
| §11 row: 2026-09-09-notes-final-v2.md empty → skipped: empty file | TC-PAR-008 |
| §11 row: scratch.md binary/NUL bytes → skipped | TC-PAR-010 (reason per spec P-1; see Spec gaps) |
| §11 row: untitled.md no header/date → skipped: no header | TC-PAR-013 |
| §11 row: 2026-10-03-sales-pipeline.md `Date: sometime last week` → skipped: unparseable date | TC-PAR-016 |
| §11 row: 2026-09-19-offsite-draft.txt not .md → ignored | Not a parser concern (ingest, REQ-2.4); excluded from the sweep in TC-PAR-007 |
| §11 row: 2026-09-23-standup.md no attendees → ingested + warning | TC-PAR-006 (owner part belongs to owners/ingest) |
| §11 row: 2026-09-09-qa-standup.md `9 September 2026` → parsed | TC-PAR-022 |
| §11 row: 2026-09-14-onboarding-flow-design.md `Monday, 14 September 2026` → parsed | TC-PAR-022 |
| §11 row: 2026-09-16-standup.md, 2026-09-30-standup.md YAML frontmatter → parsed | TC-PAR-004, TC-PAR-029 |
| §11 row: 2026-10-02-finance-sync.md CRLF, `[X]`, `*`/`+` bullets → parsed | TC-PAR-005 (due part belongs to dates) |
| §11 row: 2026-09-30-q4-offsite.md items outside Action items, nested, `*`/`+`, table row, `ACTION:` line | TC-PAR-002, TC-PAR-040, TC-PAR-041 (owner part belongs to owners) |
| §11 row: 2026-09-21-incident-review.md blockquoted checkbox ignored | TC-PAR-001, TC-PAR-045 |
| §11 row: 2026-10-09-security-review.md checkbox in code fence and HTML comment ignored | TC-PAR-003, TC-PAR-050 |
| §11 row: 2026-09-18-design-review.md `@anita:` etc. (raw text only at parser level) | TC-PAR-042 |
| §11: "All other fixture files are normal notes and must parse" | TC-PAR-007 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 7 | | P1 | 24 |
| Positive | 18 | | P2 | 23 |
| Negative | 15 | | P3 | 14 |
| Edge | 14 | | | |
| Boundary | 4 | | | |
| Idempotency | 1 | | | |
| Safety | 2 | | | |
| **Total** | **61** | | **Total** | **61** |

Status: 54 Ready, 7 Blocked – spec gap.

## Area: Business flows — full real notes

### TC-PAR-001: Incident review note parses into header, the 4 real action items and no warnings; the blockquoted checkbox is excluded
- **REQ:** REQ-1.1, REQ-1.5, REQ-1.7
- **Rule:** P-2, P-3
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-21-incident-review.md` exists (LF, 17 lines).
- **Test data:** file `2026-09-21-incident-review.md`; line 9 is `> - [ ] Karan to refund affected customers by Friday` (inside the blockquote, lines 8–9).
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-21-incident-review.md", data)`.
- **Expected:** a `ParsedNote` with file = `2026-09-21-incident-review.md`; title = `Incident review: billing double-charge`; meeting_date = 2026-09-21; attendees = (Sam Okafor, Rahul Verma, Priya Shah, Karan Joshi); items = exactly 4: (14, `Sam to write the postmortem by EOD tomorrow`, False), (15, `Rahul to add idempotency keys to the payment call by Friday`, False), (16, `Priya to add a regression test for double charge by 25 Sep`, False), (17, `Karan to refund affected customers`, False); no item has line 9 or text containing `by Friday` with `Karan`; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_incident_review_parses_four_items_and_ignores_blockquote
- **Status:** Ready

### TC-PAR-002: Q4 offsite note yields 7 items from any section (nested, `*`, `+`) plus one table-row and one ACTION warning
- **REQ:** REQ-1.1, REQ-1.5, REQ-1.6, REQ-1.8
- **Rule:** P-2, P-3, P-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-30-q4-offsite.md` exists (LF, 27 lines, no `## Action items` section).
- **Test data:** file `2026-09-30-q4-offsite.md`; table at lines 20–22 (`| Owner | Action | Due |`, `|-------|--------|-----|`, `| Anita | Refresh the brand kit | 2026-10-09 |`); line 24 `ACTION: Karan to circulate the offsite summary tomorrow`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-30-q4-offsite.md", data)`.
- **Expected:** `ParsedNote` with title = `Q4 planning offsite`; meeting_date = 2026-09-30; attendees = (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer, Priya Shah, Rahul Verma); items = exactly 7, all checked = False, in this order:
  | line | text | line_text |
  |---|---|---|
  | 9 | `Meera to finalise the Q4 sales targets by Oct 3rd` | `- [ ] Meera to finalise the Q4 sales targets by Oct 3rd` |
  | 10 | `Karan to validate targets against the budget by Oct 5th` | `  - [ ] Karan to validate targets against the budget by Oct 5th` |
  | 11 | `Lena to run the customer survey, results due 15 October` | `* [ ] Lena to run the customer survey, results due 15 October` |
  | 12 | `Sam to propose the on-call rotation by mid-October` | `+ [ ] Sam to propose the on-call rotation by mid-October` |
  | 16 | `Priya to own the hiring plan for the two QA roles` | `- [ ] Priya to own the hiring plan for the two QA roles` |
  | 17 | `Rahul to prepare the architecture overview by Friday` | `- [ ] Rahul to prepare the architecture overview by Friday` |
  | 18 | `Everyone to submit their Q4 goals by 7 Oct` | `- [ ] Everyone to submit their Q4 goals by 7 Oct` |
  warnings = exactly 2: `TABLE_ROW_TASK@22` and `ACTION_LINE@24`, both with file = `2026-09-30-q4-offsite.md`; no item at lines 22 or 24; no warning for lines 20 or 21.
- **Automation:** tests/unit/test_note_parser.py::test_q4_offsite_parses_seven_items_and_two_warnings
- **Status:** Ready

### TC-PAR-003: Security review note yields 4 items; the fenced template checkbox and the commented-out checkbox are excluded
- **REQ:** REQ-1.5, REQ-1.6, REQ-1.7
- **Rule:** P-3
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-10-09-security-review.md` exists (21 lines).
- **Test data:** fence lines 8–11 (line 10 `- [ ] Owner to remediate finding by <date>`); line 13 `<!-- - [ ] Sam to buy hardware tokens for everyone by Friday  (cut from the agenda, not agreed) -->`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-10-09-security-review.md", data)`.
- **Expected:** title = `Security review`; meeting_date = 2026-10-09; attendees = (Sam Okafor, Rahul Verma, Priya Shah, Karan Joshi); items = exactly 4: (18, `Sam to enable MFA on all admin accounts by 2026-10-16`, False), (19, `Rahul to patch the outdated express dependency by Monday`, False), (20, `Priya to document the incident response steps by 23 Oct`, False), (21, `Karan to revoke access for the two ex-contractors`, True); no item text contains `Owner to remediate` or `buy hardware tokens`; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_security_review_ignores_fenced_and_commented_checkboxes
- **Status:** Ready

### TC-PAR-004: YAML-frontmatter standup parses header from frontmatter and items with absolute line numbers
- **REQ:** REQ-1.2
- **Rule:** P-2
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-16-standup.md` exists (frontmatter lines 1–5, `attendees: [Anita Desai, Lena Fischer, Meera Iyer]`).
- **Test data:** file `2026-09-16-standup.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-16-standup.md", data)`.
- **Expected:** title = `Team standup`; meeting_date = 2026-09-16; attendees = (Anita Desai, Lena Fischer, Meera Iyer); items = exactly 2: (11, `Lena to draft the case study outline by 2026-09-21`, False), (12, `Meera to update the pipeline sheet by Friday`, False); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_standup_parses_header_and_two_items
- **Status:** Ready

### TC-PAR-005: CRLF finance sync parses 4 items with `[X]`, `*` and `+` bullets and no carriage returns in any value
- **REQ:** REQ-1.3, REQ-1.5, REQ-1.6
- **Rule:** P-1, P-3
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-10-02-finance-sync.md` exists; every line ends in CRLF (`\r\n`).
- **Test data:** file `2026-10-02-finance-sync.md`; line 9 `- [X] …`, line 10 `* [ ] …`, line 11 `+ [ ] …`, line 12 `- [ ] …`.
- **Steps:**
  1. Read the fixture bytes (assert `b"\r\n"` is present, as a precondition check).
  2. Call `parse_note("2026-10-02-finance-sync.md", data)`.
- **Expected:** title = `Finance sync`; meeting_date = 2026-10-02; attendees = (Karan Joshi, Sam Okafor, Meera Iyer); items = exactly 4: (9, `Karan to approve the Q4 cloud spend`, True), (10, `Sam to cut cloud costs by 10% — proposal by 2026-10-09`, False), (11, `Meera to share the Q4 pipeline forecast by Wednesday`, False), (12, `Karan to prepare the board finance slide by 12 Oct`, False); item 10 line_text = `* [ ] Sam to cut cloud costs by 10% — proposal by 2026-10-09` (U+2014 em dash kept); no `\r` in title, any attendee, any `text` or any `line_text`; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_crlf_finance_sync_parses_four_items_without_carriage_returns
- **Status:** Ready

### TC-PAR-006: Standup with no Attendees line is parsed with its items and exactly one MISSING_ATTENDEES warning
- **REQ:** REQ-2.3, REQ-1.1
- **Rule:** P-2
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-23-standup.md` exists (lines 1–2 are `# Meeting: Team standup`, `Date: 2026-09-23`; no Attendees line).
- **Test data:** file `2026-09-23-standup.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-23-standup.md", data)`.
- **Expected:** a `ParsedNote` (not skipped); title = `Team standup`; meeting_date = 2026-09-23; attendees = (); items = exactly 2: (8, `Rahul to rebase the feature branch by Thursday`, False), (9, `Sam to rotate the staging credentials`, False); warnings = exactly 1: code `MISSING_ATTENDEES` (value `missing-attendees`), line = None, file = `2026-09-23-standup.md`.
- **Automation:** tests/unit/test_note_parser.py::test_missing_attendees_note_is_parsed_with_one_warning
- **Status:** Ready

### TC-PAR-007: Sweep of all 35 `.md` fixtures: exactly 4 skipped with fixed reasons, 31 parsed with exact item counts, no exception
- **REQ:** REQ-2.1, REQ-1.5, REQ-1.7, REQ-1.8, REQ-2.3
- **Rule:** P-1, P-2, P-3, P-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** `tests/fixtures/notes/` holds 36 files: 35 `*.md` plus `2026-09-19-offsite-draft.txt`. The `.txt` file is not passed to the parser (ignoring non-`.md` files is ingest's job, REQ-2.4).
- **Test data:** every `*.md` in `tests/fixtures/notes/`, sorted by name. Expected per file (checked = line numbers of items with checked = True):
  | File | Result | Items | Checked lines | Warnings |
  |---|---|---|---|---|
  | 2026-09-01-quote-portal-kickoff.md | parsed | 4 | – | none |
  | 2026-09-02-standup.md | parsed | 2 | – | none |
  | 2026-09-03-billing-migration-sync.md | parsed | 4 | – | none |
  | 2026-09-08-quote-portal-weekly.md | parsed | 4 | 12 | none |
  | 2026-09-09-notes-final-v2.md | skipped `empty file` | – | – | – |
  | 2026-09-09-qa-standup.md | parsed | 2 | – | none |
  | 2026-09-10-acme-renewal-prep.md | parsed | 4 | – | none |
  | 2026-09-14-onboarding-flow-design.md | parsed | 4 | – | none |
  | 2026-09-15-quote-portal-weekly.md | parsed | 4 | 9 | none |
  | 2026-09-16-standup.md | parsed | 2 | – | none |
  | 2026-09-17-billing-migration-sync.md | parsed | 4 | 11 | none |
  | 2026-09-18-design-review.md | parsed | 5 | – | none |
  | 2026-09-21-incident-review.md | parsed | 4 | – | none |
  | 2026-09-22-quote-portal-weekly.md | parsed | 4 | 10 | none |
  | 2026-09-23-standup.md | parsed | 2 | – | MISSING_ATTENDEES (line None) |
  | 2026-09-24-onboarding-flow-design.md | parsed | 4 | 10 | none |
  | 2026-09-25-qa-sync.md | parsed | 2 | – | none |
  | 2026-09-28-acme-renewal-checkin.md | parsed | 4 | – | none |
  | 2026-09-29-billing-cutover-planning.md | parsed | 4 | – | none |
  | 2026-09-30-q4-offsite.md | parsed | 7 | – | TABLE_ROW_TASK@22, ACTION_LINE@24 |
  | 2026-09-30-standup.md | parsed | 2 | – | none |
  | 2026-10-01-quote-portal-weekly.md | parsed | 4 | 9 | none |
  | 2026-10-02-finance-sync.md | parsed | 4 | 9 | none |
  | 2026-10-03-sales-pipeline.md | skipped `unparseable meeting date: 'sometime last week'` | – | – | – |
  | 2026-10-05-onboarding-retro.md | parsed | 4 | 11 | none |
  | 2026-10-06-quote-portal-weekly.md | parsed | 4 | – | none |
  | 2026-10-07-standup.md | parsed | 2 | – | none |
  | 2026-10-08-billing-go-no-go.md | parsed | 4 | 12 | none |
  | 2026-10-09-security-review.md | parsed | 4 | 21 | none |
  | 2026-10-10-sales-weekly.md | parsed | 3 | 11 | none |
  | 2026-10-12-billing-post-cutover.md | parsed | 4 | – | none |
  | 2026-10-13-quote-portal-weekly.md | parsed | 4 | 9 | none |
  | 2026-10-14-acme-renewal-wrapup.md | parsed | 4 | 11 | none |
  | scratch.md | skipped `binary content` | – | – | – |
  | untitled.md | skipped `no header` | – | – | – |
- **Steps:**
  1. For each `*.md` fixture (sorted), read its bytes and call `parse_note(name, data)`; record the result type, reason or items and warnings.
  2. Compare every row with the table; count totals.
- **Expected:** no call raises; each row matches the table; totals: 35 calls, 31 `ParsedNote`, exactly 4 `SkippedNote` (the 4 rows above, with exactly those reason strings), 113 items in total of which 13 have checked = True, 3 warnings in total (1 in `2026-09-23-standup.md`, 2 in `2026-09-30-q4-offsite.md`).
- **Automation:** tests/unit/test_note_parser.py::test_fixture_sweep_skips_exactly_four_and_parses_the_rest
- **Status:** Ready

## Area: Fatal checks and skip reasons (P-1, REQ-2.1)

### TC-PAR-008: The zero-byte fixture is skipped with reason `empty file`
- **REQ:** REQ-2.1
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-09-notes-final-v2.md` exists and is 0 bytes.
- **Test data:** file `2026-09-09-notes-final-v2.md`, data = `b""`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-09-notes-final-v2.md", data)`.
- **Expected:** `SkippedNote(file="2026-09-09-notes-final-v2.md", reason="empty file")`; no exception.
- **Automation:** tests/unit/test_note_parser.py::test_empty_fixture_is_skipped_as_empty_file
- **Status:** Ready

### TC-PAR-009: Whitespace-only content is skipped with reason `empty file`
- **REQ:** REQ-2.1
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; parametrised data:
  | data | reason |
  |---|---|
  | `b"   "` | `empty file` |
  | `b"\n\n\n"` | `empty file` |
  | `b" \t\r\n \r\n"` | `empty file` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason="empty file")`.
- **Automation:** tests/unit/test_note_parser.py::test_whitespace_only_note_is_skipped_as_empty_file
- **Status:** Ready

### TC-PAR-010: scratch.md (NUL bytes plus invalid UTF-8) is skipped with reason `binary content`
- **REQ:** REQ-2.1
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `scratch.md` exists (249 bytes; byte 0 is `0x00`, it also contains `0xFF 0xFE` and a PNG signature, i.e. it is not valid UTF-8 either).
- **Test data:** file `scratch.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("scratch.md", data)`.
- **Expected:** `SkippedNote(file="scratch.md", reason="binary content")` (the NUL check runs before the UTF-8 check, so the reason is not `not valid UTF-8`); no exception.
- **Automation:** tests/unit/test_note_parser.py::test_scratch_binary_fixture_is_skipped_as_binary_content
- **Status:** Ready

### TC-PAR-011: A single NUL byte anywhere in an otherwise valid note skips it as `binary content`
- **REQ:** REQ-2.1
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"- [ ] Sam to send the notes\x00\n"` (valid header, valid UTF-8, one NUL at the end of line 5).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `SkippedNote(file="synthetic.md", reason="binary content")`; no items are returned.
- **Automation:** tests/unit/test_note_parser.py::test_nul_byte_in_valid_note_is_skipped_as_binary_content
- **Status:** Ready

### TC-PAR-012: Bytes that are not valid UTF-8 (and contain no NUL) are skipped with reason `not valid UTF-8`
- **REQ:** REQ-2.1, REQ-1.3
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: Caf\xe9 sync\nDate: 2026-09-01\nAttendees: Sam Okafor\n\n- [ ] Sam to book the caf\xe9\n"` (Latin-1 `é` = lone byte `0xE9`).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `SkippedNote(file="synthetic.md", reason="not valid UTF-8")`; no exception.
- **Automation:** tests/unit/test_note_parser.py::test_invalid_utf8_note_is_skipped
- **Status:** Ready

### TC-PAR-013: untitled.md (checkboxes, no header) is skipped with reason `no header`
- **REQ:** REQ-2.1
- **Rule:** P-1, P-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `untitled.md` exists; line 1 is `- [ ] Sam to chase the vendor`, no `Date:` line, no frontmatter.
- **Test data:** file `untitled.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("untitled.md", data)`.
- **Expected:** `SkippedNote(file="untitled.md", reason="no header")`; its 2 checkbox lines are not returned anywhere.
- **Automation:** tests/unit/test_note_parser.py::test_untitled_fixture_is_skipped_as_no_header
- **Status:** Ready

### TC-PAR-014: A line-header note with title and attendees but no `Date:` line is skipped as `no header`
- **REQ:** REQ-2.1, REQ-1.1
- **Rule:** P-1, P-2
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; parametrised data:
  | data | reason |
  |---|---|
  | `b"# Meeting: Planning\nAttendees: Sam Okafor\n\n## Action items\n- [ ] Sam to plan the sprint\n"` | `no header` |
  | `b"just some prose, no header at all\n"` | `no header` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason="no header")`.
- **Automation:** tests/unit/test_note_parser.py::test_note_without_date_line_is_skipped_as_no_header
- **Status:** Ready

### TC-PAR-015: A header whose date has no value is skipped as `missing meeting date`
- **REQ:** REQ-2.1
- **Rule:** P-1, P-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; parametrised data:
  | Header kind | data | reason |
  |---|---|---|
  | line header, empty `Date:` | `b"# Meeting: X\nDate:\nAttendees: Sam Okafor\n"` | `missing meeting date` |
  | frontmatter without `date` key | `b"---\ntitle: X\nattendees: [Sam Okafor]\n---\n- [ ] Sam to do it\n"` | `missing meeting date` |
  | frontmatter `date:` with null value | `b"---\ntitle: X\ndate:\nattendees: [Sam Okafor]\n---\n"` | `missing meeting date` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason="missing meeting date")`.
- **Automation:** tests/unit/test_note_parser.py::test_header_without_date_value_is_skipped_as_missing_meeting_date
- **Status:** Ready

### TC-PAR-016: sales-pipeline fixture is skipped with reason `unparseable meeting date: 'sometime last week'`
- **REQ:** REQ-2.1, REQ-1.4
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-10-03-sales-pipeline.md` exists; line 2 is `Date: sometime last week`.
- **Test data:** file `2026-10-03-sales-pipeline.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-10-03-sales-pipeline.md", data)`.
- **Expected:** `SkippedNote(file="2026-10-03-sales-pipeline.md", reason="unparseable meeting date: 'sometime last week'")` (exact string, single quotes).
- **Automation:** tests/unit/test_note_parser.py::test_sales_pipeline_is_skipped_as_unparseable_meeting_date
- **Status:** Ready

### TC-PAR-017: Other unparseable date values produce the reason with the value quoted verbatim
- **REQ:** REQ-2.1, REQ-1.4
- **Rule:** P-1
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: X\nDate: <value>\nAttendees: Sam Okafor\n"` unless stated:
  | Date value | reason |
  |---|---|
  | `2026-02-30` (invalid calendar date) | `unparseable meeting date: '2026-02-30'` |
  | `09/01/2026` | `unparseable meeting date: '09/01/2026'` |
  | `September 9, 2026` (month first, not a REQ-1.4 form) | `unparseable meeting date: 'September 9, 2026'` |
  | frontmatter `b"---\ntitle: X\ndate: next Tuesday\nattendees: [Sam Okafor]\n---\n"` | `unparseable meeting date: 'next Tuesday'` |
- **Steps:**
  1. For each row build the bytes and call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason=<reason column>)`.
- **Automation:** tests/unit/test_note_parser.py::test_unparseable_date_reason_quotes_the_value
- **Status:** Ready

### TC-PAR-018: Frontmatter that is not valid YAML or not a mapping is skipped as `invalid frontmatter`
- **REQ:** REQ-2.1, REQ-1.2
- **Rule:** P-1, P-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; parametrised data:
  | Case | data | reason |
  |---|---|---|
  | invalid YAML (unclosed flow list) | `b"---\ntitle: Ops sync\ndate: 2026-09-01\nattendees: [Anita Desai, Lena Fischer\n---\n- [ ] Anita to do it\n"` | `invalid frontmatter` |
  | YAML list, not a mapping | `b"---\n- Anita Desai\n- Lena Fischer\n---\n- [ ] Anita to do it\n"` | `invalid frontmatter` |
  | YAML scalar, not a mapping | `b"---\njust a sentence\n---\n- [ ] Anita to do it\n"` | `invalid frontmatter` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason="invalid frontmatter")`; no `yaml.YAMLError` escapes.
- **Automation:** tests/unit/test_note_parser.py::test_invalid_or_non_mapping_frontmatter_is_skipped
- **Status:** Ready

### TC-PAR-019: Decision table — fatal checks are applied in the P-1 order
- **REQ:** REQ-2.1, REQ-1.3
- **Rule:** P-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; parametrised data:
  | data | Conditions present | reason |
  |---|---|---|
  | `b"\x00"` | NUL only (NUL is not whitespace, so not empty) | `binary content` |
  | `b"  \x00  \n"` | whitespace + NUL | `binary content` |
  | `b"\xff\xfe\x00#"` | NUL + invalid UTF-8 | `binary content` |
  | `b"\xff\xfe# Meeting: X\n"` | invalid UTF-8, no NUL | `not valid UTF-8` |
  | `b"Date: 2026-02-30\n\xe9\n"` | invalid UTF-8 + bad date | `not valid UTF-8` |
  | `b"\xef\xbb\xbf"` | UTF-8 BOM only (not whitespace; decodes to empty text) | `no header` |
  | `b"\xef\xbb\xbf\r\n\r\n"` | BOM + blank CRLF lines | `no header` |
  | `b"# Meeting: X\nDate: soon\n"` | header, bad date, no attendees | `unparseable meeting date: 'soon'` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason=<reason column>)`; no row raises.
- **Automation:** tests/unit/test_note_parser.py::test_fatal_checks_apply_in_spec_order
- **Status:** Ready

## Area: Line header (P-2, REQ-1.1)

### TC-PAR-020: Title comes from `# Meeting:`, else the first `# ` heading, else defaults to empty string
- **REQ:** REQ-1.1
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; each data ends with `Date: 2026-09-01\nAttendees: Sam Okafor\n`:
  | Preamble before `Date:` | title |
  |---|---|
  | `# Meeting: Weekly sync\n` | `Weekly sync` |
  | `# Meeting: Incident review: billing double-charge\n` (colon in title) | `Incident review: billing double-charge` |
  | `# Weekly sync\n` | `Weekly sync` |
  | `# Draft\n# Meeting: Weekly sync\n` | `Weekly sync` |
  | `# First\n# Second\n` | `First` |
  | (nothing) | `""` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row is a `ParsedNote` with title = <title column>, meeting_date = 2026-09-01, attendees = (Sam Okafor,), items = (), warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_line_header_title_rules_and_default
- **Status:** Ready

### TC-PAR-021: Line-header keys `Date:` and `Attendees:` are matched case-insensitively
- **REQ:** REQ-1.1
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | data | meeting_date | attendees |
  |---|---|---|
  | `b"# Meeting: X\nDATE: 2026-09-01\nATTENDEES: Sam Okafor\n"` | 2026-09-01 | (Sam Okafor) |
  | `b"# Meeting: X\ndate: 2026-09-01\nattendees: Sam Okafor, Anita Desai\n"` | 2026-09-01 | (Sam Okafor, Anita Desai) |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row is a `ParsedNote` with title = `X` and the meeting_date/attendees of its row; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_line_header_keys_are_case_insensitive
- **Status:** Ready

### TC-PAR-022: Meeting dates in every REQ-1.4 form are parsed (fixtures and synthetic)
- **REQ:** REQ-1.4, REQ-1.1
- **Rule:** P-1, P-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixtures `2026-09-09-qa-standup.md` (line 2 `Date: 9 September 2026`) and `2026-09-14-onboarding-flow-design.md` (line 2 `Date: Monday, 14 September 2026`) exist.
- **Test data:** fixture rows, then synthetic `b"# Meeting: X\nDate: <value>\nAttendees: Sam Okafor\n"`:
  | Source / Date value | meeting_date |
  |---|---|
  | `2026-09-09-qa-standup.md` | 2026-09-09 (2 items, lines 9 and 10) |
  | `2026-09-14-onboarding-flow-design.md` | 2026-09-14 (4 items, lines 9–12) |
  | `2026-09-01` | 2026-09-01 |
  | `9 September 2026` | 2026-09-09 |
  | `14 Sep 2026` | 2026-09-14 |
  | `Monday, 14 September 2026` | 2026-09-14 |
  | `Mon 14 Sep 2026` | 2026-09-14 |
  | `monday, 14 SEPTEMBER 2026` | 2026-09-14 |
  | `Tuesday, 14 September 2026` (weekday not cross-checked, dates D-1) | 2026-09-14 |
- **Steps:**
  1. For each row call `parse_note(<file name>, data)`.
- **Expected:** each row is a `ParsedNote` with meeting_date = <meeting_date column> (and the stated item counts for the fixture rows); none is skipped.
- **Automation:** tests/unit/test_note_parser.py::test_meeting_date_forms_are_parsed
- **Status:** Ready

### TC-PAR-023: Attendees are split on commas, stripped, emptied entries dropped and duplicates removed keeping order
- **REQ:** REQ-1.1
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: X\nDate: 2026-09-01\nAttendees: Anita Desai, , Lena Fischer,Anita Desai ,  Sam Okafor,\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** attendees = (Anita Desai, Lena Fischer, Sam Okafor) (exactly 3, this order); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_line_header_attendees_are_normalised
- **Status:** Ready

### TC-PAR-024: A line header whose attendees resolve to none still parses, with one MISSING_ATTENDEES warning
- **REQ:** REQ-2.3
- **Rule:** P-2
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; each data = `b"# Meeting: X\nDate: 2026-09-01\n<attendees line>\n- [ ] Sam to do it\n"`:
  | Attendees line | attendees |
  |---|---|
  | `Attendees:` | () |
  | `Attendees:    ` | () |
  | `Attendees: , ,` | () |
  | `Attendees: Sam Okafor` (control) | (Sam Okafor) |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row is a `ParsedNote` with 1 item (4, `Sam to do it`, False). The first three rows: attendees = () and warnings = exactly [`MISSING_ATTENDEES`, line None, file `synthetic.md`]. Control row: warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_empty_attendees_value_warns_missing_attendees
- **Status:** Ready

### TC-PAR-025: A `Date:` line after the first `## ` heading or after the first checkbox is outside the preamble, so the note has no header
- **REQ:** REQ-1.1, REQ-2.1
- **Rule:** P-2
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | Case | data | reason |
  |---|---|---|
  | Date after `## ` | `b"# Meeting: Late date\n\n## Notes\nDate: 2026-09-01\nAttendees: Sam Okafor\n- [ ] Sam to do it\n"` | `no header` |
  | Date after a checkbox | `b"# Meeting: Late date\n- [ ] Sam to do it\nDate: 2026-09-01\n"` | `no header` |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns `SkippedNote(file="synthetic.md", reason="no header")`.
- **Automation:** tests/unit/test_note_parser.py::test_date_after_preamble_boundary_means_no_header
- **Status:** Ready

### TC-PAR-026: The first checkbox ends the preamble: it is an item, and an Attendees line after it is not read
- **REQ:** REQ-1.1, REQ-1.5, REQ-2.3
- **Rule:** P-2, P-3
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: Quick\nDate: 2026-09-01\n- [ ] Sam to send the notes\nAttendees: Sam Okafor\n"` (no `##` heading at all).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` with title = `Quick`; meeting_date = 2026-09-01; attendees = (); items = exactly [(3, `Sam to send the notes`, False)]; warnings = exactly [`MISSING_ATTENDEES`, line None].
- **Automation:** tests/unit/test_note_parser.py::test_first_checkbox_ends_preamble_and_is_an_item
- **Status:** Ready

### TC-PAR-027: A `### ` heading before `Date:` — does it end the preamble?
- **REQ:** REQ-1.1
- **Rule:** P-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: X\n### Context\nDate: 2026-09-01\nAttendees: Sam Okafor\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified. P-2 says the preamble ends at "the first `## ` heading"; `### Context` does not literally start with `## `. Expected result is either `ParsedNote` (meeting_date 2026-09-01) or `SkippedNote` reason `no header` — to be decided in requirements.md (see Spec gaps).
- **Automation:** tests/unit/test_note_parser.py::test_level_three_heading_and_preamble_boundary
- **Status:** Blocked – spec gap

### TC-PAR-028: Two `Date:` lines in the preamble — which one is the meeting date?
- **REQ:** REQ-1.1
- **Rule:** P-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"# Meeting: X\nDate: 2026-09-01\nDate: 2026-09-02\nAttendees: Sam Okafor\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified (first wins, last wins, or skip). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_duplicate_date_lines_in_preamble
- **Status:** Blocked – spec gap

## Area: YAML frontmatter (P-2, REQ-1.2)

### TC-PAR-029: Second frontmatter fixture parses with attendees as a YAML list
- **REQ:** REQ-1.2
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-30-standup.md` exists (frontmatter lines 1–5 with `attendees: [Priya Nair, Sam Okafor, Karan Joshi]`).
- **Test data:** file `2026-09-30-standup.md`.
- **Steps:**
  1. Read the fixture bytes.
  2. Call `parse_note("2026-09-30-standup.md", data)`.
- **Expected:** title = `Team standup`; meeting_date = 2026-09-30; attendees = (Priya Nair, Sam Okafor, Karan Joshi); items = exactly 2: (11, `Karan to approve the Q4 cloud spend by 2026-10-02`, False), (12, `Priya to share the Q4 roadmap draft by Friday`, False); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_attendees_as_list
- **Status:** Ready

### TC-PAR-030: Frontmatter attendees as a comma-separated string are split, stripped and de-duplicated
- **REQ:** REQ-1.2
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | Case | data | attendees |
  |---|---|---|
  | string | `b"---\ntitle: Ops sync\ndate: 2026-09-01\nattendees: Anita Desai, Lena Fischer, Anita Desai\n---\n- [ ] Anita to file the report\n"` | (Anita Desai, Lena Fischer) |
  | list with duplicate | `b"---\ntitle: Ops sync\ndate: 2026-09-01\nattendees: [Anita Desai, Lena Fischer, Anita Desai]\n---\n- [ ] Anita to file the report\n"` | (Anita Desai, Lena Fischer) |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row: title = `Ops sync`; meeting_date = 2026-09-01; attendees = <attendees column>; items = [(6, `Anita to file the report`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_attendees_as_comma_string
- **Status:** Ready

### TC-PAR-031: Frontmatter keys are case-insensitive and unknown keys are ignored
- **REQ:** REQ-1.2
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\nTitle: Ops sync\nDATE: 2026-09-01\nAttendees: [Sam Okafor]\nlocation: Pune\n---\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` with title = `Ops sync`; meeting_date = 2026-09-01; attendees = (Sam Okafor,); items = (); warnings = (); `location` has no effect.
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_keys_case_insensitive_unknown_ignored
- **Status:** Ready

### TC-PAR-032: Frontmatter with only a date defaults title to "" and warns MISSING_ATTENDEES
- **REQ:** REQ-1.2, REQ-2.3
- **Rule:** P-2
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\ndate: 2026-09-01\n---\n- [ ] Sam to do it\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` with title = `""`; meeting_date = 2026-09-01; attendees = (); items = [(4, `Sam to do it`, False)]; warnings = exactly [`MISSING_ATTENDEES`, line None, file `synthetic.md`].
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_defaults_title_and_warns_missing_attendees
- **Status:** Ready

### TC-PAR-033: Frontmatter date accepts a YAML date and the REQ-1.4 string forms
- **REQ:** REQ-1.2, REQ-1.4
- **Rule:** P-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\ntitle: X\ndate: <value>\nattendees: [Sam Okafor]\n---\n"`:
  | `date:` value | YAML loads as | meeting_date |
  |---|---|---|
  | `2026-09-16` | `datetime.date` | 2026-09-16 |
  | `"2026-09-16"` | str | 2026-09-16 |
  | `"9 September 2026"` | str | 2026-09-09 |
  | `Monday, 14 September 2026` | str | 2026-09-14 |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row is a `ParsedNote` with meeting_date = <meeting_date column>.
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_date_forms
- **Status:** Ready

### TC-PAR-034: When the first line is `---`, the frontmatter is the header and a body `Date:` line is not used; BOM before `---` is allowed
- **REQ:** REQ-1.2, REQ-1.3
- **Rule:** P-2
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | Case | data | Expected |
  |---|---|---|
  | frontmatter without date, `Date:` in body | `b"---\ntitle: Ops sync\nattendees: [Sam Okafor]\n---\nDate: 2026-09-01\n- [ ] Sam to do it\n"` | `SkippedNote` reason `missing meeting date` |
  | UTF-8 BOM then frontmatter | `b"\xef\xbb\xbf---\ntitle: Ops sync\ndate: 2026-09-01\nattendees: [Sam Okafor]\n---\n- [ ] Sam to do it\n"` | `ParsedNote` title `Ops sync`, meeting_date 2026-09-01, items [(6, `Sam to do it`, False)], warnings () |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row matches its Expected column.
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_takes_precedence_and_allows_bom
- **Status:** Ready

### TC-PAR-035: Frontmatter opened with `---` but never closed
- **REQ:** REQ-1.2, REQ-2.1
- **Rule:** P-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\ntitle: Ops sync\ndate: 2026-09-01\nattendees: [Sam Okafor]\n\n- [ ] Sam to do it\n"` (no closing `---`).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified (`invalid frontmatter`, `no header`, or fall back to a line header). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_unclosed_frontmatter
- **Status:** Blocked – spec gap

### TC-PAR-036: Frontmatter `date: 2026-02-30` (YAML date-shaped but invalid)
- **REQ:** REQ-1.2, REQ-2.1
- **Rule:** P-1, P-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\ntitle: X\ndate: 2026-02-30\nattendees: [Sam Okafor]\n---\n"`. `yaml.safe_load` raises a `ValueError` (not a `yaml.YAMLError`) for this timestamp.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified: `invalid frontmatter`, `unparseable meeting date: '2026-02-30'`, or an exception left to ingest (REQ-2.5). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_frontmatter_invalid_calendar_date
- **Status:** Blocked – spec gap

### TC-PAR-037: Empty frontmatter block (`---` immediately followed by `---`)
- **REQ:** REQ-1.2, REQ-2.1
- **Rule:** P-1, P-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\n---\n- [ ] Sam to do it\n"` (`yaml.safe_load("")` returns None).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified: `invalid frontmatter` (None is not a mapping) or `missing meeting date` (P-1 lists the date check first). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_empty_frontmatter_block
- **Status:** Blocked – spec gap

## Area: Encoding and line endings (P-1, REQ-1.3)

### TC-PAR-038: The same note gives identical results with LF, CRLF, mixed endings, with and without a UTF-8 BOM
- **REQ:** REQ-1.3
- **Rule:** P-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; base text N = `"# Meeting: Encoding check\nDate: 2026-09-01\nAttendees: Anita Desai, Sam Okafor\n\n- [ ] Anita to check the BOM\n* [x] Sam to check CRLF\n"`:
  | Variant | bytes |
  |---|---|
  | LF | `N.encode("utf-8")` |
  | LF + BOM | `b"\xef\xbb\xbf" + N.encode("utf-8")` |
  | CRLF | `N.replace("\n", "\r\n").encode("utf-8")` |
  | CRLF + BOM | `b"\xef\xbb\xbf" + N.replace("\n", "\r\n").encode("utf-8")` |
  | mixed (lines 1–3 CRLF, rest LF) | `b"# Meeting: Encoding check\r\nDate: 2026-09-01\r\nAttendees: Anita Desai, Sam Okafor\r\n\n- [ ] Anita to check the BOM\n* [x] Sam to check CRLF\n"` |
- **Steps:**
  1. For each variant call `parse_note("synthetic.md", data)`.
- **Expected:** every variant returns an equal `ParsedNote`: title = `Encoding check` (no leading `﻿`); meeting_date = 2026-09-01; attendees = (Anita Desai, Sam Okafor); items = [(5, `Anita to check the BOM`, False, line_text `- [ ] Anita to check the BOM`), (6, `Sam to check CRLF`, True, line_text `* [x] Sam to check CRLF`)]; warnings = (); no `\r` or `﻿` in any string value.
- **Automation:** tests/unit/test_note_parser.py::test_line_endings_and_bom_give_identical_results
- **Status:** Ready

## Area: Checkbox extraction (P-3, REQ-1.5, REQ-1.6)

### TC-PAR-039: Every list marker `-`, `*`, `+` with `[ ]`, `[x]`, `[X]` is an item; `[x]`/`[X]` mean checked
- **REQ:** REQ-1.5, REQ-1.6
- **Rule:** P-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + <line> + b"\n"` (the line is line 5):
  | line | text | checked |
  |---|---|---|
  | `- [ ] Sam to send the notes` | `Sam to send the notes` | False |
  | `- [x] Sam to send the notes` | `Sam to send the notes` | True |
  | `- [X] Sam to send the notes` | `Sam to send the notes` | True |
  | `* [ ] Sam to send the notes` | `Sam to send the notes` | False |
  | `* [x] Sam to send the notes` | `Sam to send the notes` | True |
  | `+ [ ] Sam to send the notes` | `Sam to send the notes` | False |
  | `+ [X] Sam to send the notes` | `Sam to send the notes` | True |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row yields exactly one item (5, <text>, <checked>) with line_text = the line as written; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_checkbox_markers_and_states
- **Status:** Ready

### TC-PAR-040: Nested and indented checkboxes (spaces or tab) are independent items
- **REQ:** REQ-1.5
- **Rule:** P-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None (fixture `2026-09-30-q4-offsite.md` line 10 is also checked in TC-PAR-002).
- **Test data:** file `synthetic.md`; data = `H + b"- [ ] Anita to plan the launch\n  - [ ] Sam to book the venue\n    * [x] Sam to pay the deposit\n\t+ [ ] Anita to draft the invite\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly 4: (5, `Anita to plan the launch`, False), (6, `Sam to book the venue`, False, line_text `  - [ ] Sam to book the venue`), (7, `Sam to pay the deposit`, True, line_text `    * [x] Sam to pay the deposit`), (8, `Anita to draft the invite`, False, line_text `\t+ [ ] Anita to draft the invite`); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_nested_and_indented_checkboxes_are_items
- **Status:** Ready

### TC-PAR-041: Checkboxes are items in any section, not only under `## Action items`
- **REQ:** REQ-1.5
- **Rule:** P-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"## Discussion\n- [ ] Sam to note A\n## Parking lot\n- [x] Anita to note B\n## Action items\n- [ ] Sam to note C\n"`. Fixture `2026-09-30-q4-offsite.md` has items under `## Morning: where we are` (lines 9–12) and `## Afternoon: people and process` (lines 16–18).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(6, `Sam to note A`, False), (8, `Anita to note B`, True), (10, `Sam to note C`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_checkboxes_in_any_section_are_items
- **Status:** Ready

### TC-PAR-042: Item text is the raw stripped text after the box; line_text is the full original line; owners and due phrases are not resolved
- **REQ:** REQ-1.5
- **Rule:** P-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-18-design-review.md` exists (line 11 `- [ ] @anita: audit colour contrast on the dashboard by Mon`).
- **Test data:**
  | Source | line | text | line_text |
  |---|---|---|---|
  | synthetic `H + b"-   [ ]    Sam to trim spaces   \n"` | 5 | `Sam to trim spaces` | `-   [ ]    Sam to trim spaces   ` (trailing spaces kept) |
  | `2026-09-18-design-review.md` | 11 | `@anita: audit colour contrast on the dashboard by Mon` | `- [ ] @anita: audit colour contrast on the dashboard by Mon` |
  | `2026-09-18-design-review.md` | 12 | `Anita & Rahul to agree on the component API by Wednesday` | `- [ ] Anita & Rahul to agree on the component API by Wednesday` |
  | `2026-09-18-design-review.md` | 13 | `Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` | `- [ ] Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` |
- **Steps:**
  1. Call `parse_note` on each source and select the item with the stated line.
- **Expected:** each selected item has exactly the text and line_text of its row; `RawItem` has no owner or due field (only line, text, line_text, checked); the design-review note has exactly 5 items (lines 11–15) and warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_item_text_is_raw_and_line_text_is_original
- **Status:** Ready

### TC-PAR-043: Lines that only resemble checkboxes are not items and produce no warnings
- **REQ:** REQ-1.5
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + <line> + b"\n"`, one row at a time:
  | line | Why not an item |
  |---|---|
  | `-[ ] Sam no space after marker` | no whitespace after the list marker |
  | `- [ ]Sam no space after box` | no whitespace after `]` |
  | `- [] Sam empty box` | box has no mark character |
  | `- [y] Sam wrong mark` | mark is not space, x or X |
  | `- [ x] Sam padded mark` | two characters in the box |
  | `- [ ]` | no text |
  | `- [ ]     ` | only whitespace after the box |
  | `1. [ ] Sam numbered list` | `1.` is not `-`, `*` or `+` |
  | `[ ] Sam no list marker` | no list marker |
  | `-- [ ] Sam double dash` | marker not followed by whitespace |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns a `ParsedNote` with items = () and warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_checkbox_lookalikes_are_not_items
- **Status:** Ready

### TC-PAR-044: Item and warning line numbers are 1-based and absolute, counting frontmatter and blank lines
- **REQ:** REQ-1.5, REQ-1.8
- **Rule:** P-1, P-3, P-4
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `b"---\ntitle: Lines\ndate: 2026-09-01\nattendees: [Sam Okafor]\n---\n\n\n## Notes\n\n- [ ] Sam to check line ten\nACTION: Sam to check line eleven\n"` (lines 1–5 frontmatter, 6–7 blank, 8 heading, 9 blank, 10 checkbox, 11 ACTION).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(10, `Sam to check line ten`, False)]; warnings = exactly [`ACTION_LINE@11`]. (Fixture checks of the same rule: TC-PAR-004 lines 11–12, TC-PAR-003 lines 18–21.)
- **Automation:** tests/unit/test_note_parser.py::test_line_numbers_are_absolute_and_one_based
- **Status:** Ready

## Area: Ignored regions (P-3, REQ-1.7)

### TC-PAR-045: Blockquoted checkboxes (any indentation or nesting of `>`) are ignored
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-09-21-incident-review.md` line 9 `> - [ ] Karan to refund affected customers by Friday` (also asserted in TC-PAR-001).
- **Test data:** file `synthetic.md`; data = `H + b"> - [ ] Sam to ignore A\n  > - [ ] Sam to ignore B\n> > - [x] Sam to ignore C\n- [ ] Sam to keep D\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(8, `Sam to keep D`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_blockquoted_checkboxes_are_ignored
- **Status:** Ready

### TC-PAR-046: Checkboxes inside a backtick fence (with or without an info string) are ignored; the fence closes
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"```text\n- [ ] Sam to ignore A\n```\n- [ ] Sam to keep B\n  ```\n  - [ ] Sam to ignore C\n  ```\n- [ ] Sam to keep D\n"` (second fence is indented two spaces).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(8, `Sam to keep B`, False), (12, `Sam to keep D`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_backtick_fenced_checkboxes_are_ignored
- **Status:** Ready

### TC-PAR-047: Checkboxes inside a tilde fence are ignored; the fence closes
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"~~~\n* [x] Anita to ignore this\n~~~\n+ [ ] Anita to keep this\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(8, `Anita to keep this`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_tilde_fenced_checkboxes_are_ignored
- **Status:** Ready

### TC-PAR-048: A fence closes only with the same character; the other fence character inside it is plain content
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | Case | data | items |
  |---|---|---|
  | backtick fence, tilde inside | `H + b"```\n~~~\n- [ ] Sam to ignore A\n```\n- [ ] Sam to keep A\n"` | [(9, `Sam to keep A`, False)] |
  | tilde fence, backtick inside | `H + b"~~~\n```\n- [ ] Sam to ignore B\n~~~\n- [ ] Sam to keep B\n"` | [(9, `Sam to keep B`, False)] |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row has exactly the items of its row (line 7 is ignored because the fence opened on line 5 is still open); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_fence_closes_only_with_same_character
- **Status:** Ready

### TC-PAR-049: An unclosed fence ignores every later line, including table rows and ACTION lines
- **REQ:** REQ-1.7, REQ-1.8
- **Rule:** P-3, P-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"- [ ] Sam to keep before\n```\n- [ ] Sam to ignore after\n| Owner | Task |\n|---|---|\n| Sam | fix the login |\nACTION: Sam to ignore this\n"` (fence opens on line 6 and never closes).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` (not skipped); items = exactly [(5, `Sam to keep before`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_unclosed_fence_ignores_rest_of_note
- **Status:** Ready

### TC-PAR-050: Single-line HTML comments are ignored, including a checkbox line that merely touches a comment
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fixture `2026-10-09-security-review.md` line 13 (also asserted in TC-PAR-003).
- **Test data:** file `synthetic.md`; data = `H + b"<!-- - [ ] Sam to ignore A -->\n- [ ] Sam to ignore B <!-- not agreed -->\n<!-- note --> - [ ] Sam to ignore C\n- [ ] Sam to keep D\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(8, `Sam to keep D`, False)] (lines 5–7 are in or touch a comment span, P-3); warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_single_line_html_comments_are_ignored
- **Status:** Ready

### TC-PAR-051: A multi-line HTML comment is ignored from the `<!--` line through the `-->` line
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"<!--\n- [ ] Sam to ignore A\nACTION: Sam to ignore B\n--> - [ ] Sam to ignore C\n- [ ] Sam to keep D\n"` (comment spans lines 5–8).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** items = exactly [(9, `Sam to keep D`, False)]; warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_multi_line_html_comment_is_ignored
- **Status:** Ready

### TC-PAR-052: Table rows and ACTION lines inside a fence, a comment or a blockquote produce no warnings
- **REQ:** REQ-1.7, REQ-1.8
- **Rule:** P-3, P-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"```\n| Owner | Task |\n|---|---|\n| Sam | fix it |\nACTION: Sam to ignore A\n```\n<!--\nACTION: Sam to ignore B\n| Owner | Task |\n|---|---|\n| Sam | fix it |\n-->\n> ACTION: Sam to ignore C\n> | Owner | Task |\n> |---|---|\n> | Sam | fix it |\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` with items = () and warnings = () (no `TABLE_ROW_TASK`, no `ACTION_LINE`).
- **Automation:** tests/unit/test_note_parser.py::test_no_warnings_inside_ignored_regions
- **Status:** Ready

### TC-PAR-053: An HTML comment opened with `<!--` and never closed
- **REQ:** REQ-1.7
- **Rule:** P-3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"<!-- draft section\n- [ ] Sam to maybe ignore\nACTION: Sam to maybe ignore\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified (comment runs to end of file, like an unclosed fence, or only line 5 is ignored). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_unclosed_html_comment
- **Status:** Blocked – spec gap

## Area: Non-item warnings (P-4, REQ-1.8)

### TC-PAR-054: Each data row of a table whose header has an owner/action/task cell (any case) warns TABLE_ROW_TASK and is not an item
- **REQ:** REQ-1.8
- **Rule:** P-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None (fixture case: TC-PAR-002 line 22).
- **Test data:** file `synthetic.md`:
  - Row A (lower-case `owner`, upper-case `TASK`): `H + b"| owner | TASK | due |\n|---|---|---|\n| Sam | fix the login bug | Friday |\n| Anita | refresh the brand kit | 2026-10-09 |\n\nDone.\n"` (header line 5, separator line 6, data lines 7–8).
  - Row B (`Action` only): `H + b"| Action |\n|---|\n| Sam to send the deck |\n"` (data line 7).
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** Row A: warnings = exactly [`TABLE_ROW_TASK@7`, `TABLE_ROW_TASK@8`], code value `table-row-task`, file `synthetic.md`; no warning for lines 5 and 6; items = (). Row B: warnings = exactly [`TABLE_ROW_TASK@7`]; items = ().
- **Automation:** tests/unit/test_note_parser.py::test_task_table_rows_warn_per_data_row
- **Status:** Ready

### TC-PAR-055: Tables without an owner/action/task header, and `|` lines without a separator line, produce no warnings
- **REQ:** REQ-1.8
- **Rule:** P-4
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"| Metric | Value |\n|---|---|\n| Bugs | 37 |\n\n| Owner | Task |\n| Sam | fix it |\n"` (lines 5–7: table with non-task header; lines 9–10: `|` lines with no separator, so not a table).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** `ParsedNote` with items = () and warnings = ().
- **Automation:** tests/unit/test_note_parser.py::test_non_task_tables_do_not_warn
- **Status:** Ready

### TC-PAR-056: Lines starting with `ACTION:` and some text warn ACTION_LINE; they are never items
- **REQ:** REQ-1.8
- **Rule:** P-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None (fixture case: TC-PAR-002 line 24).
- **Test data:** file `synthetic.md`; data = `H + b"ACTION: Sam to send the notes\n   ACTION: Anita to book the room\nACTION:\nACTION:    \nNext ACTION: Sam to not warn\n"` (lines 5–9).
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** warnings = exactly [`ACTION_LINE@5`, `ACTION_LINE@6`], code value `action-line`, file `synthetic.md`; lines 7 and 8 (nothing after `ACTION:`) and line 9 (`ACTION:` not at line start) do not warn; items = ().
- **Automation:** tests/unit/test_note_parser.py::test_action_lines_warn_and_are_not_items
- **Status:** Ready

### TC-PAR-057: Table header cells that only contain the words (e.g. `Owner(s)`, `Action item`, `Tasks`)
- **REQ:** REQ-1.8
- **Rule:** P-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`; data = `H + b"| Owner(s) | Action item | Tasks |\n|---|---|---|\n| Sam | send deck | 1 |\n"`.
- **Steps:**
  1. Call `parse_note("synthetic.md", data)`.
- **Expected:** Not specified: P-4 says the header "contains a cell `owner`, `action` or `task`" — exact cell match (no warning) or substring match (`TABLE_ROW_TASK@7`). See Spec gaps.
- **Automation:** tests/unit/test_note_parser.py::test_table_header_partial_cell_match
- **Status:** Blocked – spec gap

## Area: Robustness, determinism and safety

### TC-PAR-058: Zero, one and many items: header-only notes, a note with no trailing newline, and a 5,000-item note
- **REQ:** REQ-1.5, REQ-2.3
- **Rule:** P-2, P-3
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** file `synthetic.md`:
  | Case | data | Expected |
  |---|---|---|
  | header only | `H` | items (), warnings () |
  | `Date:` only, no newline at EOF | `b"Date: 2026-09-01"` | title `""`, meeting_date 2026-09-01, attendees (), items (), warnings [`MISSING_ATTENDEES`, line None] |
  | one item, no newline at EOF | `H + b"- [ ] Sam to do it"` | items [(5, `Sam to do it`, False)] |
  | 5,000 items | `H + b"".join(f"- [ ] Sam to do task {i}\n".encode() for i in range(1, 5001))` | 5,000 items; first (5, `Sam to do task 1`, False); last (5004, `Sam to do task 5000`, False); warnings () |
- **Steps:**
  1. For each row call `parse_note("synthetic.md", data)`.
- **Expected:** each row returns a `ParsedNote` matching its Expected column; no exception.
- **Automation:** tests/unit/test_note_parser.py::test_zero_one_and_many_items
- **Status:** Ready

### TC-PAR-059: Parsing is deterministic: the same bytes give equal results on repeat calls and in any call order
- **REQ:** REQ-1.5, REQ-2.1
- **Rule:** P-1, P-3
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Fixtures `2026-09-30-q4-offsite.md`, `2026-10-02-finance-sync.md` and `untitled.md` exist.
- **Test data:** the three fixtures' bytes.
- **Steps:**
  1. Parse the three fixtures in order offsite, finance, untitled; store the results.
  2. Parse them again in order untitled, finance, offsite.
- **Expected:** for each file the two results are equal (`==`), including item order, line numbers and warning order (offsite: 7 items, [`TABLE_ROW_TASK@22`, `ACTION_LINE@24`]; finance: 4 items; untitled: `SkippedNote` reason `no header`).
- **Automation:** tests/unit/test_note_parser.py::test_parse_is_deterministic_and_order_independent
- **Status:** Ready

### TC-PAR-060: parse_note does no file I/O: it uses only the given bytes and file name
- **REQ:** REQ-1.1, REQ-2.1
- **Rule:** P-1
- **Type:** Safety
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** `builtins.open`, `pathlib.Path.read_bytes` and `pathlib.Path.read_text` are monkeypatched to raise `AssertionError` after the fixture bytes are read.
- **Test data:** bytes of `2026-09-02-standup.md`, passed with file name `not-on-disk.md`.
- **Steps:**
  1. Read the fixture bytes, then install the monkeypatches.
  2. Call `parse_note("not-on-disk.md", data)`.
- **Expected:** `ParsedNote` with file = `not-on-disk.md`; title = `Team standup`; meeting_date = 2026-09-02; attendees = (Rahul Mehta, Sam Okafor, Anita Desai); items = [(9, `Rahul to open the repo access request by tomorrow`, False), (10, `Sam to share the VPN guide`, False)]; the patched functions are never called.
- **Automation:** tests/unit/test_note_parser.py::test_parse_note_does_no_file_io
- **Status:** Ready

### TC-PAR-061: The fixture sweep leaves every fixture file byte-for-byte unchanged
- **REQ:** REQ-2.1
- **Rule:** P-1
- **Type:** Safety
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** `tests/fixtures/notes/` holds its 36 files.
- **Test data:** SHA-256 and size of all 36 files in `tests/fixtures/notes/` (including `2026-09-19-offsite-draft.txt`).
- **Steps:**
  1. Record SHA-256, size and mtime of every fixture file.
  2. Run the sweep of TC-PAR-007.
  3. Record them again.
- **Expected:** the file list (36 names), every SHA-256, size and mtime are identical before and after; no file was added to or removed from `tests/fixtures/notes/`.
- **Automation:** tests/unit/test_note_parser.py::test_fixture_sweep_leaves_fixtures_unchanged
- **Status:** Ready

## Spec gaps
- TC-PAR-010 / §11: requirements.md §11 says `scratch.md` → "skipped: not valid text", while spec P-1 fixes the reason as `binary content` (NUL check runs first). The cases use the spec string. Question for requirements.md: align the §11 wording to `binary content`.
- TC-PAR-027: Does a `### ` (or deeper) heading end the preamble, or only a line starting with exactly `## `? Question for requirements.md / spec P-2.
- TC-PAR-028: If the preamble contains two `Date:` lines (or two `Attendees:` / `# Meeting:` lines), which one wins — first, last, or is the note skipped?
- TC-PAR-035: A note whose first line is `---` but has no closing `---`: is it `invalid frontmatter`, `no header`, or parsed as a line header?
- TC-PAR-036: Frontmatter `date: 2026-02-30` makes `yaml.safe_load` raise `ValueError` (not `YAMLError`). Should the reason be `invalid frontmatter`, `unparseable meeting date: '2026-02-30'`, or should the error be left to ingest's REQ-2.5 handling?
- TC-PAR-037: An empty frontmatter block (`---` then `---`) loads as None. P-1 lists "missing meeting date" before "invalid frontmatter" but None is also "not a mapping". Which reason applies? (More generally: for frontmatter, is the YAML/mapping check applied before the date checks?)
- TC-PAR-053: An HTML comment opened with `<!--` and never closed: does it ignore the rest of the file (like an unclosed fence), or only the opening line?
- TC-PAR-057: P-4 "header row contains a cell `owner`, `action` or `task`": exact cell value (after strip, case-insensitive) or substring (`Owner(s)`, `Action item`, `Tasks`)?
- Not blocking (no case blocked): the `message` text of `MISSING_ATTENDEES`, `TABLE_ROW_TASK` and `ACTION_LINE` warnings is not fixed by the spec, so no case asserts it. Question: should the message text be specified so tests can assert it?
