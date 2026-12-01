# Test cases — cli

Module: `cli` (cli.py + config.py) · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated
Implements: REQ-6, REQ-7, REQ-8, REQ-9, REQ-10, REQ-11.1–11.2, REQ-12.2, REQ-12.3

## Conventions (apply to every case)
- `AT` = `actiontrack --db <tmp>/at.db --today 2026-10-15` run through `typer.testing.CliRunner` with stdout and
  stderr captured separately (`mix_stderr=False` / Click ≥ 8.2 default). Global options always come before the command.
- `FIX` = `tests/fixtures/notes` (read-only; never modified).
- `DB_F` = a fresh `<tmp>/at.db` after `AT ingest FIX` (exit 0).
- `PEOPLE_P` = `<tmp>/people.yaml` with content:
  ```
  sender:
    name: QA Sender
  people:
    - name: Priya Nair
      email: priya.nair@example.com
  ```
- "id of X" = the `id` of the row in `AT list --json` whose `task` equals X (and `owner` where stated).
- Table assertions set env `COLUMNS=200` so rich does not wrap cells.
- Unit cases call `config.load_settings(db, people, today, env, cwd, clock)` / `config.load_people(path)` directly.

## Coverage map
| Item | Covered by |
|---|---|
| REQ-6.1 | TC-CLI-001, TC-CLI-002, TC-CLI-008 |
| REQ-7.1 | TC-CLI-014, TC-CLI-028 |
| REQ-7.2 | TC-CLI-017, TC-CLI-018 |
| REQ-7.3 | TC-CLI-015, TC-CLI-016, TC-CLI-071 |
| REQ-7.4 | TC-CLI-019, TC-CLI-020, TC-CLI-021, TC-CLI-022, TC-CLI-023, TC-CLI-024 |
| REQ-7.5 | TC-CLI-025, TC-CLI-026, TC-CLI-027, TC-CLI-028 |
| REQ-7.6 | TC-CLI-029, TC-CLI-030 |
| REQ-7.7 | TC-CLI-030, TC-CLI-031, TC-CLI-032 |
| REQ-8.1 | TC-CLI-001, TC-CLI-035 |
| REQ-8.2 | TC-CLI-036, TC-CLI-037, TC-CLI-038, TC-CLI-039 |
| REQ-9.1 | TC-CLI-001, TC-CLI-040, TC-CLI-042, TC-CLI-043, TC-CLI-044, TC-CLI-045 |
| REQ-9.2 | TC-CLI-041 |
| REQ-9.3 | TC-CLI-046, TC-CLI-047 |
| REQ-10.1 | TC-CLI-055, TC-CLI-056 |
| REQ-10.2 | TC-CLI-001, TC-CLI-050 |
| REQ-10.3 | TC-CLI-051 |
| REQ-10.4 | TC-CLI-053, TC-CLI-054, TC-CLI-061 |
| REQ-10.5 | TC-CLI-048, TC-CLI-052 |
| REQ-10.6 | TC-CLI-048, TC-CLI-052 |
| REQ-10.7 | TC-CLI-049, TC-CLI-057, TC-CLI-058, TC-CLI-063 |
| REQ-10.8 | TC-CLI-075 |
| REQ-10.9 | TC-CLI-059 |
| REQ-11.1 | TC-CLI-077, TC-CLI-078, TC-CLI-079, TC-CLI-080, TC-CLI-081, TC-CLI-082, TC-CLI-061, TC-CLI-062 |
| REQ-11.2 | TC-CLI-064 … TC-CLI-076 range: TC-CLI-064, TC-CLI-065, TC-CLI-066, TC-CLI-067, TC-CLI-068, TC-CLI-069, TC-CLI-070 (see Area: Configuration) |
| REQ-12.2 | TC-CLI-072, TC-CLI-073 |
| REQ-12.3 | TC-CLI-003, TC-CLI-086, TC-CLI-087 |
| Rule C-1 (command surface, global options before command) | TC-CLI-033, TC-CLI-034, TC-CLI-073, TC-CLI-074 |
| Rule C-2 (settings precedence, invalid today → exit 2) | TC-CLI-064 … TC-CLI-070, TC-CLI-083 … TC-CLI-085 |
| Rule C-3 (people.yaml; only followup loads it) | TC-CLI-060, TC-CLI-061, TC-CLI-062, TC-CLI-077 … TC-CLI-082 |
| Rule C-4 (per-command messages and exit codes) | TC-CLI-001, TC-CLI-002, TC-CLI-035, TC-CLI-036, TC-CLI-040, TC-CLI-041, TC-CLI-048, TC-CLI-051, TC-CLI-074 (store closed) |
| Rule C-5 (error mapping, exit 1 / exit 2, debug traceback) | TC-CLI-009, TC-CLI-031, TC-CLI-032, TC-CLI-038, TC-CLI-039, TC-CLI-066 … TC-CLI-089 (Area: Errors) |
| Rule C-6 (UTF-8 console) | TC-CLI-072 |
| Rule C-7 (determinism, no clock outside Settings) | TC-CLI-086, TC-CLI-087, TC-CLI-085 |
| §11 rows (skips, ignored .txt) surfaced by the CLI summary | TC-CLI-002 |
| §11 rows: ambiguous Priya 09-17, unassigned Someone/Team/Everyone/TBD | TC-CLI-016, TC-CLI-023 |
| §11 row: 2026-09-29 / 10-08 "freeze invoice edits from 9 Oct" | TC-CLI-029 |
| CLAUDE.md safety: never send email, no network, fixtures read-only | TC-CLI-075, TC-CLI-076, TC-CLI-059 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 6 | | P1 | 44 |
| Positive | 30 | | P2 | 36 |
| Negative | 30 | | P3 | 9 |
| Boundary | 4 | | | |
| Edge | 6 | | | |
| State | 3 | | | |
| Idempotency | 3 | | | |
| Safety | 7 | | | |
| **Total** | **89** | | | |

## Area: End-to-end user journeys (real command line on fixtures)

### TC-CLI-001: Full journey ingest → list → done → list --status done → assign → followup on the fixtures
- **REQ:** REQ-6.1, REQ-7.3, REQ-7.5, REQ-8.1, REQ-9.1, REQ-10.2, REQ-10.5, REQ-10.6, REQ-10.7
- **Rule:** C-1, C-4
- **Type:** Flow
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`; `PEOPLE_P` written.
- **Test data:** today 2026-10-15; folder `FIX`; R = "share the Q4 roadmap draft" (2026-09-30-standup.md:11, Priya Nair, due 2026-10-02); S = "sign off the cutover checklist" (2026-09-17-billing-migration-sync.md:9, ambiguous Priya)
- **Steps:**
  1. `AT ingest tests/fixtures/notes`.
  2. `AT list --json`; read id R and id S.
  3. `AT done <R>`.
  4. `AT list --status done --json`.
  5. `AT assign <S> "Priya Nair"`.
  6. `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup "Priya Nair"`.
  7. Read `<tmp>/drafts/priya-nair.json`.
- **Expected:**
  step 1 exit 0; step 2 exit 0, row R has owner `Priya Nair`, status `overdue`, due `2026-10-02`; row S has owner `Priya (ambiguous)`, status `overdue`, due `2026-09-21`.
  step 3 exit 0, stdout `Marked #<R> as done: share the Q4 roadmap draft`.
  step 4 exit 0, contains a row with id R and status `done`.
  step 5 exit 0, stdout `Assigned #<S> to Priya Nair` (no "merged" suffix).
  step 6 exit 0; stdout contains `Subject: Follow-up: your open action items (3 overdue)`; Overdue lines in this order:
  `- sign off the cutover checklist — due 2026-09-21 (from "Billing migration sync", 2026-09-17)`,
  `- prepare the renewal one-pager — due 2026-10-02 (from "Acme renewal check-in", 2026-09-28)`,
  `- write the beta test checklist — due 2026-10-08 (from "Quote portal weekly", 2026-10-06)`;
  Open line `- collect beta feedback from Acme — due 2026-10-20 (from "Quote portal weekly", 2026-10-13)`; no line contains "share the Q4 roadmap draft";
  stdout contains a line starting `Draft written to`; the needs-confirmation section lists "own the hiring plan for the two QA roles" and "circulate the go/no-go summary" but not "sign off the cutover checklist".
  step 7: `item_ids` = [S, id of "prepare the renewal one-pager", id of "write the beta test checklist", id of "collect beta feedback from Acme"].
- **Automation:** tests/cli/test_cli.py::test_full_user_journey_on_fixtures
- **Status:** Ready

### TC-CLI-002: Ingest of the fixtures prints the summary with counts and fixed skip reasons
- **REQ:** REQ-6.1, REQ-5.10, REQ-5.11, REQ-2.2, REQ-2.4
- **Rule:** C-4
- **Type:** Flow
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`.
- **Test data:** folder `FIX` (35 `.md` + 1 `.txt`)
- **Steps:**
  1. `AT ingest tests/fixtures/notes`.
- **Expected:** exit 0. First stdout line starts `Ingested 31 notes from ` and ends `(4 skipped, 1 ignored)`. Second line starts `Items: `.
  A `Skipped:` block contains exactly these lines (sorted by file):
  `  2026-09-09-notes-final-v2.md — empty file`, `  2026-10-03-sales-pipeline.md — unparseable meeting date: 'sometime last week'`,
  `  scratch.md — binary content`, `  untitled.md — no header`.
  A `Warnings (n):` block contains a line `  2026-09-17-billing-migration-sync.md:9  ambiguous-owner  'Priya' could be Priya Nair, Priya Shah`.
  `2026-09-19-offsite-draft.txt` does not appear in Skipped.
- **Automation:** tests/cli/test_cli.py::test_ingest_fixtures_prints_summary_with_skip_reasons
- **Status:** Ready

### TC-CLI-003: Re-ingesting the same folder adds nothing and leaves list output unchanged
- **REQ:** REQ-6.1, REQ-5.9, REQ-12.3
- **Rule:** C-4
- **Type:** Idempotency
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; first ingest stdout line 2 recorded as `Items: <n> new, <u> updated, <d> duplicate mentions, 0 already ingested`.
- **Test data:** folder `FIX`
- **Steps:**
  1. `AT list --json` → J1.
  2. `AT ingest tests/fixtures/notes` again.
  3. `AT list --json` → J2.
- **Expected:** step 2 exit 0; stdout line 2 = `Items: 0 new, 0 updated, 0 duplicate mentions, <n+d> already ingested`. J2 == J1 byte-for-byte.
- **Automation:** tests/cli/test_cli.py::test_reingest_same_folder_is_idempotent
- **Status:** Ready

### TC-CLI-004: An item closed with `done` stays done after re-ingest (sticky done)
- **REQ:** REQ-8.1, REQ-5.8, REQ-6.1
- **Rule:** C-4
- **Type:** State
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** item "collect beta feedback from Acme" (Priya Nair, open in 2026-10-13-quote-portal-weekly.md:11 `- [ ]`)
- **Steps:**
  1. `AT done <id of "collect beta feedback from Acme">`.
  2. `AT ingest tests/fixtures/notes`.
  3. `AT list --status done --json`.
- **Expected:** step 1 exit 0 `Marked #<id> as done: collect beta feedback from Acme`; step 2 exit 0; step 3 contains the id with status `done`.
- **Automation:** tests/cli/test_cli.py::test_done_item_stays_done_after_reingest
- **Status:** Ready

### TC-CLI-005: Switching `--db` between two databases keeps their data isolated
- **REQ:** REQ-11.2, REQ-7.3, REQ-8.2
- **Rule:** C-2
- **Type:** Flow
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `<tmp>/a.db` = `DB_F` (ingested with `--db <tmp>/a.db`); `<tmp>/b.db` does not exist.
- **Test data:** today 2026-10-15
- **Steps:**
  1. `actiontrack --db <tmp>/b.db --today 2026-10-15 list --json`.
  2. `actiontrack --db <tmp>/b.db --today 2026-10-15 list`.
  3. `actiontrack --db <tmp>/b.db --today 2026-10-15 done <id of "reconcile September ledger" in a.db>`.
  4. `actiontrack --db <tmp>/a.db --today 2026-10-15 list --json`.
- **Expected:** step 1 exit 0, stdout parses to `[]`; `<tmp>/b.db` now exists. step 2 exit 0, stdout `No items match.`. step 3 exit 1, stderr starts `Error: `. step 4 exit 0, same JSON as before step 1 (item still open).
- **Automation:** tests/cli/test_cli.py::test_switching_db_isolates_data
- **Status:** Ready

### TC-CLI-006: Default paths journey — no `--db`, no env var: DB and drafts land under `./.actiontrack/`
- **REQ:** REQ-11.2, REQ-10.7
- **Rule:** C-2
- **Type:** Flow
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** cwd = empty `<tmp>/work` (monkeypatch.chdir); `ACTIONTRACK_DB` unset; `<tmp>/work/people.yaml` = `PEOPLE_P` content.
- **Test data:** absolute path of `FIX`
- **Steps:**
  1. `actiontrack --today 2026-10-15 ingest <abs FIX>`.
  2. `actiontrack --today 2026-10-15 followup "Priya Nair"`.
- **Expected:** both exit 0; `<tmp>/work/.actiontrack/actiontrack.db` exists; `<tmp>/work/.actiontrack/drafts/priya-nair.json` exists with `to` = `priya.nair@example.com` (people.yaml read from cwd default).
- **Automation:** tests/cli/test_cli.py::test_default_paths_under_cwd_actiontrack
- **Status:** Ready

### TC-CLI-007: Fixture notes are untouched after the full journey
- **REQ:** REQ-6.1, REQ-12.3
- **Rule:** C-7
- **Type:** Safety
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** SHA-256 of every file in `FIX` recorded before the test.
- **Test data:** journey of TC-CLI-001
- **Steps:**
  1. Run all steps of TC-CLI-001.
  2. Recompute SHA-256 of every file in `FIX` and list the folder.
- **Expected:** same 36 file names, all hashes identical; no new files or folders inside `FIX` (DB and drafts only under `<tmp>`).
- **Automation:** tests/cli/test_cli.py::test_fixtures_unchanged_after_journey
- **Status:** Ready

## Area: ingest command

### TC-CLI-008: Ingest of a folder with only bad notes exits 1 after printing the summary
- **REQ:** REQ-6.1, REQ-5.11
- **Rule:** C-4
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `<tmp>/bad/` contains `empty.md` (0 bytes) and `notes.txt` ("hello").
- **Test data:** folder `<tmp>/bad`
- **Steps:**
  1. `AT ingest <tmp>/bad`.
- **Expected:** exit 1; stdout first line starts `Ingested 0 notes from ` and ends `(1 skipped, 1 ignored)`; Skipped block has `  empty.md — empty file`.
- **Automation:** tests/cli/test_cli.py::test_ingest_only_bad_notes_exits_1
- **Status:** Ready

### TC-CLI-009: Ingest of a missing folder → `Error:` on stderr, exit 1
- **REQ:** REQ-6.1, REQ-5.11
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `<tmp>/nope` does not exist.
- **Test data:** folder `<tmp>/nope`
- **Steps:**
  1. `AT ingest <tmp>/nope`.
- **Expected:** exit 1; stderr starts `Error: ` (FolderNotFound); no traceback in stderr.
- **Automation:** tests/cli/test_cli.py::test_ingest_missing_folder_exits_1
- **Status:** Ready

### TC-CLI-010: Ingest of a path that is a file, not a folder → exit 1
- **REQ:** REQ-6.1, REQ-5.11
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** None.
- **Test data:** path `tests/fixtures/notes/2026-09-01-quote-portal-kickoff.md`
- **Steps:**
  1. `AT ingest tests/fixtures/notes/2026-09-01-quote-portal-kickoff.md`.
- **Expected:** exit 1; stderr starts `Error: `.
- **Automation:** tests/cli/test_cli.py::test_ingest_file_path_exits_1
- **Status:** Ready

### TC-CLI-011: Ingest without the folder argument is a usage error → exit 2
- **REQ:** REQ-6.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** None.
- **Test data:** no argument
- **Steps:**
  1. `AT ingest`.
- **Expected:** exit 2 (Click missing-argument usage error); `<tmp>/at.db` contents unchanged.
- **Automation:** tests/cli/test_cli.py::test_ingest_without_folder_is_usage_error
- **Status:** Ready

### TC-CLI-012: Ingest warnings include unparsed due phrases and not-in-roster/attendee warnings with file:line
- **REQ:** REQ-6.1, REQ-5.10
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`.
- **Test data:** 2026-09-18-design-review.md:14 `- [ ] Everyone to review the prototype before the next review`
- **Steps:**
  1. `AT ingest tests/fixtures/notes`.
- **Expected:** exit 0; Warnings block contains a line starting `  2026-09-18-design-review.md:14  ` that contains `could not read due date 'before the next review'`.
- **Automation:** tests/cli/test_cli.py::test_ingest_summary_lists_due_warnings_with_file_line
- **Status:** Ready

### TC-CLI-013: Ingest via `python -m actiontrack` matches the console-script result
- **REQ:** REQ-6.1, REQ-12.2
- **Rule:** C-1
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** Package installed (`pip install -e .`).
- **Test data:** subprocess `[sys.executable, "-m", "actiontrack", "--db", "<tmp>/m.db", "--today", "2026-10-15", "ingest", "tests/fixtures/notes"]`
- **Steps:**
  1. Run the subprocess from the project root.
- **Expected:** return code 0; stdout (decoded UTF-8) first line starts `Ingested 31 notes from ` and ends `(4 skipped, 1 ignored)`.
- **Automation:** tests/cli/test_cli.py::test_python_m_actiontrack_ingest
- **Status:** Ready

## Area: list command

### TC-CLI-014: `list --json` with no filters is sorted by due ascending, no-due last, ties by id
- **REQ:** REQ-7.1, REQ-7.3
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** today 2026-10-15
- **Steps:**
  1. `AT list --json`.
- **Expected:** exit 0; rows ordered by key `(due is null, due, id)`; every row with `due` null comes after every dated row; among rows with equal due, ids ascend. Rows "prepare the renewal one-pager" and "share the Q4 roadmap draft" (both due 2026-10-02) appear in that order.
- **Automation:** tests/cli/test_cli.py::test_list_json_sorted_by_due_then_id
- **Status:** Ready

### TC-CLI-015: `list --json` row for a resolved item has the exact fields and values
- **REQ:** REQ-7.3
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** 2026-10-12-billing-post-cutover.md:11 `- [ ] Karan to reconcile September ledger by 15 Oct`
- **Steps:**
  1. `AT list --json`; take the row with task "reconcile September ledger".
- **Expected:** keys exactly `id, owner, owner_status, candidates, task, due, due_raw, status, source, mentions`; `owner`="Karan Joshi", `owner_status`="resolved", `candidates`=[], `due`="2026-10-15", `due_raw`=null, `status`="open", `source`="2026-10-12-billing-post-cutover.md", `mentions`=[{"file":"2026-10-12-billing-post-cutover.md","line":11,"meeting_title":"Billing migration post-cutover","meeting_date":"2026-10-12","checked":false}].
- **Automation:** tests/cli/test_cli.py::test_list_json_row_fields_for_resolved_item
- **Status:** Ready

### TC-CLI-016: `list --json` row for an ambiguous item shows display owner and candidates
- **REQ:** REQ-7.2, REQ-7.3
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** §11 row 2026-09-17-billing-migration-sync.md:9 `- [ ] Priya to sign off the cutover checklist by Monday`
- **Steps:**
  1. `AT list --json`; take the row with task "sign off the cutover checklist".
- **Expected:** `owner`="Priya (ambiguous)", `owner_status`="ambiguous", `candidates`=["Priya Nair","Priya Shah"], `due`="2026-09-21", `status`="overdue", `source`="2026-09-17-billing-migration-sync.md".
- **Automation:** tests/cli/test_cli.py::test_list_json_ambiguous_row
- **Status:** Ready

### TC-CLI-017: `list` table has the six columns and display owners for ambiguous/unassigned
- **REQ:** REQ-7.2
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`; env `COLUMNS=200`.
- **Test data:** today 2026-10-15
- **Steps:**
  1. `AT list`.
- **Expected:** exit 0; header row contains `ID`, `Owner`, `Task`, `Due`, `Status`, `Source` in that order; output contains `Priya (ambiguous)` and `(unassigned)`; the "refund affected customers" row shows `—` in Due; the "verify invoice totals for the first 50 invoices" row shows `overdue`.
- **Automation:** tests/cli/test_cli.py::test_list_table_columns_and_display_owners
- **Status:** Ready

### TC-CLI-018: `list` with no matching rows prints `No items match.` (table) and `[]` (JSON)
- **REQ:** REQ-7.2, REQ-7.3
- **Rule:** C-4
- **Type:** Edge
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--due-before 2026-01-01` (no item is due before it)
- **Steps:**
  1. `AT list --due-before 2026-01-01`.
  2. `AT list --due-before 2026-01-01 --json`.
- **Expected:** step 1 exit 0, stdout `No items match.`; step 2 exit 0, stdout parses to `[]`.
- **Automation:** tests/cli/test_cli.py::test_list_empty_result_messages
- **Status:** Ready

### TC-CLI-019: `--owner` full name matches case-insensitively
- **REQ:** REQ-7.4
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner "karan joshi"` vs `--owner "Karan Joshi"`
- **Steps:**
  1. `AT list --owner "karan joshi" --json`.
  2. `AT list --owner "Karan Joshi" --json`.
- **Expected:** both exit 0; outputs identical; every row has `owner`="Karan Joshi", `owner_status`="resolved"; 12 rows.
- **Automation:** tests/cli/test_cli.py::test_list_owner_full_name_case_insensitive
- **Status:** Ready

### TC-CLI-020: `--owner` unique first name selects that person
- **REQ:** REQ-7.4
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F` (only one Karan in the roster: Karan Joshi).
- **Test data:** `--owner Karan`
- **Steps:**
  1. `AT list --owner Karan --json`.
- **Expected:** exit 0; output identical to `AT list --owner "Karan Joshi" --json`.
- **Automation:** tests/cli/test_cli.py::test_list_owner_unique_first_name
- **Status:** Ready

### TC-CLI-021: `--owner` ambiguous first name → exit 1 listing the candidates
- **REQ:** REQ-7.4
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner Priya`
- **Steps:**
  1. `AT list --owner Priya`.
- **Expected:** exit 1; stderr starts `Error: ` and contains `Priya Nair` and `Priya Shah`; stdout has no table rows.
- **Automation:** tests/cli/test_cli.py::test_list_owner_ambiguous_first_name_exits_1
- **Status:** Ready

### TC-CLI-022: `--owner` that matches nobody → exit 1 `No owner matches`
- **REQ:** REQ-7.4
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner Zed`
- **Steps:**
  1. `AT list --owner Zed`.
- **Expected:** exit 1; stderr = `Error: No owner matches 'Zed'`.
- **Automation:** tests/cli/test_cli.py::test_list_owner_unknown_exits_1
- **Status:** Ready

### TC-CLI-023: `--owner unassigned` lists exactly the five unassigned fixture items
- **REQ:** REQ-7.4, REQ-7.1
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** §11 rows Someone (09-10), Everyone/TBD (09-18), Everyone (09-30 offsite), Team (10-01)
- **Steps:**
  1. `AT list --owner unassigned --json`.
- **Expected:** exit 0; 5 rows, all `owner`="(unassigned)", `owner_status`="unassigned"; tasks in order:
  "submit their Q4 goals" (due 2026-10-07, status overdue), "update the CRM notes", "review the prototype before the next review" (due null, due_raw "before the next review"), "write the design-system changelog", "decide on the launch date".
- **Automation:** tests/cli/test_cli.py::test_list_owner_unassigned
- **Status:** Ready

### TC-CLI-024: `--owner <name>` excludes ambiguous items where the name is only a candidate
- **REQ:** REQ-7.4
- **Rule:** C-4
- **Type:** Edge
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner "Priya Nair"`; ambiguous items "sign off the cutover checklist", "own the hiring plan for the two QA roles", "circulate the go/no-go summary"
- **Steps:**
  1. `AT list --owner "Priya Nair" --json`.
- **Expected:** exit 0; no row has `owner_status`="ambiguous"; none of the three ambiguous tasks appear; rows include "prepare the renewal one-pager" and "collect beta feedback from Acme".
- **Automation:** tests/cli/test_cli.py::test_list_owner_excludes_ambiguous_candidates
- **Status:** Ready

### TC-CLI-025: `--status open` includes overdue items and excludes done items
- **REQ:** REQ-7.5
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "verify invoice totals for the first 50 invoices" (Priya Shah, due 2026-10-14, open); "export last quarter invoices" (Karan Joshi, done)
- **Steps:**
  1. `AT list --status open --json`.
- **Expected:** exit 0; every row has status `open` or `overdue`; contains "verify invoice totals for the first 50 invoices" with status `overdue`; does not contain "export last quarter invoices".
- **Automation:** tests/cli/test_cli.py::test_list_status_open_includes_overdue
- **Status:** Ready

### TC-CLI-026: `--status overdue` boundary: due == today is not overdue, due < today is
- **REQ:** REQ-7.5
- **Rule:** C-4
- **Type:** Boundary
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | Task | Due | In result |
  |---|---|---|
  | reconcile September ledger | 2026-10-15 | no |
  | send the final contract to legal | 2026-10-15 | no |
  | verify invoice totals for the first 50 invoices | 2026-10-14 | yes |
- **Steps:**
  1. `AT list --status overdue --json`.
- **Expected:** exit 0; inclusion per the table; every row has status `overdue` and due < 2026-10-15.
- **Automation:** tests/cli/test_cli.py::test_list_status_overdue_boundary_today
- **Status:** Ready

### TC-CLI-027: `--status done` returns only done items
- **REQ:** REQ-7.5
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner Karan --status done`
- **Steps:**
  1. `AT list --owner Karan --status done --json`.
- **Expected:** exit 0; exactly 3 rows in order: "export last quarter invoices" (due 2026-09-10), "approve the Q4 cloud spend" (due 2026-10-02), "revoke access for the two ex-contractors" (due null); all status `done`.
- **Automation:** tests/cli/test_cli.py::test_list_status_done
- **Status:** Ready

### TC-CLI-028: Filters combine with AND (owner + status + due-before)
- **REQ:** REQ-7.5, REQ-7.6, REQ-7.7, REQ-7.1
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--owner Karan --status open --due-before 2026-10-15`
- **Steps:**
  1. `AT list --owner Karan --status open --due-before 2026-10-15 --json`.
- **Expected:** exit 0; exactly 6 rows, tasks/due in order: "send the vendor invoice list" 2026-09-11; "confirm discount ceiling with the CFO" 2026-09-14; "send Acme the revised pricing sheet" 2026-10-01; "validate targets against the budget" 2026-10-05; "freeze invoice edits" 2026-10-09; "prepare the board finance slide" 2026-10-12. Excluded: "reconcile September ledger", "send the final contract to legal" (due 2026-10-15), "refund affected customers" (no due), done items.
- **Automation:** tests/cli/test_cli.py::test_list_filters_combine_with_and
- **Status:** Ready

### TC-CLI-029: `--due-before` is strict and excludes items without a due date
- **REQ:** REQ-7.6
- **Rule:** C-4
- **Type:** Boundary
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | Option | "freeze invoice edits" (due 2026-10-09, §11 row 09-29/10-08) | "refund affected customers" (no due) |
  |---|---|---|
  | `--due-before 2026-10-09` | excluded | excluded |
  | `--due-before 2026-10-10` | included | excluded |
- **Steps:**
  1. `AT list --owner Karan --due-before 2026-10-09 --json`.
  2. `AT list --owner Karan --due-before 2026-10-10 --json`.
- **Expected:** both exit 0; inclusion per the table; every returned row has a non-null due strictly before the option date.
- **Automation:** tests/cli/test_cli.py::test_list_due_before_is_strict
- **Status:** Ready

### TC-CLI-030: Invalid `--due-before` value → usage error exit 2
- **REQ:** REQ-7.6, REQ-7.7
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | Value | Exit |
  |---|---|
  | `2026-13-01` | 2 |
  | `next week` | 2 |
  | `15/10/2026` | 2 |
- **Steps:**
  1. For each value: `AT list --due-before <value>`.
- **Expected:** exit 2 for each row; output contains a usage message; no item rows printed.
- **Automation:** tests/cli/test_cli.py::test_list_invalid_due_before_exits_2
- **Status:** Ready

### TC-CLI-031: Invalid `--status` choice → usage error exit 2
- **REQ:** REQ-7.5, REQ-7.7
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--status bogus`
- **Steps:**
  1. `AT list --status bogus`.
- **Expected:** exit 2; usage message names `--status`; no item rows printed.
- **Automation:** tests/cli/test_cli.py::test_list_invalid_status_exits_2
- **Status:** Ready

### TC-CLI-032: Unknown option on a command → usage error exit 2
- **REQ:** REQ-7.7
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `--colour`
- **Steps:**
  1. `AT list --colour`.
- **Expected:** exit 2; output contains `No such option` and `--colour`.
- **Automation:** tests/cli/test_cli.py::test_unknown_option_exits_2
- **Status:** Ready

### TC-CLI-033: Global option placed after the command is rejected (exit 2)
- **REQ:** REQ-11.2
- **Rule:** C-1
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | Command line | Exit |
  |---|---|
  | `actiontrack --db <tmp>/at.db list --today 2026-10-15` | 2 |
  | `actiontrack list --db <tmp>/at.db` | 2 |
  | `actiontrack --db <tmp>/at.db followup "Priya Nair" --people <tmp>/people.yaml` | 2 |
- **Steps:**
  1. Run each command line.
- **Expected:** exit 2 for each; output contains `No such option`; `<tmp>/drafts/` not created by row 3.
- **Automation:** tests/cli/test_cli.py::test_global_options_after_command_rejected
- **Status:** Ready

### TC-CLI-034: Global options before the command are accepted for every command
- **REQ:** REQ-11.2, REQ-6.1
- **Rule:** C-1
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`.
- **Test data:** prefix `actiontrack --db <tmp>/at.db --people <tmp>/missing.yaml --today 2026-10-15`
- **Steps:**
  1. `<prefix> ingest tests/fixtures/notes`.
  2. `<prefix> list`.
  3. `<prefix> --help` is not used; instead `actiontrack --help`.
- **Expected:** steps 1–2 exit 0; step 3 exit 0 and lists commands `ingest`, `list`, `done`, `assign`, `followup` and options `--db`, `--people`, `--today`.
- **Automation:** tests/cli/test_cli.py::test_global_options_before_command_and_help
- **Status:** Ready

## Area: done command

### TC-CLI-035: `done <id>` on an open item confirms and closes it
- **REQ:** REQ-8.1
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "reconcile September ledger" (Karan Joshi, open)
- **Steps:**
  1. `AT done <id>`.
  2. `AT list --json`.
- **Expected:** step 1 exit 0, stdout `Marked #<id> as done: reconcile September ledger`; step 2 row `<id>` has status `done`.
- **Automation:** tests/cli/test_cli.py::test_done_marks_open_item_done
- **Status:** Ready

### TC-CLI-036: `done <id>` twice → second call is a no-op with exit 0
- **REQ:** REQ-8.2
- **Rule:** C-4
- **Type:** State
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "reconcile September ledger"
- **Steps:**
  1. `AT done <id>`.
  2. `AT done <id>`.
- **Expected:** step 2 exit 0, stdout `#<id> is already done.`.
- **Automation:** tests/cli/test_cli.py::test_done_twice_is_noop
- **Status:** Ready

### TC-CLI-037: `done` on an item already closed by a note checkbox → already-done message
- **REQ:** REQ-8.2
- **Rule:** C-4
- **Type:** State
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "send the revised quote to Acme" (Priya Nair, `[x]` in 2026-09-15-quote-portal-weekly.md)
- **Steps:**
  1. `AT done <id of "send the revised quote to Acme">`.
- **Expected:** exit 0; stdout `#<id> is already done.`.
- **Automation:** tests/cli/test_cli.py::test_done_on_note_closed_item_is_noop
- **Status:** Ready

### TC-CLI-038: `done` with an unknown id → exit 1
- **REQ:** REQ-8.2
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** id 9999
- **Steps:**
  1. `AT done 9999`.
- **Expected:** exit 1; stderr starts `Error: ` (ItemNotFound); no traceback.
- **Automation:** tests/cli/test_cli.py::test_done_unknown_id_exits_1
- **Status:** Ready

### TC-CLI-039: `done` with a non-integer id → usage error exit 2
- **REQ:** REQ-8.2
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | Arg | Exit |
  |---|---|
  | `abc` | 2 |
  | `1.5` | 2 |
  | `#3` | 2 |
- **Steps:**
  1. For each arg: `AT done <arg>`.
- **Expected:** exit 2 for each; DB unchanged (`list --json` identical before/after).
- **Automation:** tests/cli/test_cli.py::test_done_non_integer_id_exits_2
- **Status:** Ready

## Area: assign command

### TC-CLI-040: `assign` an ambiguous item to a full name resolves it
- **REQ:** REQ-9.1
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "sign off the cutover checklist" (ambiguous Priya); owner arg `"Priya Shah"`
- **Steps:**
  1. `AT assign <id> "Priya Shah"`.
  2. `AT list --json`.
- **Expected:** step 1 exit 0, stdout `Assigned #<id> to Priya Shah`; step 2 row `<id>`: `owner`="Priya Shah", `owner_status`="resolved", `candidates`=[], due "2026-09-21".
- **Automation:** tests/cli/test_cli.py::test_assign_resolves_ambiguous_item
- **Status:** Ready

### TC-CLI-041: `assign` that creates a duplicate key merges into the lower id
- **REQ:** REQ-9.2
- **Rule:** C-4
- **Type:** State
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `<tmp>/merge/2026-10-01-a.md`:
  `# Meeting: Billing sync A` / `Date: 2026-10-01` / `Attendees: Priya Shah` / `` / `## Action items` / `- [ ] Priya to sign off the cutover checklist by Monday`;
  `<tmp>/merge/2026-10-02-b.md`: `# Meeting: Billing sync B` / `Date: 2026-10-02` / `Attendees: Priya Nair, Priya Shah` / `` / `## Action items` / `- [x] Priya to sign off the cutover checklist`;
  `AT ingest <tmp>/merge` → item #1 (Priya Shah, open, due 2026-10-05), item #2 (ambiguous, done).
- **Test data:** `assign 2 "Priya Shah"`
- **Steps:**
  1. `AT assign 2 "Priya Shah"`.
  2. `AT list --json`.
  3. `AT done 2`.
- **Expected:** step 1 exit 0, stdout `Assigned #2 to Priya Shah (merged into #1)`. step 2: exactly 1 row: id 1, owner "Priya Shah", status "done", due "2026-10-05", 2 mentions (`2026-10-01-a.md` line 6 checked false, `2026-10-02-b.md` line 6 checked true). step 3 exit 1, stderr starts `Error: `.
- **Automation:** tests/cli/test_cli.py::test_assign_merges_into_lower_id
- **Status:** Ready

### TC-CLI-042: `assign` accepts a unique first name and stores the full name
- **REQ:** REQ-9.1
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "decide on the launch date" (unassigned); owner arg `karan`
- **Steps:**
  1. `AT assign <id> karan`.
- **Expected:** exit 0; stdout `Assigned #<id> to Karan Joshi`; `list --json` row has owner "Karan Joshi", owner_status "resolved".
- **Automation:** tests/cli/test_cli.py::test_assign_unique_first_name
- **Status:** Ready

### TC-CLI-043: `assign` with an ambiguous first name → exit 1, item unchanged
- **REQ:** REQ-9.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "sign off the cutover checklist"; owner arg `Priya`
- **Steps:**
  1. `AT assign <id> Priya`.
  2. `AT list --json`.
- **Expected:** step 1 exit 1, stderr starts `Error: ` and contains `Priya Nair` and `Priya Shah`; step 2 row still `owner`="Priya (ambiguous)".
- **Automation:** tests/cli/test_cli.py::test_assign_ambiguous_owner_arg_exits_1
- **Status:** Ready

### TC-CLI-044: `assign` with an unknown owner → exit 1
- **REQ:** REQ-9.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "decide on the launch date"; owner arg `Zed`
- **Steps:**
  1. `AT assign <id> Zed`.
- **Expected:** exit 1; stderr = `Error: No owner matches 'Zed'`; item still unassigned.
- **Automation:** tests/cli/test_cli.py::test_assign_unknown_owner_exits_1
- **Status:** Ready

### TC-CLI-045: `assign` to `unassigned` is not allowed → exit 1
- **REQ:** REQ-9.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "reconcile September ledger"; owner arg `unassigned`
- **Steps:**
  1. `AT assign <id> unassigned`.
- **Expected:** exit 1; stderr = `Error: No owner matches 'unassigned'`; item owner still "Karan Joshi".
- **Automation:** tests/cli/test_cli.py::test_assign_unassigned_not_allowed
- **Status:** Ready

### TC-CLI-046: `assign` with an unknown id → exit 1
- **REQ:** REQ-9.3
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** id 9999, owner `"Priya Nair"`
- **Steps:**
  1. `AT assign 9999 "Priya Nair"`.
- **Expected:** exit 1; stderr starts `Error: ` (ItemNotFound).
- **Automation:** tests/cli/test_cli.py::test_assign_unknown_id_exits_1
- **Status:** Ready

### TC-CLI-047: `assign` with a non-integer id → usage error exit 2
- **REQ:** REQ-9.3
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** id `abc`, owner `"Priya Nair"`
- **Steps:**
  1. `AT assign abc "Priya Nair"`.
- **Expected:** exit 2; DB unchanged.
- **Automation:** tests/cli/test_cli.py::test_assign_non_integer_id_exits_2
- **Status:** Ready

## Area: followup command

### TC-CLI-048: `followup` prints the exact preview for Priya Nair on the fixtures
- **REQ:** REQ-10.5, REQ-10.6, REQ-10.7
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`.
- **Test data:** owner "Priya Nair"; today 2026-10-15
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup "Priya Nair"`.
- **Expected:** exit 0; stdout contains `To: priya.nair@example.com`, `Subject: Follow-up: your open action items (3 overdue)`, a blank line, then the body exactly:
  ```
  Hi Priya,

  Here is a quick follow-up on the action items assigned to you in recent meetings.

  Overdue:
  - prepare the renewal one-pager — due 2026-10-02 (from "Acme renewal check-in", 2026-09-28)
  - share the Q4 roadmap draft — due 2026-10-02 (from "Team standup", 2026-09-30)
  - write the beta test checklist — due 2026-10-08 (from "Quote portal weekly", 2026-10-06)

  Open:
  - collect beta feedback from Acme — due 2026-10-20 (from "Quote portal weekly", 2026-10-13)

  Could you reply with an update on each item, or let me know if anything should be reassigned?

  Thanks,
  QA Sender
  ```
  followed by a line starting `Draft written to`.
- **Automation:** tests/cli/test_cli.py::test_followup_preview_exact_for_priya_nair
- **Status:** Ready

### TC-CLI-049: `followup` writes the draft JSON under `<db parent>/drafts/<slug>.json`
- **REQ:** REQ-10.7
- **Rule:** C-2, C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** State after TC-CLI-048 step 1.
- **Test data:** file `<tmp>/drafts/priya-nair.json`
- **Steps:**
  1. Read and `json.loads` `<tmp>/drafts/priya-nair.json` (UTF-8).
- **Expected:** keys exactly `owner, to, subject, body, item_ids`; `owner`="Priya Nair"; `to`="priya.nair@example.com"; `subject`="Follow-up: your open action items (3 overdue)"; `body` equals the TC-CLI-048 body; `item_ids` = [id of "prepare the renewal one-pager", id of "share the Q4 roadmap draft", id of "write the beta test checklist", id of "collect beta feedback from Acme"].
- **Automation:** tests/cli/test_cli.py::test_followup_writes_draft_json
- **Status:** Ready

### TC-CLI-050: `followup` lists ambiguous items naming the owner as candidate under "Needs owner confirmation"
- **REQ:** REQ-10.2
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`.
- **Test data:** ambiguous open items: "sign off the cutover checklist", "own the hiring plan for the two QA roles", "circulate the go/no-go summary"
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup "Priya Nair"`.
- **Expected:** exit 0; stdout contains `Needs owner confirmation (use "actiontrack assign <id> <owner>"):`, followed by three lines each starting `  #<id> ` with the three tasks above and containing `(candidates: ` with `Priya Nair` and `Priya Shah`; none of the three tasks appear in the email body or in `item_ids`.
- **Automation:** tests/cli/test_cli.py::test_followup_lists_needs_confirmation
- **Status:** Ready

### TC-CLI-051: `followup` for an owner with no open items writes no draft, exit 0
- **REQ:** REQ-10.3
- **Rule:** C-4
- **Type:** Edge
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `<tmp>/ops/2026-10-14-ops.md`: `# Meeting: Ops sync` / `Date: 2026-10-14` / `Attendees: Sam Okafor, Meera Iyer` / `` / `## Action items` / `- [x] Meera to book the venue` / `- [ ] Sam to send the agenda by Friday`; `AT ingest <tmp>/ops` done.
- **Test data:** owner "Meera Iyer"
- **Steps:**
  1. `AT followup "Meera Iyer"`.
- **Expected:** exit 0; stdout contains `No open items for Meera Iyer; no draft created.`; `<tmp>/drafts/meera-iyer.json` does not exist; no `Draft written to` line.
- **Automation:** tests/cli/test_cli.py::test_followup_no_open_items_writes_no_draft
- **Status:** Ready

### TC-CLI-052: `followup` with 0 overdue items: subject without count, no Overdue section, no sender → ends `Thanks,`
- **REQ:** REQ-10.5, REQ-10.6, REQ-11.1
- **Rule:** C-4
- **Type:** Boundary
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** Ops DB from TC-CLI-051; `<tmp>/p2.yaml` = `people:` / `  - name: Sam Okafor` / `    email: sam.okafor@example.com` (no `sender`).
- **Test data:** owner "Sam"; item due 2026-10-16 (Fri after Wed 2026-10-14) > today
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/p2.yaml --today 2026-10-15 followup Sam`.
- **Expected:** exit 0; `Subject: Follow-up: your open action items`; body exactly:
  ```
  Hi Sam,

  Here is a quick follow-up on the action items assigned to you in recent meetings.

  Open:
  - send the agenda — due 2026-10-16 (from "Ops sync", 2026-10-14)

  Could you reply with an update on each item, or let me know if anything should be reassigned?

  Thanks,
  ```
  No `Overdue:` line; draft at `<tmp>/drafts/sam-okafor.json`.
- **Automation:** tests/cli/test_cli.py::test_followup_zero_overdue_and_no_sender
- **Status:** Ready

### TC-CLI-053: `followup` with no email for the owner → empty To and a warning, exit 0
- **REQ:** REQ-10.4
- **Rule:** C-3
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P` (has no entry for Priya Shah).
- **Test data:** owner "Priya Shah"
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup "Priya Shah"`.
- **Expected:** exit 0; combined output contains `No email for Priya Shah in people.yaml; draft has an empty To`; `<tmp>/drafts/priya-shah.json` has `to`="".
- **Automation:** tests/cli/test_cli.py::test_followup_missing_email_warns_empty_to
- **Status:** Ready

### TC-CLI-054: `followup` with no people.yaml at all → empty To, warning, no sign-off name, exit 0
- **REQ:** REQ-10.4, REQ-10.6
- **Rule:** C-3
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `<tmp>/missing.yaml` does not exist.
- **Test data:** `--people <tmp>/missing.yaml`; owner "Priya Nair"
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/missing.yaml --today 2026-10-15 followup "Priya Nair"`.
- **Expected:** exit 0; output contains `No email for Priya Nair in people.yaml; draft has an empty To`; draft `to`=""; `body` ends with `Thanks,` (no sender line).
- **Automation:** tests/cli/test_cli.py::test_followup_without_people_file
- **Status:** Ready

### TC-CLI-055: `followup` owner argument errors → exit 1, no draft written
- **REQ:** REQ-10.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`.
- **Test data:**
  | Owner arg | Exit | stderr |
  |---|---|---|
  | `unassigned` | 1 | `Error: No owner matches 'unassigned'` |
  | `Priya` | 1 | starts `Error: `, contains `Priya Nair` and `Priya Shah` |
  | `Zed` | 1 | `Error: No owner matches 'Zed'` |
- **Steps:**
  1. For each row: `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup <arg>`.
- **Expected:** exit and stderr per row; `<tmp>/drafts/` contains no file after all three.
- **Automation:** tests/cli/test_cli.py::test_followup_bad_owner_args_exit_1
- **Status:** Ready

### TC-CLI-056: `followup` owner argument is matched case-insensitively
- **REQ:** REQ-10.1, REQ-10.7
- **Rule:** C-4
- **Type:** Positive
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`.
- **Test data:** owner arg `"priya nair"`
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/people.yaml --today 2026-10-15 followup "priya nair"`.
- **Expected:** exit 0; preview identical to TC-CLI-048; draft at `<tmp>/drafts/priya-nair.json`.
- **Automation:** tests/cli/test_cli.py::test_followup_owner_case_insensitive
- **Status:** Ready

### TC-CLI-057: Re-running `followup` overwrites the previous draft for that owner
- **REQ:** REQ-10.7
- **Rule:** C-4
- **Type:** State
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** State after TC-CLI-048.
- **Test data:** close "write the beta test checklist" between runs
- **Steps:**
  1. `AT done <id of "write the beta test checklist">`.
  2. Re-run the TC-CLI-048 followup command.
  3. Read `<tmp>/drafts/priya-nair.json`.
- **Expected:** step 2 exit 0; `subject`="Follow-up: your open action items (2 overdue)"; `item_ids` no longer contains that id; only one file `priya-nair.json` in `<tmp>/drafts/`.
- **Automation:** tests/cli/test_cli.py::test_followup_overwrites_previous_draft
- **Status:** Ready

### TC-CLI-058: `followup` output with `--db` elsewhere prints the actual draft path
- **REQ:** REQ-10.7
- **Rule:** C-2, C-4
- **Type:** Edge
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F` at `<tmp>/at.db`; `PEOPLE_P`.
- **Test data:** drafts dir per C-2 = `<tmp>/drafts`
- **Steps:**
  1. Run the TC-CLI-048 followup command and read the `Draft written to …` line.
- **Expected:** Spec gap: F-6 fixes the text `Draft written to .actiontrack/drafts/<slug>.json`, but C-2 places drafts at `<db parent>/drafts`; the printed path when `--db` is not under `./.actiontrack/` (absolute? relative?) is not specified.
- **Automation:** tests/cli/test_cli.py::test_followup_prints_actual_draft_path
- **Status:** Blocked – spec gap

### TC-CLI-059: `followup` output gives the `/followup` command what it needs and the CLI never creates a Gmail draft itself
- **REQ:** REQ-10.9, REQ-10.8
- **Rule:** C-4
- **Type:** Safety
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`; socket guard of TC-CLI-075 active.
- **Test data:** owners "Priya Nair" (has items) and "Meera Iyer" in the ops DB of TC-CLI-051 (no items)
- **Steps:**
  1. Run the TC-CLI-048 followup command.
  2. Run TC-CLI-051 followup.
- **Expected:** step 1 exit 0 and exactly one line starting `Draft written to` whose path ends `priya-nair.json`; step 2 exit 0 and no `Draft written to` line (so `/followup` stops). No network call is attempted in either run; the only file written is the draft JSON.
- **Automation:** tests/cli/test_cli.py::test_followup_output_contract_for_claude_command
- **Status:** Ready

### TC-CLI-060: MISSING_EMAIL warning stream (stdout vs stderr)
- **REQ:** REQ-10.4
- **Rule:** C-3, C-6
- **Type:** Edge
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** As TC-CLI-053.
- **Test data:** owner "Priya Shah"
- **Steps:**
  1. Run TC-CLI-053 and inspect stdout and stderr separately.
- **Expected:** Spec gap: F-6 says warnings are printed first (yellow) through the single rich Console (C-6), but does not say whether warnings go to stdout or stderr.
- **Automation:** tests/cli/test_cli.py::test_followup_warning_stream
- **Status:** Blocked – spec gap

### TC-CLI-061: Invalid people.yaml makes `followup` fail with ConfigError (exit 1), no draft
- **REQ:** REQ-11.1, REQ-10.4
- **Rule:** C-3, C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `<tmp>/bad.yaml` content `people: [unclosed`.
- **Test data:** `--people <tmp>/bad.yaml`
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --people <tmp>/bad.yaml --today 2026-10-15 followup "Priya Nair"`.
- **Expected:** exit 1; stderr starts `Error: `; no traceback; `<tmp>/drafts/priya-nair.json` does not exist.
- **Automation:** tests/cli/test_cli.py::test_followup_invalid_people_yaml_exits_1
- **Status:** Ready

### TC-CLI-062: Invalid or missing people.yaml does not affect non-followup commands
- **REQ:** REQ-11.1, REQ-11.2
- **Rule:** C-3
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`; `<tmp>/bad.yaml` = `people: [unclosed`; `<tmp>/missing.yaml` absent.
- **Test data:**
  | `--people` | Command | Exit |
  |---|---|---|
  | `<tmp>/bad.yaml` | `ingest tests/fixtures/notes` | 0 |
  | `<tmp>/bad.yaml` | `list --json` | 0 |
  | `<tmp>/bad.yaml` | `done <id of "reconcile September ledger">` | 0 |
  | `<tmp>/bad.yaml` | `assign <id of "decide on the launch date"> "Karan Joshi"` | 0 |
  | `<tmp>/missing.yaml` | `list` | 0 |
- **Steps:**
  1. Run each row as `actiontrack --db <tmp>/at.db --people <path> --today 2026-10-15 <command>` in order.
- **Expected:** exit per table; no `Error:` in stderr for any row.
- **Automation:** tests/cli/test_cli.py::test_people_yaml_only_loaded_by_followup
- **Status:** Ready

### TC-CLI-063: needs-confirmation line order and candidate rendering
- **REQ:** REQ-10.2, REQ-10.7
- **Rule:** C-4
- **Type:** Edge
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** As TC-CLI-050.
- **Test data:** three ambiguous Priya items
- **Steps:**
  1. Run TC-CLI-050 and compare the confirmation lines byte-for-byte.
- **Expected:** Spec gap: F-6 shows `  #<id> <task> (candidates: …)` but does not fix the line order (by id? by due?) or the candidate separator.
- **Automation:** tests/cli/test_cli.py::test_followup_needs_confirmation_exact_lines
- **Status:** Blocked – spec gap

## Area: Configuration precedence

### TC-CLI-064: Defaults when no flag and no env var
- **REQ:** REQ-11.2
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None.
- **Test data:** `load_settings(db=None, people=None, today=None, env={}, cwd=Path("/w"), clock=lambda: date(2026,10,15))`
- **Steps:**
  1. Call `load_settings` with the test data.
- **Expected:** `db_path`=`/w/.actiontrack/actiontrack.db`; `people_path`=`/w/people.yaml`; `drafts_dir`=`/w/.actiontrack/drafts`; `today`=2026-10-15.
- **Automation:** tests/unit/test_config.py::test_defaults_without_flags_or_env
- **Status:** Ready

### TC-CLI-065: DB path decision table: flag > ACTIONTRACK_DB > default; drafts follow the DB
- **REQ:** REQ-11.2
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None.
- **Test data:** cwd `/w`; clock → 2026-10-15
  | db flag | env ACTIONTRACK_DB | db_path | drafts_dir |
  |---|---|---|---|
  | None | — | /w/.actiontrack/actiontrack.db | /w/.actiontrack/drafts |
  | None | /e/env.db | /e/env.db | /e/drafts |
  | /f/flag.db | — | /f/flag.db | /f/drafts |
  | /f/flag.db | /e/env.db | /f/flag.db | /f/drafts |
- **Steps:**
  1. For each row call `load_settings(db=<flag>, people=None, today=None, env=<env>, cwd=Path("/w"), clock=...)`.
- **Expected:** `db_path` and `drafts_dir` per row.
- **Automation:** tests/unit/test_config.py::test_db_path_precedence_and_drafts_dir
- **Status:** Ready

### TC-CLI-066: Today decision table: `--today` > ACTIONTRACK_TODAY > clock
- **REQ:** REQ-11.2, REQ-12.3
- **Rule:** C-2, C-7
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None.
- **Test data:** clock → 2030-01-01
  | today flag | env ACTIONTRACK_TODAY | Settings.today |
  |---|---|---|
  | None | — | 2030-01-01 |
  | None | 2026-10-15 | 2026-10-15 |
  | 2026-10-15 | — | 2026-10-15 |
  | 2026-10-15 | 2026-10-01 | 2026-10-15 |
- **Steps:**
  1. For each row call `load_settings(db=None, people=None, today=<flag>, env=<env>, cwd=Path("/w"), clock=lambda: date(2030,1,1))`.
- **Expected:** `today` per row.
- **Automation:** tests/unit/test_config.py::test_today_precedence
- **Status:** Ready

### TC-CLI-067: `--people` flag overrides the default people path
- **REQ:** REQ-11.2
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None.
- **Test data:** `people=Path("/p/team.yaml")`, cwd `/w`
- **Steps:**
  1. Call `load_settings(db=None, people=Path("/p/team.yaml"), today="2026-10-15", env={}, cwd=Path("/w"), clock=...)`.
- **Expected:** `people_path`=`/p/team.yaml`.
- **Automation:** tests/unit/test_config.py::test_people_flag_overrides_default
- **Status:** Ready

### TC-CLI-068: ACTIONTRACK_DB is used by the CLI and `--db` beats it
- **REQ:** REQ-11.2
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Empty `<tmp>`; env `ACTIONTRACK_DB=<tmp>/env.db`.
- **Test data:** `<tmp>/env.db`, `<tmp>/flag.db`
- **Steps:**
  1. `actiontrack --today 2026-10-15 ingest tests/fixtures/notes` (env set).
  2. `actiontrack --today 2026-10-15 list --json` (env set).
  3. `actiontrack --db <tmp>/flag.db --today 2026-10-15 list --json` (env still set).
- **Expected:** step 1 exit 0 and `<tmp>/env.db` exists; step 2 non-empty array; step 3 exit 0, stdout parses to `[]`, `<tmp>/flag.db` exists; `./.actiontrack/actiontrack.db` was not created in cwd.
- **Automation:** tests/cli/test_cli.py::test_env_db_used_and_flag_overrides
- **Status:** Ready

### TC-CLI-069: ACTIONTRACK_TODAY gives the same output as `--today`
- **REQ:** REQ-11.2, REQ-12.3
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** `ACTIONTRACK_TODAY=2026-10-15`
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --today 2026-10-15 list --json` → A.
  2. With env `ACTIONTRACK_TODAY=2026-10-15`: `actiontrack --db <tmp>/at.db list --json` → B.
- **Expected:** both exit 0; A == B byte-for-byte.
- **Automation:** tests/cli/test_cli.py::test_env_today_equals_flag_today
- **Status:** Ready

### TC-CLI-070: `--today` beats ACTIONTRACK_TODAY in the overdue result
- **REQ:** REQ-11.2, REQ-7.5
- **Rule:** C-2
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:** "verify invoice totals for the first 50 invoices" due 2026-10-14
  | Env ACTIONTRACK_TODAY | --today | Item in `--status overdue` |
  |---|---|---|
  | 2026-10-01 | (none) | no |
  | 2026-10-01 | 2026-10-15 | yes |
- **Steps:**
  1. For each row: `actiontrack --db <tmp>/at.db [--today <flag>] list --status overdue --json` with the env set.
- **Expected:** exit 0; inclusion per table.
- **Automation:** tests/cli/test_cli.py::test_flag_today_beats_env_today
- **Status:** Ready

### TC-CLI-071: `list --json` stdout is pure JSON with nothing mixed in
- **REQ:** REQ-7.3
- **Rule:** C-4, C-6
- **Type:** Positive
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; cwd contains an invalid `people.yaml` (`people: [unclosed`).
- **Test data:** `AT list --json` and `AT list --owner unassigned --json`
- **Steps:**
  1. Run each command.
  2. `json.loads(stdout)` on the whole stdout.
- **Expected:** exit 0; `json.loads` succeeds on the entire stdout and returns a list; stdout contains no `\x1b[` (ANSI) sequences, no `Ingested`, `Warning` or `Error` text; stderr is empty.
- **Automation:** tests/cli/test_cli.py::test_list_json_stdout_is_pure_json
- **Status:** Ready

## Area: Encoding and process

### TC-CLI-072: Em dash output does not crash under a cp1252 console (subprocess)
- **REQ:** REQ-12.2
- **Rule:** C-6
- **Type:** Safety
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Windows marker; package installed; env `PYTHONIOENCODING=cp1252`.
- **Test data:** `[sys.executable, "-m", "actiontrack", "--db", "<tmp>/c.db", "--today", "2026-10-15", <cmd>]` with cmd `ingest tests/fixtures/notes`, then `list`
- **Steps:**
  1. Run the ingest subprocess; capture stdout bytes.
  2. Run the list subprocess (env `COLUMNS=200`); capture stdout bytes.
- **Expected:** both return code 0; stderr has no `UnicodeEncodeError`; stdout bytes decode as UTF-8; ingest stdout contains `2026-09-09-notes-final-v2.md — empty file` (U+2014 as bytes `E2 80 94`); list stdout contains `—` in the Due cell of the "refund affected customers" row.
- **Automation:** tests/cli/test_cli.py::test_em_dash_output_under_cp1252_console
- **Status:** Ready

### TC-CLI-073: `python -m actiontrack --help` works and lists the command surface
- **REQ:** REQ-12.2
- **Rule:** C-1
- **Type:** Positive
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** Package installed.
- **Test data:** `[sys.executable, "-m", "actiontrack", "--help"]`
- **Steps:**
  1. Run the subprocess.
- **Expected:** return code 0; stdout contains `ingest`, `list`, `done`, `assign`, `followup`, `--db`, `--people`, `--today`.
- **Automation:** tests/cli/test_cli.py::test_python_m_actiontrack_help
- **Status:** Ready

### TC-CLI-074: The DB file is closed after every command (deletable on Windows), including on errors
- **REQ:** REQ-12.2
- **Rule:** C-4, C-5
- **Type:** Safety
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F` copied fresh before each row.
- **Test data:**
  | Command | Exit |
  |---|---|
  | `ingest tests/fixtures/notes` | 0 |
  | `list --json` | 0 |
  | `done <id of "reconcile September ledger">` | 0 |
  | `done 9999` | 1 |
  | `list --owner Priya` | 1 |
  | `list` with `Store.all_items` monkeypatched to raise `RuntimeError("boom")` | 1 |
- **Steps:**
  1. Run the row via CliRunner (same process).
  2. `os.remove(<tmp>/at.db)` immediately afterwards.
- **Expected:** exit per table; `os.remove` succeeds (no `PermissionError`) for every row.
- **Automation:** tests/cli/test_cli.py::test_store_closed_after_each_command
- **Status:** Ready

### TC-CLI-075: The CLI makes no network calls and never sends email
- **REQ:** REQ-10.8
- **Rule:** C-7
- **Type:** Safety
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `socket.socket.connect`, `socket.create_connection` and `smtplib.SMTP.__init__` monkeypatched to raise `AssertionError("network")`; `PEOPLE_P`.
- **Test data:** journey of TC-CLI-001
- **Steps:**
  1. Run all TC-CLI-001 steps under the guard.
- **Expected:** every step exits as in TC-CLI-001; the guard is never triggered; no output contains `sent`.
- **Automation:** tests/cli/test_cli.py::test_cli_makes_no_network_calls
- **Status:** Ready

### TC-CLI-076: Commands read no files besides the folder, the DB and people.yaml
- **REQ:** REQ-12.3
- **Rule:** C-7
- **Type:** Safety
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`; `PEOPLE_P`; `builtins.open` and `pathlib.Path.open`/`read_bytes`/`read_text` wrapped to record paths.
- **Test data:** commands `list --json`, `done <id>`, `followup "Priya Nair"`
- **Steps:**
  1. Run each command; collect opened paths outside the Python installation and site-packages.
- **Expected:** only `<tmp>/at.db` (and SQLite journal files `<tmp>/at.db-*`), `<tmp>/people.yaml` (followup only) and `<tmp>/drafts/priya-nair.json` (write, followup only) appear; `list`/`done` never open `people.yaml`.
- **Automation:** tests/cli/test_cli.py::test_commands_read_only_expected_files
- **Status:** Ready

## Area: people.yaml loading

### TC-CLI-077: `load_people` reads sender and emails; lookup is case-insensitive
- **REQ:** REQ-11.1
- **Rule:** C-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** `PEOPLE_P` written.
- **Test data:** `PEOPLE_P`
- **Steps:**
  1. `p = load_people(<tmp>/people.yaml)`.
- **Expected:** `p.sender_name`="QA Sender"; `p.email_for("Priya Nair")`="priya.nair@example.com"; `p.email_for("PRIYA NAIR")`="priya.nair@example.com"; `p.email_for("Priya Shah")` is None.
- **Automation:** tests/unit/test_config.py::test_load_people_valid_file
- **Status:** Ready

### TC-CLI-078: Missing people.yaml → empty People
- **REQ:** REQ-11.1
- **Rule:** C-3
- **Type:** Edge
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** `<tmp>/none.yaml` does not exist.
- **Test data:** path `<tmp>/none.yaml`
- **Steps:**
  1. `p = load_people(<tmp>/none.yaml)`.
- **Expected:** no exception; `p.sender_name` is None; `p.emails` is empty; `p.email_for("Priya Nair")` is None.
- **Automation:** tests/unit/test_config.py::test_load_people_missing_file_is_empty
- **Status:** Ready

### TC-CLI-079: Malformed YAML → ConfigError
- **REQ:** REQ-11.1
- **Rule:** C-3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** `<tmp>/bad.yaml` = `people: [unclosed`.
- **Test data:** `<tmp>/bad.yaml`
- **Steps:**
  1. `load_people(<tmp>/bad.yaml)`.
- **Expected:** raises `ConfigError` (an `ActionTrackError` subclass).
- **Automation:** tests/unit/test_config.py::test_load_people_bad_yaml_raises_config_error
- **Status:** Ready

### TC-CLI-080: Schema violation → ConfigError
- **REQ:** REQ-11.1
- **Rule:** C-3
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Files written per row.
- **Test data:**
  | File content | Result |
  |---|---|
  | `people: {name: Priya Nair, email: p@example.com}` (mapping, not list) | ConfigError |
  | `people: [Priya Nair]` (entry is a string) | ConfigError |
  | `sender: Your Name` (sender not a mapping) | ConfigError |
- **Steps:**
  1. `load_people(<file>)` for each row.
- **Expected:** raises `ConfigError` for each row.
- **Automation:** tests/unit/test_config.py::test_load_people_schema_violation_raises
- **Status:** Ready

### TC-CLI-081: people.yaml without `sender` → `sender_name` is None
- **REQ:** REQ-11.1
- **Rule:** C-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** `<tmp>/p2.yaml` = `people:` / `  - name: Sam Okafor` / `    email: sam.okafor@example.com`.
- **Test data:** `<tmp>/p2.yaml`
- **Steps:**
  1. `p = load_people(<tmp>/p2.yaml)`.
- **Expected:** `p.sender_name` is None; `p.email_for("sam okafor")`="sam.okafor@example.com".
- **Automation:** tests/unit/test_config.py::test_load_people_without_sender
- **Status:** Ready

### TC-CLI-082: Person entry without `email`, or an empty people.yaml file
- **REQ:** REQ-11.1, REQ-10.4
- **Rule:** C-3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** `<tmp>/a.yaml` = `people:` / `  - name: Priya Nair`; `<tmp>/b.yaml` = empty file (0 bytes).
- **Test data:** `<tmp>/a.yaml`, `<tmp>/b.yaml`
- **Steps:**
  1. `load_people(<tmp>/a.yaml)`; `load_people(<tmp>/b.yaml)`.
- **Expected:** Spec gap: C-3 says "bad YAML/schema ⇒ ConfigError" and REQ-10.4 says a missing email gives an empty To + warning; it is not specified whether an entry without `email` (or an empty file) is a schema error or simply "no email".
- **Automation:** tests/unit/test_config.py::test_load_people_entry_without_email
- **Status:** Blocked – spec gap

## Area: Errors and exit codes

### TC-CLI-083: Invalid `--today` value → usage error exit 2
- **REQ:** REQ-11.2
- **Rule:** C-2, C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`.
- **Test data:**
  | --today | Exit |
  |---|---|
  | `2026-13-01` | 2 |
  | `2026-02-30` | 2 |
  | `15/10/2026` | 2 |
  | `2026-10-5` | 2 |
  | `today` | 2 |
- **Steps:**
  1. For each value: `actiontrack --db <tmp>/at.db --today <value> list`.
- **Expected:** exit 2 for every row; usage message mentions `--today`; no item rows printed.
- **Automation:** tests/cli/test_cli.py::test_invalid_today_flag_exits_2
- **Status:** Ready

### TC-CLI-084: Invalid ACTIONTRACK_TODAY → usage error exit 2
- **REQ:** REQ-11.2
- **Rule:** C-2, C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; env `ACTIONTRACK_TODAY=15/10/2026`; no `--today` flag.
- **Test data:** `ACTIONTRACK_TODAY=15/10/2026`
- **Steps:**
  1. `actiontrack --db <tmp>/at.db list`.
- **Expected:** exit 2; no item rows printed.
- **Automation:** tests/cli/test_cli.py::test_invalid_env_today_exits_2
- **Status:** Ready

### TC-CLI-085: Invalid ACTIONTRACK_TODAY combined with a valid `--today`
- **REQ:** REQ-11.2
- **Rule:** C-2
- **Type:** Edge
- **Priority:** P3
- **Level:** CLI
- **Preconditions:** `DB_F`; env `ACTIONTRACK_TODAY=garbage`.
- **Test data:** `--today 2026-10-15`
- **Steps:**
  1. `actiontrack --db <tmp>/at.db --today 2026-10-15 list --json`.
- **Expected:** Spec gap: C-2 says flag > env and that an invalid env value is a usage error (exit 2), but not whether the env value is still validated when the flag wins (exit 0 vs exit 2).
- **Automation:** tests/cli/test_cli.py::test_invalid_env_today_with_valid_flag
- **Status:** Blocked – spec gap

### TC-CLI-086: Same inputs and pinned `--today` → byte-identical outputs across fresh runs
- **REQ:** REQ-12.3
- **Rule:** C-7
- **Type:** Idempotency
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** Two empty dirs `<tmp>/r1`, `<tmp>/r2`; `PEOPLE_P` copied into both.
- **Test data:** sequence `ingest FIX`, `list --json`, `list`, `followup "Priya Nair"` with `--today 2026-10-15`, `COLUMNS=200`
- **Steps:**
  1. Run the sequence against `<tmp>/r1/at.db` with `--people <tmp>/r1/people.yaml`.
  2. Run it against `<tmp>/r2/at.db` with `--people <tmp>/r2/people.yaml`.
  3. Compare outputs and the two `drafts/priya-nair.json` files.
- **Expected:** all exits identical (0); `list --json`, `list` and the followup preview (excluding the `Draft written to` path line) byte-identical; the draft JSON files byte-identical; the ingest summary identical except the folder path is the same in both.
- **Automation:** tests/cli/test_cli.py::test_outputs_deterministic_across_fresh_runs
- **Status:** Ready

### TC-CLI-087: Output does not depend on the system clock when `--today` is given
- **REQ:** REQ-12.3
- **Rule:** C-7
- **Type:** Idempotency
- **Priority:** P2
- **Level:** CLI
- **Preconditions:** `DB_F`; the clock passed to `load_settings` by the CLI monkeypatched to return 2030-01-01.
- **Test data:** `--today 2026-10-15`
- **Steps:**
  1. `AT list --json` with the real clock → A.
  2. `AT list --json` with the patched clock → B.
- **Expected:** A == B; "reconcile September ledger" has status `open` in both (would be `overdue` if 2030-01-01 leaked in).
- **Automation:** tests/cli/test_cli.py::test_output_independent_of_system_clock
- **Status:** Ready

### TC-CLI-088: Unexpected exception → `Error: unexpected failure: <exc>` exit 1, traceback only with ACTIONTRACK_DEBUG=1
- **REQ:** REQ-7.7
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F`; `Store.all_items` monkeypatched to raise `RuntimeError("boom")`.
- **Test data:**
  | ACTIONTRACK_DEBUG | Exit | stderr |
  |---|---|---|
  | unset | 1 | contains `Error: unexpected failure: boom`; no `Traceback` |
  | `1` | 1 | contains `Error: unexpected failure: boom` and `Traceback (most recent call last)` |
- **Steps:**
  1. For each row: `AT list`.
- **Expected:** exit and stderr per row.
- **Automation:** tests/cli/test_cli.py::test_unexpected_exception_exit_1_traceback_only_in_debug
- **Status:** Ready

### TC-CLI-089: ActionTrackError subclasses map to `Error: <message>` on stderr, exit 1
- **REQ:** REQ-8.2, REQ-9.3, REQ-7.4, REQ-11.1
- **Rule:** C-5
- **Type:** Negative
- **Priority:** P1
- **Level:** CLI
- **Preconditions:** `DB_F` unless stated; `<tmp>/v99.db` = SQLite file with `PRAGMA user_version=99`; `<tmp>/bad.yaml` = `people: [unclosed`.
- **Test data:**
  | Exception | Command | stderr |
  |---|---|---|
  | FolderNotFound | `AT ingest <tmp>/nope` | starts `Error: ` |
  | ItemNotFound | `AT done 9999` | starts `Error: ` |
  | UnknownOwner | `AT list --owner Zed` | `Error: No owner matches 'Zed'` |
  | AmbiguousOwnerArg | `AT assign 1 Priya` | starts `Error: `, contains `Priya Nair`, `Priya Shah` |
  | ConfigError | `actiontrack --db <tmp>/at.db --people <tmp>/bad.yaml --today 2026-10-15 followup "Priya Nair"` | starts `Error: ` |
  | StoreError | `actiontrack --db <tmp>/v99.db --today 2026-10-15 list` | `Error: unsupported database version` |
- **Steps:**
  1. Run each row.
- **Expected:** exit 1 for every row; stderr per table; no `Traceback` in stderr; usage text (`Usage:`) not printed.
- **Automation:** tests/cli/test_cli.py::test_action_track_errors_map_to_exit_1
- **Status:** Ready

## Spec gaps
- TC-CLI-058: followup spec F-6 fixes the line `Draft written to .actiontrack/drafts/<slug>.json`, but cli spec C-2 puts drafts in `<db parent>/drafts`. When `--db`/`ACTIONTRACK_DB` points elsewhere, what path is printed (actual path? absolute or relative to cwd?) — question for requirements.md / followup spec F-6.
- TC-CLI-060: Do warnings (MISSING_EMAIL, ingest warnings) go to stdout or stderr? C-6 says all output goes through a single rich Console, which suggests stdout, but C-5 sends errors to stderr — question for cli spec C-6.
- TC-CLI-063: In the followup "Needs owner confirmation" block, what is the line order (id? due?) and how are candidates rendered (`Priya Nair, Priya Shah`?) — question for followup spec F-6.
- TC-CLI-082: Is a people.yaml entry without `email` (or an empty people.yaml file) a schema error (ConfigError, exit 1) or treated as "no email" (empty To + warning per REQ-10.4)? — question for REQ-11.1 / cli spec C-3.
- TC-CLI-085: When `--today` is valid but `ACTIONTRACK_TODAY` is invalid, is the env value still validated (exit 2) or ignored because the flag wins (exit 0)? — question for REQ-11.2 / cli spec C-2.
- Informational (cases are Ready, asserting only the `Error: ` prefix): the exact messages of FolderNotFound, ItemNotFound, AmbiguousOwnerArg and ConfigError are not fixed by any spec; only UnknownOwner (`No owner matches '<arg>'`) and StoreError (`unsupported database version`) are.
