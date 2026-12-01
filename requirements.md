# actiontrack — Requirements

Status: Draft for review · Notation: EARS ("WHEN/IF/WHILE … THE SYSTEM SHALL …") · Owner: team
Open questions: **None** (see §13)

## 1. Purpose
Meeting notes pile up as markdown files; action items get lost and follow-ups are written late or
not at all. `actiontrack` ingests notes, tracks action items, and prepares per-owner follow-up
emails as Gmail drafts for human review. It never sends email.

## 2. Scope
In scope: commands `ingest`, `list`, `done`, `assign`, `followup`; SQLite storage; Gmail draft
creation through the Gmail MCP connector via a Claude Code command.
Out of scope: sending email, editing note files, recursive folder scans, natural-language date
libraries, multi-user/concurrent access, a GUI, calendar integration.

## 3. Glossary
- **Note**: a `.md` file directly inside the ingested folder.
- **Meeting date**: date from the note header; the anchor for relative due dates.
- **Attendees**: full names listed in the note header.
- **Roster**: every attendee full name from every successfully parsed note in the DB plus the current batch.
- **Action item / item**: a tracked task with owner, task text, due date, status, sources.
- **Mention**: one occurrence of an item in one note line.
- **Owner status**: `resolved` (a single person), `ambiguous` (several candidates), `unassigned` (no owner).
- **Status**: stored `open` or `done`. **Overdue** is derived: open AND due date < today.
- **Today**: system date, or `--today YYYY-MM-DD` / `ACTIONTRACK_TODAY`.

## 4. Note format and parsing (REQ-1)
- REQ-1.1 THE SYSTEM SHALL accept a header made of `# Meeting: <title>`, `Date: <date>` and
  `Attendees: <comma-separated full names>` lines.
- REQ-1.2 THE SYSTEM SHALL also accept YAML frontmatter with `title`, `date` and `attendees` (list).
- REQ-1.3 THE SYSTEM SHALL accept LF and CRLF line endings and UTF-8 with or without BOM.
- REQ-1.4 THE SYSTEM SHALL parse meeting dates in the forms `2026-09-01`, `9 September 2026` and
  `Monday, 14 September 2026` (weekday optional, month full or 3-letter, case-insensitive).
- REQ-1.5 THE SYSTEM SHALL treat as an action item every line, in any section and at any
  indentation, matching a list marker `-`, `*` or `+` followed by `[ ]`, `[x]` or `[X]`.
  A nested checkbox is an independent item.
- REQ-1.6 `[x]`/`[X]` SHALL mean the mention is done; `[ ]` means open.
- REQ-1.7 THE SYSTEM SHALL ignore checkbox lines inside blockquotes (`>`), fenced code blocks
  (``` or ~~~) and HTML comments (`<!-- -->`, including multi-line).
- REQ-1.8 Markdown table rows and lines starting with `ACTION:` SHALL NOT be items; IF one looks
  like a task, THE SYSTEM SHALL emit a warning naming file and line.
- REQ-1.9 THE SYSTEM SHALL split item text as `<owner-phrase> to <task> [<due-phrase>]`, splitting
  at the first ` to `. A line of the form `@handle: <task>` has owner `@handle`.
- REQ-1.10 IF an item has no owner phrase (no ` to ` and no `@handle:`), THE SYSTEM SHALL store it
  as unassigned with the full text as task.

## 5. Malformed notes (REQ-2)
- REQ-2.1 THE SYSTEM SHALL skip, without crashing, any note that is empty, cannot be decoded as
  UTF-8 or contains NUL/binary content, has no header (neither REQ-1.1 nor REQ-1.2), or has a
  missing or unparseable meeting date.
- REQ-2.2 FOR each skipped note THE SYSTEM SHALL report the file name and reason in the ingest summary.
- REQ-2.3 IF a note has a valid date but no attendees, THE SYSTEM SHALL ingest it and emit a warning.
- REQ-2.4 THE SYSTEM SHALL ignore non-`.md` files and subfolders, and report their count.
- REQ-2.5 IF an unexpected error occurs while parsing one note, THE SYSTEM SHALL treat that note as
  skipped (reason = error message) and continue with the others.

## 6. Owner resolution (REQ-3)
- REQ-3.1 THE SYSTEM SHALL build the roster (two passes: all notes in the batch are read before any
  owner is resolved).
- REQ-3.2 THE SYSTEM SHALL resolve an owner phrase in this order:
  1. First name + initial (`Priya N.`) → the attendee, else roster person, with that first name and surname initial.
  2. `@handle` → attendee, else roster person, whose first name equals the handle (case-insensitive).
  3. Full name → that person.
  4. First name → the single attendee with that first name.
  5. First name, no attendee match → the single roster person with that first name.
  6. Several candidates at step 4 (or at step 5 when no attendee matched) → `ambiguous`, keeping the raw
     name and candidate list, with a warning.
  7. No candidates → owner kept as written, `resolved`, with warning "owner not in roster".
- REQ-3.3 Owner phrases `Everyone`, `Team`, `Someone`, `TBD` (case-insensitive) SHALL be `unassigned`.
- REQ-3.4 An owner phrase `A & B` (or `A and B`) SHALL produce one item per owner, each resolved separately.
- REQ-3.5 An owner phrase `A (with B)` SHALL resolve to A only; `(with B)` SHALL be kept at the start of the task text.
- REQ-3.6 Owners SHALL be stored and displayed by full name; different full names with the same
  first name are different people.

## 7. Due dates (REQ-4)
- REQ-4.1 THE SYSTEM SHALL look for a due phrase starting at the LAST occurrence of a marker word
  `by`, `on`, `due`, `before` or `from` whose remainder (ignoring a leading `—`/`-`/`,`) parses as a
  date under REQ-4.2–4.4. That phrase is removed from the task text.
- REQ-4.2 Relative forms, anchored on the meeting date M:
  - weekday (`Friday`, `Fri`, `Wed`, …) and `next <weekday>` → first such weekday strictly after M;
  - `tomorrow` → M+1; `EOD` → M; `EOD tomorrow` → M+1;
  - `end of next week` → Friday of the calendar week (Mon–Sun) after M's week;
  - `end of month` → last day of M's month; `end of <Month>` → last day of that month;
  - `mid-<Month>` → the 15th of that month.
- REQ-4.3 Absolute forms: `2026-10-09`; `10 Sep`, `15 October`, `Oct 3rd`, `Wed 16 Sep`,
  `Saturday 10 Oct` (weekday prefix optional, ordinal suffix optional).
- REQ-4.4 WHEN the year is omitted, THE SYSTEM SHALL use the first occurrence on or after M.
- REQ-4.5 IF no marker phrase parses, THE SYSTEM SHALL store due date = none and leave the text in
  the task. IF the last `by`/`due`/`before` phrase does not parse (e.g. `before cutover`,
  `before the next review`), THE SYSTEM SHALL also store it as `due_raw` and emit a warning.
- REQ-4.6 Text such as `for November` without a marker SHALL remain task text with no due date.
- REQ-4.7 Acceptance examples:

  | Meeting date | Phrase | Due |
  |---|---|---|
  | 2026-09-01 (Tue) | by Friday | 2026-09-04 |
  | 2026-09-03 (Thu) | by Monday | 2026-09-07 |
  | 2026-09-03 (Thu) | by end of next week | 2026-09-11 |
  | 2026-09-14 (Mon) | by Wed 16 Sep | 2026-09-16 |
  | 2026-09-18 (Fri) | by Mon | 2026-09-21 |
  | 2026-09-21 (Mon) | by EOD tomorrow | 2026-09-22 |
  | 2026-09-30 (Wed) | by Oct 3rd | 2026-10-03 |
  | 2026-09-30 (Wed) | by mid-October | 2026-10-15 |
  | 2026-09-30 (Wed) | results due 15 October | 2026-10-15 |
  | 2026-10-02 (Fri) | by 10% — proposal by 2026-10-09 | 2026-10-09 (task keeps "by 10% — proposal") |
  | 2026-10-05 (Mon) | by next Tuesday | 2026-10-06 |
  | 2026-10-08 (Thu) | by EOD | 2026-10-08 |
  | 2026-09-29 (Tue) | from 9 Oct | 2026-10-09 |
  | 2026-09-14 (Mon) | by end of month | 2026-09-30 |

## 8. Storage, deduplication and status (REQ-5)
- REQ-5.1 THE SYSTEM SHALL persist items in SQLite at the configured DB path, creating it on first use.
- REQ-5.2 Each item SHALL have a stable integer id that is never reused.
- REQ-5.3 Each item SHALL store: owner (full name, or raw name if ambiguous), owner status,
  candidates, task text, normalized key, due date, due_raw, status, and its mentions
  (file, line number, meeting title, meeting date, checked state).
- REQ-5.4 Normalized task = lowercase; due phrase removed; punctuation and dashes removed; words
  `a`, `an`, `the` removed; whitespace collapsed.
- REQ-5.5 Two mentions SHALL be the same item WHEN owner (full name; or raw name + candidate set
  for ambiguous; or "unassigned") AND normalized task are equal. Similar but unequal text
  (e.g. "share first wireframes" vs "share updated wireframes") SHALL stay separate items.
- REQ-5.6 WHEN a later mention (by meeting date, then file name) has a due date, THE SYSTEM SHALL
  set the item's due date to it.
- REQ-5.7 WHEN any mention is checked, THE SYSTEM SHALL set the item to done.
- REQ-5.8 Done is sticky: a later unchecked mention or re-ingest SHALL NOT reopen a done item,
  including items closed with `done`.
- REQ-5.9 Re-ingesting the same unchanged files SHALL NOT create items or mentions (a mention is
  identified by file name + line number + line text).
- REQ-5.10 THE SYSTEM SHALL print an ingest summary: notes parsed, skipped (with reasons), ignored
  files; items new, updated, duplicate mentions; and all warnings with file:line.
- REQ-5.11 Exit code 0 IF at least one note was parsed; 1 IF the folder is missing or no note parsed.

## 9. Commands
### 9.1 `actiontrack ingest <folder>` (REQ-6)
- REQ-6.1 THE SYSTEM SHALL parse every top-level `*.md` in `<folder>` in file-name order, applying REQ-1 to REQ-5.

### 9.2 `actiontrack list` (REQ-7)
- REQ-7.1 With no filters THE SYSTEM SHALL show all items sorted by due date ascending, items
  without a due date last, then by id.
- REQ-7.2 Table columns: ID, Owner, Task, Due, Status (`open`/`done`/`overdue`), Source (first
  mention file). Ambiguous owners display as `<raw> (ambiguous)`; unassigned as `(unassigned)`.
  Overdue rows are highlighted.
- REQ-7.3 `--json` SHALL output the same rows as a JSON array (including candidates and all mentions).
- REQ-7.4 `--owner <name>` matches case-insensitively by full name, or by first name if exactly one
  roster person has it; IF the first name matches several people, THE SYSTEM SHALL exit 1 listing
  them. `--owner unassigned` selects unassigned items.
- REQ-7.5 `--status open|done|overdue`: `open` = all open items including overdue;
  `overdue` = open and due < today; `done` = done items.
- REQ-7.6 `--due-before YYYY-MM-DD` selects items with a due date strictly before that date; items
  without a due date are excluded.
- REQ-7.7 Filters combine with AND. Invalid values (status, date) SHALL exit non-zero with a message.

### 9.3 `actiontrack done <id>` (REQ-8)
- REQ-8.1 THE SYSTEM SHALL set the item to done and confirm.
- REQ-8.2 IF the id does not exist, exit 1 with a message. IF already done, print a no-op message, exit 0.

### 9.4 `actiontrack assign <id> <owner>` (REQ-9)
- REQ-9.1 THE SYSTEM SHALL set the owner, matched as in REQ-7.4 against the roster, with owner
  status `resolved`. Unknown or ambiguous owner argument → exit 1.
- REQ-9.2 IF the reassigned item now has the same key as an existing item, THE SYSTEM SHALL merge
  them: keep the lower id, combine mentions, status done if either was done, due date per REQ-5.6.
- REQ-9.3 Unknown id → exit 1.

### 9.5 `actiontrack followup <owner>` (REQ-10)
- REQ-10.1 Owner matching as in REQ-7.4 (`unassigned` not allowed).
- REQ-10.2 THE SYSTEM SHALL select that owner's open items (overdue and not overdue), excluding
  ambiguous items, and list separately in the CLI output any ambiguous items where the owner is a
  candidate ("needs owner confirmation — use `assign`").
- REQ-10.3 IF no items are selected, THE SYSTEM SHALL write no draft, print a message, exit 0.
- REQ-10.4 Recipient = the owner's email from `people.yaml`; IF missing (or no people.yaml), `to` is
  empty and a warning is printed.
- REQ-10.5 Subject: `Follow-up: your open action items (N overdue)`; when N = 0:
  `Follow-up: your open action items`.
- REQ-10.6 Body (plain text): `Hi <first name>,`; an intro line; an **Overdue** section, then an
  **Open** section (each sorted by due date, no-due last; a section is omitted when empty); each line
  `- <task> — due <YYYY-MM-DD | no due date> (from "<meeting title>", <meeting date of first mention>)`;
  closing line asking to reply with updates; sign-off `Thanks,` + `sender.name` from people.yaml
  (omitted if not configured).
- REQ-10.7 THE SYSTEM SHALL print the draft preview and write
  `.actiontrack/drafts/<owner-slug>.json` = `{to, subject, body, item_ids}`, overwriting any
  previous draft for that owner. `<owner-slug>` = lowercase full name with spaces as hyphens.
- REQ-10.8 THE CLI SHALL NOT send email or call any network service.
- REQ-10.9 The Claude Code command `/followup <owner>` SHALL run the CLI, then create a Gmail draft
  from the JSON via the Gmail MCP `create_draft` tool, and report the draft. It SHALL NEVER send.

### 9.6 Configuration (REQ-11)
- REQ-11.1 `people.yaml` schema:
  `sender: {name: str}` and `people: [{name: <full name>, email: <address>}]`.
- REQ-11.2 Paths and overrides as in CLAUDE.md: `--db`/`ACTIONTRACK_DB`, `--people`,
  `--today`/`ACTIONTRACK_TODAY`; defaults under `./.actiontrack/`.

## 10. Non-functional (REQ-12)
- REQ-12.1 Ingesting the 36 sample files SHALL finish in under 2 seconds on a normal laptop.
- REQ-12.2 Works on Windows, macOS and Linux; console output is UTF-8 safe.
- REQ-12.3 All behaviour is deterministic given the input files and `--today`.
- REQ-12.4 Test suite covers every REQ id; the sample notes are the integration fixture.

## 11. Fixture edge-case matrix (`tests/fixtures/notes/`)
| File | Case | Expected |
|---|---|---|
| 2026-09-09-notes-final-v2.md | empty | skipped: empty file |
| scratch.md | binary/NUL bytes | skipped: not valid text |
| untitled.md | no header/date | skipped: no header |
| 2026-10-03-sales-pipeline.md | `Date: sometime last week` | skipped: unparseable date |
| 2026-09-19-offsite-draft.txt | not .md | ignored |
| 2026-09-23-standup.md | no attendees | ingested + warning; "Sam" → Sam Okafor (roster); "Rahul" → ambiguous (Mehta/Verma) |
| 2026-09-09-qa-standup.md | `9 September 2026` date | parsed |
| 2026-09-14-onboarding-flow-design.md | `Monday, 14 September 2026` | parsed |
| 2026-09-16-standup.md, 2026-09-30-standup.md | YAML frontmatter | parsed |
| 2026-10-02-finance-sync.md | CRLF, `[X]`, `*`/`+` bullets, "by 10% — proposal by …" | parsed; see REQ-4.7 |
| 2026-09-01 / 09-08 / 09-15 quote-portal | "send (the) revised quote to Acme", `Priya N.`, em-dash, later `[x]` | one item, Priya Nair, done |
| 2026-09-01 / 09-15 / 09-22 quote-portal | "Sam to confirm cloud budget with finance" no due → "by Friday" → `[x]` | one item, due set by later mention, done |
| 2026-09-15 / 09-22 quote-portal | "Anita to share updated wireframes by Thursday" | one item, due = 2026-09-24 (latest) |
| 2026-09-01 vs 09-15 | "share first wireframes" vs "share updated wireframes" | two items (REQ-5.5) |
| 2026-09-17-billing-migration-sync.md | "Priya to sign off…" with both Priyas | ambiguous |
| 2026-09-29-billing-cutover-planning.md | `Priya S.` / `Priya N.` | Priya Shah / Priya Nair |
| 2026-09-30-q4-offsite.md | items outside Action items, nested, `*`/`+`, both Priyas & Rahuls, `Everyone`, table row, `ACTION:` line | items parsed; "Priya…"/"Rahul…" ambiguous; Everyone unassigned; table & ACTION → warnings |
| 2026-10-07-standup.md | "Rahul to review…" with both Rahuls | ambiguous |
| 2026-09-18-design-review.md | `@anita:`, `Anita & Rahul`, `Lena (with Priya)`, `Everyone`, `TBD`, "before the next review" | Anita Desai; split into Anita Desai + Rahul Mehta; Lena Fischer; unassigned ×2; due_raw warning |
| 2026-09-10-acme-renewal-prep.md | "Someone to update the CRM notes" | unassigned |
| 2026-10-01-quote-portal-weekly.md | "Team to decide on the launch date" | unassigned |
| 2026-09-21-incident-review.md | blockquoted checkbox | ignored; only Action-items "Karan to refund…" counted |
| 2026-10-09-security-review.md | checkbox in code fence and HTML comment | both ignored |
| 2026-09-29 / 10-08 billing | "Karan to freeze invoice edits from 9 Oct" | one item, due 2026-10-09 |
| 2026-10-14-acme-renewal-wrapup.md | "…for November" | no due date |
All other fixture files are normal notes and must parse without warnings except unparseable `by`/`before` phrases.

## 12. Decision log (user-confirmed, 2026-12-01; D20–D23 confirmed 2026-12-01)
| # | Decision | REQ |
|---|---|---|
| D1 | Python 3.11+, Typer, PyYAML, rich, stdlib sqlite3, own date parser | CLAUDE.md, 12 |
| D2 | CLI writes draft JSON; Claude Code `/followup` creates Gmail draft via MCP; never send | 10.7–10.9 |
| D3 | SQLite storage, project-local `.actiontrack/` | 5.1, 11.2 |
| D4 | Any checkbox anywhere; table/ACTION lines are warnings only | 1.5, 1.8 |
| D5 | Ambiguous first names flagged with candidates | 3.2 |
| D6 | Everyone/Team/Someone/TBD unassigned; `&` split; `(with X)` → first owner | 3.3–3.5 |
| D7 | Dedup = owner + normalized text, no fuzzy matching | 5.4, 5.5 |
| D8 | Weekdays = next strictly after meeting date; `next X` = `X` | 4.2 |
| D9 | Bad/missing date → skip; missing attendees → ingest + warning | 2.1, 2.3 |
| D10 | Done is sticky; latest mention's due date wins; idempotent re-ingest | 5.6–5.9 |
| D11 | Emails from people.yaml; missing → empty To + warning | 10.4, 11.1 |
| D12 | Owner arg = full name or unique first name | 7.4 |
| D13 | Integer ids; `--today` / `ACTIONTRACK_TODAY` | 5.2, 3 |
| D14 | EARS notation | this doc |
| D15 | Extra command `assign <id> <owner>` | 9 |
| D16 | `list` shows all by default, table + `--json` | 7.1–7.3 |
| D17 | Grouped plain-text email (Overdue, Open) | 10.5, 10.6 |
| D18 | Due markers by/on/due/before/from; year = first occurrence on/after meeting | 4.1, 4.4 |
| D19 | Top-level `.md` only; exit 0 if ≥1 parsed else 1 | 2.4, 5.11 |
| D20 | `--owner`/owner argument matching nobody → error, exit 1 (same as `assign`/`followup`) | 7.4 |
| D21 | `--owner <name>` never selects ambiguous items, even when the name is a candidate | 7.4, 10.2 |
| D22 | Draft JSON keys are exactly `to, subject, body, item_ids` (no `owner` key) | 10.7 |
| D23 | Drafts always go to `<cwd>/.actiontrack/drafts/`, independent of `--db`/`ACTIONTRACK_DB` | 10.7, 11.2 |

## 13. Open questions
None.
