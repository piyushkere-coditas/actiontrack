# Test cases — ingest

Module: `ingest` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated
Implements: REQ-2.2, REQ-2.4, REQ-2.5, REQ-3.1, REQ-5.10, REQ-5.11, REQ-6.1, REQ-12.1

Conventions used by every case below:
- `FIX` = `tests/fixtures/notes/` (read-only; integration cases copy it to `tmp_path` only where a case says so).
- `store` = `Store.open(tmp_path / "at.db")` (fresh, empty DB) unless the case says otherwise.
- `run_ingest(folder, store)` is the call under test; `S` = the returned `IngestSummary`.
- `R9` = the fixture roster {Anita Desai, Karan Joshi, Lena Fischer, Meera Iyer, Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Sam Okafor}.
- Item assertions read `store.all_items()` and locate an item by (owner display, normalized task).
- Synthetic unit notes: line 1 `# Meeting: <stem>`, line 2 `Date: …`, line 3 `Attendees: …` when given; checkbox lines follow directly (so they start at line 4, or line 3 when there is no Attendees line).
- "Ingest is clock-independent": no case depends on the system date; `today = 2026-10-15` matters only for display status.

## Coverage map
| Item | Covered by |
|---|---|
| REQ-2.2 | TC-ING-001, TC-ING-037, TC-ING-038, TC-ING-039 |
| REQ-2.4 | TC-ING-001, TC-ING-031, TC-ING-032, TC-ING-033 |
| REQ-2.5 | TC-ING-037, TC-ING-038 |
| REQ-3.1 | TC-ING-005, TC-ING-009, TC-ING-013, TC-ING-042, TC-ING-043, TC-ING-044, TC-ING-045 |
| REQ-5.10 | TC-ING-001, TC-ING-002, TC-ING-003, TC-ING-004, TC-ING-006, TC-ING-039, TC-ING-040, TC-ING-058, TC-ING-059 |
| REQ-5.11 | TC-ING-001, TC-ING-041 |
| REQ-6.1 | TC-ING-001, TC-ING-031, TC-ING-034, TC-ING-035 |
| REQ-12.1 | TC-ING-011 |
| Rule I-1 Folder scan | TC-ING-029, TC-ING-030, TC-ING-031, TC-ING-032, TC-ING-033, TC-ING-034, TC-ING-035, TC-ING-036 |
| Rule I-2 Pass 1 parse | TC-ING-001, TC-ING-037, TC-ING-038, TC-ING-039, TC-ING-040 |
| Rule I-3 Roster | TC-ING-005, TC-ING-009, TC-ING-013, TC-ING-042, TC-ING-043, TC-ING-044, TC-ING-045 |
| Rule I-4 Pass 2 resolve and store | TC-ING-046 … TC-ING-057 |
| Rule I-5 Summary | TC-ING-001, TC-ING-002, TC-ING-003, TC-ING-004, TC-ING-058, TC-ING-059 |
| §11 row: 2026-09-09-notes-final-v2.md empty → skipped | TC-ING-001 |
| §11 row: scratch.md binary/NUL → skipped | TC-ING-001 |
| §11 row: untitled.md no header → skipped | TC-ING-001 |
| §11 row: 2026-10-03-sales-pipeline.md `Date: sometime last week` → skipped | TC-ING-001 |
| §11 row: 2026-09-19-offsite-draft.txt → ignored | TC-ING-001, TC-ING-036 |
| §11 row: 2026-09-23-standup.md no attendees; Sam → Sam Okafor; Rahul ambiguous | TC-ING-013 |
| §11 row: 2026-09-09-qa-standup.md `9 September 2026` | TC-ING-014 |
| §11 row: 2026-09-14-onboarding-flow-design.md `Monday, 14 September 2026` | TC-ING-014 |
| §11 row: 2026-09-16-standup.md, 2026-09-30-standup.md YAML frontmatter | TC-ING-015 |
| §11 row: 2026-10-02-finance-sync.md CRLF, `[X]`, `*`/`+`, "by 10% — proposal by …" | TC-ING-016 |
| §11 row: 09-01/09-08/09-15 quote-portal "send (the) revised quote to Acme" → one item, Priya Nair, done | TC-ING-017 |
| §11 row: 09-01/09-15/09-22 "Sam to confirm cloud budget with finance" → due by later mention, done | TC-ING-018 |
| §11 row: 09-15/09-22 "Anita to share updated wireframes by Thursday" → due 2026-09-24 | TC-ING-019 |
| §11 row: 09-01 vs 09-15 "share first wireframes" vs "share updated wireframes" → two items | TC-ING-020 |
| §11 row: 2026-09-17-billing-migration-sync.md "Priya to sign off…" → ambiguous | TC-ING-021 |
| §11 row: 2026-09-29-billing-cutover-planning.md `Priya S.` / `Priya N.` | TC-ING-022 |
| §11 row: 2026-09-30-q4-offsite.md (outside section, nested, `*`/`+`, ambiguous, Everyone, table, ACTION) | TC-ING-023, TC-ING-024 |
| §11 row: 2026-10-07-standup.md "Rahul to review…" → ambiguous | TC-ING-025 |
| §11 row: 2026-09-18-design-review.md `@anita:`, `Anita & Rahul`, `Lena (with Priya)`, Everyone, TBD, "before the next review" | TC-ING-026 |
| §11 row: 2026-09-10-acme-renewal-prep.md "Someone to update the CRM notes" → unassigned | TC-ING-027 |
| §11 row: 2026-10-01-quote-portal-weekly.md "Team to decide on the launch date" → unassigned | TC-ING-027 |
| §11 row: 2026-09-21-incident-review.md blockquoted checkbox ignored | TC-ING-028 |
| §11 row: 2026-10-09-security-review.md fence + HTML comment ignored | TC-ING-028 |
| §11 row: 09-29/10-08 billing "Karan to freeze invoice edits from 9 Oct" → one item, due 2026-10-09 | TC-ING-022 |
| §11 row: 2026-10-14-acme-renewal-wrapup.md "…for November" → no due | TC-ING-027 |
| §11 footer: all other fixtures parse with no warnings except unparseable by/before | TC-ING-002 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 9 | | P1 | 34 |
| Positive | 26 | | P2 | 21 |
| Negative | 10 | | P3 | 5 |
| Edge | 6 | | | |
| Boundary | 2 | | | |
| Idempotency | 3 | | | |
| State | 1 | | | |
| Safety | 3 | | | |
| **Total** | **60** | | **Total** | **60** |

## Area: Business flow — ingest the full fixture folder

### TC-ING-001: Full fixture folder ingests 31 notes, skips 4 with exact reasons, ignores 1, exits 0
- **REQ:** REQ-6.1, REQ-2.2, REQ-2.4, REQ-5.10, REQ-5.11
- **Rule:** I-1, I-2, I-5
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Empty DB at `tmp_path/at.db`.
- **Test data:** folder `FIX` (35 `.md` + 1 `.txt`, no subfolders). Expected skipped list (sorted by file, reason strings fixed by note_parser P-1):
  | file | reason |
  |---|---|
  | 2026-09-09-notes-final-v2.md | `empty file` |
  | 2026-10-03-sales-pipeline.md | `unparseable meeting date: 'sometime last week'` |
  | scratch.md | `binary content` |
  | untitled.md | `no header` |
- **Steps:**
  1. `S = run_ingest(FIX, store)`.
- **Expected:** `S.notes_parsed == 31`; `S.skipped` equals the table above, in that order (exactly 4 entries); `S.ignored == 1` (`2026-09-19-offsite-draft.txt`); `S.exit_code == 0`; no exception raised; no item has a mention whose file is one of the 4 skipped files or the `.txt` file (e.g. no item for "Book the venue", "chase Orbit Labs", "chase the vendor").
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_folder_parsed_skipped_ignored_counts
- **Status:** Ready

### TC-ING-002: Full fixture ingest emits exactly the expected 11 warnings, sorted, with file:line
- **REQ:** REQ-5.10, REQ-2.3, REQ-1.8, REQ-3.2, REQ-4.5
- **Rule:** I-2, I-4, I-5
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Empty DB.
- **Test data:** folder `FIX`. Expected `S.warnings` (sorted by (file, line or 0, code)):
  | # | file | line | code | message (where spec fixes it) |
  |---|---|---|---|---|
  | 1 | 2026-09-03-billing-migration-sync.md | 12 | unparsed-due | `could not read due date 'before cutover'` |
  | 2 | 2026-09-17-billing-migration-sync.md | 9 | ambiguous-owner | `'Priya' could be Priya Nair, Priya Shah` |
  | 3 | 2026-09-18-design-review.md | 14 | unparsed-due | `could not read due date 'before the next review'` |
  | 4 | 2026-09-23-standup.md | None | missing-attendees | (not fixed) |
  | 5 | 2026-09-23-standup.md | 8 | ambiguous-owner | `'Rahul' could be Rahul Mehta, Rahul Verma` |
  | 6 | 2026-09-30-q4-offsite.md | 16 | ambiguous-owner | `'Priya' could be Priya Nair, Priya Shah` |
  | 7 | 2026-09-30-q4-offsite.md | 17 | ambiguous-owner | `'Rahul' could be Rahul Mehta, Rahul Verma` |
  | 8 | 2026-09-30-q4-offsite.md | 22 | table-row-task | (not fixed) |
  | 9 | 2026-09-30-q4-offsite.md | 24 | action-line | (not fixed) |
  | 10 | 2026-10-07-standup.md | 9 | ambiguous-owner | `'Rahul' could be Rahul Mehta, Rahul Verma` |
  | 11 | 2026-10-08-billing-go-no-go.md | 9 | ambiguous-owner | `'Priya' could be Priya Nair, Priya Shah` |
- **Steps:**
  1. `S = run_ingest(FIX, store)`.
  2. Compare `[(w.file, w.line, w.code) for w in S.warnings]` with the table; compare messages for rows where the message is fixed.
- **Expected:** exactly the 11 warnings above in that order; zero `owner-not-in-roster` warnings; no warning for any other fixture file (§11 footer), in particular none for `2026-09-29-billing-cutover-planning.md:11` ("schedule cutover for Saturday 10 Oct", no marker) or `2026-10-13-quote-portal-weekly.md:12` ("follow up on the demo", `on` is not a warning marker).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_folder_warnings_exact_and_sorted
- **Status:** Ready

### TC-ING-003: Full fixture ingest item tallies are internally consistent
- **REQ:** REQ-5.10, REQ-5.9
- **Rule:** I-4, I-5
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Empty DB.
- **Test data:** folder `FIX`. The 31 parsed notes contain 113 checkbox items; `2026-09-18-design-review.md:12` (`Anita & Rahul`) yields 2 ParsedItems ⇒ 114 upserts.
- **Steps:**
  1. `S = run_ingest(FIX, store)`.
  2. `items = store.all_items()`.
- **Expected:** `S.items_new + S.duplicate_mentions + S.already_seen == 114`; `S.already_seen == 0`; `len(items) == S.items_new`; `sum(len(i.mentions) for i in items) == 114`; `0 <= S.items_updated <= S.duplicate_mentions`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_folder_item_tallies_consistent
- **Status:** Ready

### TC-ING-004: Full fixture ingest pinned item counts (91 new, 20 updated, 23 duplicate)
- **REQ:** REQ-5.10
- **Rule:** I-5
- **Type:** Flow
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Empty DB.
- **Test data:** folder `FIX`. QA derivation from spec rules: 18 duplicate groups merge 23 mentions; 20 of those merges change due/status (see Spec gaps).
- **Steps:**
  1. `S = run_ingest(FIX, store)`.
- **Expected:** `S.items_new == 91`, `S.items_updated == 20`, `S.duplicate_mentions == 23`, `S.already_seen == 0`. Spec I-5 shows 97/12/18 as illustrative only and plan step I8 pins them later — blocked until the values are confirmed in the spec.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_folder_pinned_item_counts
- **Status:** Blocked – spec gap

### TC-ING-005: Roster after fixture ingest holds exactly the 9 attendees of parsed notes
- **REQ:** REQ-3.1
- **Rule:** I-3
- **Type:** Flow
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Empty DB.
- **Test data:** folder `FIX`; expected roster `R9`.
- **Steps:**
  1. `run_ingest(FIX, store)`.
  2. `store.roster()`.
- **Expected:** `store.roster() == R9` (9 names; no name from skipped notes or the `.txt` file adds anything new).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_roster_persisted
- **Status:** Ready

## Area: Business flow — re-ingest and later folders

### TC-ING-006: Second ingest of the unchanged fixture folder is idempotent
- **REQ:** REQ-5.9, REQ-5.10, REQ-5.11
- **Rule:** I-4, I-5
- **Type:** Idempotency
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `S1 = run_ingest(FIX, store)` already done; `before = store.all_items()`.
- **Test data:** folder `FIX`, same DB.
- **Steps:**
  1. `S2 = run_ingest(FIX, store)`.
  2. `after = store.all_items()`.
- **Expected:** `S2.items_new == 0`, `S2.items_updated == 0`, `S2.duplicate_mentions == 0`, `S2.already_seen == S1.items_new + S1.duplicate_mentions` (= 114); `S2.notes_parsed == 31`, `len(S2.skipped) == 4` with the same reasons as TC-ING-001, `S2.ignored == 1`, `S2.exit_code == 0`; `after == before` (same ids, owners, tasks, due, due_raw, status, mentions); `S2.warnings == S1.warnings` (warnings are computed before upsert).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_reingest_same_folder_is_idempotent
- **Status:** Ready

### TC-ING-007: Item closed with `done` stays done after re-ingest
- **REQ:** REQ-5.8, REQ-5.9
- **Rule:** I-4
- **Type:** State
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done; item X = Karan Joshi "freeze invoice edits" (open, due 2026-10-09); `store.mark_done(X.id)` returned True.
- **Test data:** folder `FIX`, same DB.
- **Steps:**
  1. `S2 = run_ingest(FIX, store)`.
  2. `store.get(X.id)`.
- **Expected:** item X status `done`, closed_by `cli`, still 2 mentions; `S2.items_updated == 0`, `S2.items_new == 0`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_reingest_keeps_cli_done_item_done
- **Status:** Ready

### TC-ING-008: Re-ingest after adding one new note only processes the new mentions
- **REQ:** REQ-6.1, REQ-5.9, REQ-5.10
- **Rule:** I-4, I-5
- **Type:** Flow
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `F` = copy of all `.md` files of `FIX` into `tmp_path/notes`; `S1 = run_ingest(F, store)`.
- **Test data:** new file `F/2026-10-16-standup.md`:
  ```
  # Meeting: Team standup
  Date: 2026-10-16
  Attendees: Sam Okafor, Meera Iyer
  - [x] Sam to set up uptime monitoring
  - [ ] Meera to send the renewal contract by Monday
  ```
- **Steps:**
  1. Write the new file.
  2. `S2 = run_ingest(F, store)`.
- **Expected:** `S2.notes_parsed == 32`; `S2.already_seen == 114`; `S2.items_new == 1` (Meera Iyer "send the renewal contract", due 2026-10-19); `S2.duplicate_mentions == 1` and `S2.items_updated == 1` (Sam Okafor "set up uptime monitoring", first seen 2026-10-06:11, now `done`, closed_by `note`).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_reingest_with_added_note_counts_only_new_mentions
- **Status:** Ready

### TC-ING-009: Ingesting a second folder later uses the roster and items from the earlier run
- **REQ:** REQ-3.1, REQ-6.1, REQ-5.10, REQ-5.6, REQ-5.7
- **Rule:** I-3, I-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `SEP` = copy of the 21 `FIX/2026-09-*.md` files; `OCT` = copy of the 12 `FIX/2026-10-*.md` files (both in `tmp_path`); empty DB.
- **Test data:** run 1 = `SEP`, run 2 = `OCT`, same DB; reference = a separate DB loaded with `run_ingest(FIX, ref_store)`.
- **Steps:**
  1. `S1 = run_ingest(SEP, store)`.
  2. `S2 = run_ingest(OCT, store)`.
  3. Compare `store.all_items()` with `ref_store.all_items()` keyed by (owner key, normalized task).
- **Expected:** `S1.notes_parsed == 20`, `S1.skipped == [("2026-09-09-notes-final-v2.md", "empty file")]`, `S1.ignored == 0`; `S2.notes_parsed == 11`, `S2.skipped == [("2026-10-03-sales-pipeline.md", "unparseable meeting date: 'sometime last week'")]`, `S2.ignored == 0`, `S2.already_seen == 0`; `S2.duplicate_mentions >= 1` (e.g. Rahul Mehta "deploy the beta to staging" from 10-06, 10-13 and Karan "freeze invoice edits" from 10-08 merge into run-1/run-2 items); the set of keys and, per key, due, due_raw, status and mention set equal the reference DB; `store.roster() == R9`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_second_folder_later_matches_single_ingest
- **Status:** Ready

### TC-ING-010: Ingesting the October folder before the September folder gives the same final due/status per item
- **REQ:** REQ-12.3, REQ-5.6, REQ-5.7, REQ-3.1
- **Rule:** I-3, I-4
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `SEP`, `OCT` as in TC-ING-009; empty DB; reference DB as in TC-ING-009.
- **Test data:** run 1 = `OCT`, run 2 = `SEP`.
- **Steps:**
  1. `run_ingest(OCT, store)`; `run_ingest(SEP, store)`.
  2. Compare with the reference keyed by (owner key, normalized task).
- **Expected:** same set of keys; per key equal due, due_raw, status and set of mentions (file, line). Examples: Priya Nair "send revised quote to acme" due 2026-09-11, done; Rahul Mehta "deploy beta to staging" due 2026-10-07, done; ambiguous `Rahul` "rebase feature branch" (2026-09-23-standup.md) candidates [Rahul Mehta, Rahul Verma]. Item ids and display task text may differ from the reference (not asserted).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_reverse_folder_order_same_final_state
- **Status:** Ready

### TC-ING-011: Ingesting the 36 fixture files takes under 2 seconds
- **REQ:** REQ-12.1
- **Rule:** —
- **Type:** Positive
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Empty DB on `tmp_path`.
- **Test data:** folder `FIX` (36 files).
- **Steps:**
  1. `t0 = time.perf_counter()`; `run_ingest(FIX, store)`; `dt = time.perf_counter() - t0`.
- **Expected:** `dt < 2.0` seconds (loose assert, per spec Tests).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_fixture_ingest_under_two_seconds
- **Status:** Ready

### TC-ING-012: Two ingests into two fresh DBs produce identical results (determinism)
- **REQ:** REQ-12.3, REQ-5.10
- **Rule:** I-5
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Two empty DBs `a.db`, `b.db`.
- **Test data:** folder `FIX`; run B with `ACTIONTRACK_TODAY=2030-01-01` set and the system clock irrelevant.
- **Steps:**
  1. `Sa = run_ingest(FIX, store_a)`; `Sb = run_ingest(FIX, store_b)` (env var set for B only).
- **Expected:** `Sa == Sb` field by field (counts, skipped, warnings in the same order); `store_a.all_items() == store_b.all_items()` (same ids, due dates computed from meeting dates, not today).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_ingest_is_deterministic_and_clock_independent
- **Status:** Ready

## Area: Fixture matrix (requirements §11) asserted on resulting items

### TC-ING-013: Note without attendees is ingested with a warning; Sam → Sam Okafor, Rahul → ambiguous
- **REQ:** REQ-2.3, REQ-3.1, REQ-3.2
- **Rule:** I-3, I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done on an empty DB.
- **Test data:** `2026-09-23-standup.md` (Date 2026-09-23, no `Attendees:` line). Line 8 `- [ ] Rahul to rebase the feature branch by Thursday`; line 9 `- [ ] Sam to rotate the staging credentials`.
- **Steps:**
  1. Find the items whose only mention is in `2026-09-23-standup.md`.
- **Expected:** the note counts in `notes_parsed`; warning `missing-attendees` (line None) for the file; item line 8: owner status `ambiguous`, raw `Rahul`, candidates [Rahul Mehta, Rahul Verma], task `rebase the feature branch`, due 2026-09-24, status open, warning `ambiguous-owner` at :8; item line 9: owner `Sam Okafor` (resolved, from roster), task `rotate the staging credentials`, due None, no warning for line 9.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_note_without_attendees_resolves_from_roster
- **Status:** Ready

### TC-ING-014: Notes with `9 September 2026` and `Monday, 14 September 2026` dates are parsed and anchor due dates
- **REQ:** REQ-1.4, REQ-6.1
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:**
  | file:line | owner | task | due | status (final) |
  |---|---|---|---|---|
  | 2026-09-09-qa-standup.md:9 | Karan Joshi | send the vendor invoice list | 2026-09-11 | open |
  | 2026-09-09-qa-standup.md:10 | Priya Shah | set up the test data | None | open |
  | 2026-09-14-onboarding-flow-design.md:10 | Priya Shah | write acceptance tests for the signup flow | 2026-09-18 | done (2026-09-24:10 `[x]`) |
  | 2026-09-14-onboarding-flow-design.md:11 | Rahul Verma | estimate the SSO work | 2026-09-28 (from 2026-09-24:12 "by Monday") | open |
- **Steps:**
  1. Locate each item by its first mention file:line.
- **Expected:** values per row; mention meeting_date = 2026-09-09 and 2026-09-14 respectively; meeting titles `QA and billing standup` and `Onboarding flow design`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_alternative_meeting_date_forms_parsed
- **Status:** Ready

### TC-ING-015: YAML frontmatter notes are parsed and their items stored
- **REQ:** REQ-1.2, REQ-6.1
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:**
  | file:line | owner | task | due | status (final) |
  |---|---|---|---|---|
  | 2026-09-16-standup.md:11 | Lena Fischer | draft the case study outline | 2026-09-21 | open |
  | 2026-09-16-standup.md:12 | Meera Iyer | update the pipeline sheet | 2026-09-18 | open |
  | 2026-09-30-standup.md:11 | Karan Joshi | approve the Q4 cloud spend | 2026-10-02 | done (2026-10-02-finance-sync.md:9 `[X]`) |
  | 2026-09-30-standup.md:12 | Priya Nair | share the Q4 roadmap draft | 2026-10-02 | open |
- **Steps:**
  1. Locate each item by its first mention file:line.
- **Expected:** values per row; mention meeting_title `Team standup` for both files; no warnings for either file.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_frontmatter_notes_parsed
- **Status:** Ready

### TC-ING-016: CRLF finance-sync note with `[X]`, `*`/`+` bullets and "by 10% — proposal by …"
- **REQ:** REQ-1.3, REQ-1.5, REQ-1.6, REQ-4.1, REQ-4.7
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-10-02-finance-sync.md` (CRLF, Date 2026-10-02 Fri):
  | line | line text | owner | task | due | status |
  |---|---|---|---|---|---|
  | 9 | `- [X] Karan to approve the Q4 cloud spend` | Karan Joshi | (merged into 09-30 standup item) | 2026-10-02 | done |
  | 10 | `* [ ] Sam to cut cloud costs by 10% — proposal by 2026-10-09` | Sam Okafor | `cut cloud costs by 10% — proposal` | 2026-10-09 | open |
  | 11 | `+ [ ] Meera to share the Q4 pipeline forecast by Wednesday` | Meera Iyer | `share the Q4 pipeline forecast` | 2026-10-07 | open |
  | 12 | `- [ ] Karan to prepare the board finance slide by 12 Oct` | Karan Joshi | `prepare the board finance slide` | 2026-10-12 | open |
- **Steps:**
  1. Locate the items with a mention in `2026-10-02-finance-sync.md`.
- **Expected:** values per row; no task, mention line_text or due_raw contains `\r`; the `[X]` mention has checked = True; no warnings for the file.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_finance_sync_crlf_bullets_and_percent_due
- **Status:** Ready

### TC-ING-017: "send (the) revised quote to Acme" across three meetings is one Priya Nair item, done
- **REQ:** REQ-5.4, REQ-5.5, REQ-5.6, REQ-5.7, REQ-3.2
- **Rule:** I-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-09-01-quote-portal-kickoff.md:9` `- [ ] Priya to send the revised quote to Acme by Friday`; `2026-09-08-quote-portal-weekly.md:9` `- [ ] Priya N. to send revised quote to Acme — by Friday`; `2026-09-15-quote-portal-weekly.md:9` `- [x] Priya to send the revised quote to Acme`.
- **Steps:**
  1. Select items owned by Priya Nair whose normalized key is `send revised quote to acme`.
- **Expected:** exactly 1 item; owner `Priya Nair` (resolved); task `send the revised quote to Acme`; 3 mentions in order 09-01:9, 09-08:9, 09-15:9; due 2026-09-11 (latest mention with a due: 09-08 "by Friday"); status `done`, closed_by `note`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_revised_quote_three_mentions_one_done_item
- **Status:** Ready

### TC-ING-018: "Sam to confirm cloud budget with finance" gets its due from a later mention and is done
- **REQ:** REQ-5.6, REQ-5.7
- **Rule:** I-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** 09-01:12 `Sam to confirm cloud budget with finance` (no due); 09-15:11 `… by Friday` (M = 2026-09-15 Tue); 09-22:10 `- [x] Sam to confirm cloud budget with finance`.
- **Steps:**
  1. Select the Sam Okafor item with key `confirm cloud budget with finance`.
- **Expected:** exactly 1 item; 3 mentions; due 2026-09-18; due_raw None; status `done`, closed_by `note`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_cloud_budget_due_from_later_mention_then_done
- **Status:** Ready

### TC-ING-019: "Anita to share updated wireframes by Thursday" takes the latest due 2026-09-24
- **REQ:** REQ-5.6
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** 2026-09-15-quote-portal-weekly.md:10 (M Tue → 2026-09-17); 2026-09-22-quote-portal-weekly.md:9 (M Tue 2026-09-22 → 2026-09-24).
- **Steps:**
  1. Select the Anita Desai item with key `share updated wireframes`.
- **Expected:** exactly 1 item; 2 mentions (09-15:10, 09-22:9); due 2026-09-24; status open (display `overdue` for today = 2026-10-15).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_updated_wireframes_latest_due_wins
- **Status:** Ready

### TC-ING-020: "share first wireframes" and "share updated wireframes" stay two items
- **REQ:** REQ-5.5
- **Rule:** I-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** 2026-09-01-quote-portal-kickoff.md:11 `Anita to share first wireframes by Thursday`; 2026-09-15-quote-portal-weekly.md:10 `Anita to share updated wireframes by Thursday`.
- **Steps:**
  1. Select Anita Desai items whose task contains `wireframes`.
- **Expected:** exactly 2 items: `share first wireframes` (1 mention, due 2026-09-03, open) and `share updated wireframes` (2 mentions, due 2026-09-24, open).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_first_and_updated_wireframes_are_separate
- **Status:** Ready

### TC-ING-021: "Priya to sign off the cutover checklist" with both Priyas attending is ambiguous
- **REQ:** REQ-3.2
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** 2026-09-17-billing-migration-sync.md:9 `- [ ] Priya to sign off the cutover checklist by Monday` (attendees include Priya Shah and Priya Nair; M = 2026-09-17 Thu).
- **Steps:**
  1. Select the item with key `sign off cutover checklist`.
- **Expected:** owner status `ambiguous`, raw `Priya`, candidates [Priya Nair, Priya Shah]; due 2026-09-21; status open; warning `ambiguous-owner` at `2026-09-17-billing-migration-sync.md:9`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_billing_sync_priya_ambiguous
- **Status:** Ready

### TC-ING-022: Cutover planning `Priya S.` / `Priya N.` and the "freeze invoice edits from 9 Oct" item
- **REQ:** REQ-3.2, REQ-4.1, REQ-4.7, REQ-5.5, REQ-5.7
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:**
  | mention(s) | owner | task | due | status |
  |---|---|---|---|---|
  | 2026-09-29:9 `Priya S. to run the invoice rounding tests by Thursday` | Priya Shah | run the invoice rounding tests | 2026-10-01 | open |
  | 2026-09-29:10 `Priya N. to notify customers … by 2026-10-05`; 2026-10-08:12 `[x] Priya N. to notify customers …` | Priya Nair | notify customers about the maintenance window | 2026-10-05 | done |
  | 2026-09-29:12 and 2026-10-08:11 `Karan to freeze invoice edits from 9 Oct` | Karan Joshi | freeze invoice edits | 2026-10-09 | open |
- **Steps:**
  1. Locate each item.
- **Expected:** values per row; the freeze item is exactly 1 item with 2 mentions; no ambiguous warning for 2026-09-29 lines 9–10.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_cutover_initials_and_freeze_from_date
- **Status:** Ready

### TC-ING-023: Q4 offsite items anywhere, nested and with `*`/`+` bullets, with ambiguous and unassigned owners
- **REQ:** REQ-1.5, REQ-3.2, REQ-3.3, REQ-4.7
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-09-30-q4-offsite.md` (M = 2026-09-30 Wed, 9 attendees incl. both Priyas and both Rahuls):
  | line | owner | task | due |
  |---|---|---|---|
  | 9 | Meera Iyer | finalise the Q4 sales targets | 2026-10-03 |
  | 10 (nested) | Karan Joshi | validate targets against the budget | 2026-10-05 |
  | 11 (`*`) | Lena Fischer | run the customer survey, results | 2026-10-15 |
  | 12 (`+`) | Sam Okafor | propose the on-call rotation | 2026-10-15 |
  | 16 | ambiguous `Priya` [Priya Nair, Priya Shah] | own the hiring plan for the two QA roles | None |
  | 17 | ambiguous `Rahul` [Rahul Mehta, Rahul Verma] | prepare the architecture overview | 2026-10-02 |
  | 18 | (unassigned) | submit their Q4 goals | 2026-10-07 |
- **Steps:**
  1. Select the items with a mention in `2026-09-30-q4-offsite.md`.
- **Expected:** exactly 7 items with values per row, all open; warnings `ambiguous-owner` at :16 and :17; no `ambiguous-owner` or `owner-not-in-roster` warning for line 18.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_offsite_items_owners_and_dues
- **Status:** Ready

### TC-ING-024: Q4 offsite table row and `ACTION:` line produce warnings, not items
- **REQ:** REQ-1.8, REQ-5.10
- **Rule:** I-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-09-30-q4-offsite.md:22` `| Anita | Refresh the brand kit | 2026-10-09 |`; `:24` `ACTION: Karan to circulate the offsite summary tomorrow`.
- **Steps:**
  1. Inspect `S.warnings` and `store.all_items()`.
- **Expected:** `S.warnings` contains `table-row-task` at `2026-09-30-q4-offsite.md:22` and `action-line` at `2026-09-30-q4-offsite.md:24`; no item whose task contains `brand kit` or `offsite summary`; no mention at q4-offsite lines 20–24.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_offsite_table_and_action_lines_warn_only
- **Status:** Ready

### TC-ING-025: "Rahul to review Anita's PR" with both Rahuls attending is ambiguous
- **REQ:** REQ-3.2
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-10-07-standup.md:9` `- [ ] Rahul to review Anita's PR by tomorrow` (attendees Rahul Mehta, Rahul Verma, Anita Desai; M = 2026-10-07).
- **Steps:**
  1. Select the item mentioned at 2026-10-07-standup.md:9.
- **Expected:** owner status `ambiguous`, raw `Rahul`, candidates [Rahul Mehta, Rahul Verma]; task `review Anita's PR`; due 2026-10-08; warning `ambiguous-owner` at :9 with message `'Rahul' could be Rahul Mehta, Rahul Verma`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_standup_rahul_ambiguous
- **Status:** Ready

### TC-ING-026: Design review owner forms: @handle, `&` split, `(with …)`, Everyone, TBD, unparsed due
- **REQ:** REQ-1.9, REQ-3.2, REQ-3.3, REQ-3.4, REQ-3.5, REQ-4.5
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-09-18-design-review.md` (M = 2026-09-18 Fri; attendees Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer):
  | line | owner | task | due | due_raw |
  |---|---|---|---|---|
  | 11 | Anita Desai | audit colour contrast on the dashboard | 2026-09-21 | None |
  | 12 | Anita Desai | agree on the component API | 2026-09-23 | None |
  | 12 | Rahul Mehta | agree on the component API | 2026-09-23 | None |
  | 13 | Lena Fischer | (with Priya) collect user feedback on the prototype | 2026-09-25 | None |
  | 14 | (unassigned) | review the prototype before the next review | None | before the next review |
  | 15 | (unassigned) | write the design-system changelog | None | None |
- **Steps:**
  1. Select the items with a mention in `2026-09-18-design-review.md`.
- **Expected:** exactly 6 items, values per row, all open; exactly one warning for the file: `unparsed-due` at :14, message `could not read due date 'before the next review'`; no ambiguous warning for line 12 (Rahul Mehta is the only attending Rahul).
- **Automation:** tests/integration/test_ingest_fixtures.py::test_design_review_owner_forms
- **Status:** Ready

### TC-ING-027: Unassigned placeholders and text without a due marker
- **REQ:** REQ-3.3, REQ-4.6
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:**
  | file:line | line text | owner | task | due | due_raw |
  |---|---|---|---|---|---|
  | 2026-09-10-acme-renewal-prep.md:12 | `Someone to update the CRM notes` | (unassigned) | update the CRM notes | None | None |
  | 2026-10-01-quote-portal-weekly.md:12 | `Team to decide on the launch date` | (unassigned) | decide on the launch date | None | None |
  | 2026-10-14-acme-renewal-wrapup.md:10 | `Lena to schedule the quarterly business review for November` | Lena Fischer | schedule the quarterly business review for November | None | None |
- **Steps:**
  1. Locate each item by file:line.
- **Expected:** values per row; status open; no warning for any of these lines.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_unassigned_placeholders_and_for_november
- **Status:** Ready

### TC-ING-028: Blockquoted, fenced and HTML-commented checkboxes produce no items
- **REQ:** REQ-1.7
- **Rule:** I-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** `run_ingest(FIX, store)` done.
- **Test data:** `2026-09-21-incident-review.md:9` `> - [ ] Karan to refund affected customers by Friday` (quoted) vs `:17` `- [ ] Karan to refund affected customers`; `2026-10-09-security-review.md:10` `- [ ] Owner to remediate finding by <date>` (fence) and `:13` `<!-- - [ ] Sam to buy hardware tokens … -->`.
- **Steps:**
  1. Inspect items with mentions in these two files.
- **Expected:** incident review: 4 items (lines 14–17); Karan Joshi `refund affected customers` has exactly 1 mention (line 17), due None (the quoted "by Friday" is not applied); no mention at line 9. Security review: 4 items (lines 18–21: Sam MFA due 2026-10-16, Rahul Verma patch due 2026-10-12, Priya Shah incident response due 2026-10-23, Karan revoke access `done`); no item whose task contains `remediate` or `hardware tokens`; no warnings for either file.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_quoted_fenced_commented_checkboxes_ignored
- **Status:** Ready

## Area: Folder scan (I-1)

### TC-ING-029: Missing folder raises FolderNotFound
- **REQ:** REQ-5.11
- **Rule:** I-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `tmp_path / "does-not-exist"`.
- **Steps:**
  1. `run_ingest(tmp_path / "does-not-exist", store)`.
- **Expected:** raises `FolderNotFound` (a subclass of `ActionTrackError`); `store.all_items() == []`; `store.roster() == set()`.
- **Automation:** tests/unit/test_ingest.py::test_missing_folder_raises_folder_not_found
- **Status:** Ready

### TC-ING-030: Path that is a file raises FolderNotFound
- **REQ:** REQ-5.11
- **Rule:** I-1
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `tmp_path / "note.md"`, a valid note file (header + one item).
- **Steps:**
  1. `run_ingest(tmp_path / "note.md", store)`.
- **Expected:** raises `FolderNotFound`; no items stored (the file is not ingested as a single note).
- **Automation:** tests/unit/test_ingest.py::test_file_path_raises_folder_not_found
- **Status:** Ready

### TC-ING-031: Only top-level files with a case-insensitive `.md` suffix are processed
- **REQ:** REQ-6.1, REQ-2.4
- **Rule:** I-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB. Each valid note = `# Meeting: T` / `Date: 2026-09-01` / `Attendees: Sam Okafor` / `- [ ] Sam to do <name>`.
- **Test data:** folder entries:
  | entry | kind | processed? |
  |---|---|---|
  | `a.md` | valid note | yes |
  | `B.MD` | valid note | yes |
  | `c.Md` | valid note | yes |
  | `d.markdown` | valid note text | no → ignored |
  | `e.md.bak` | valid note text | no → ignored |
  | `f.txt` | valid note text | no → ignored |
  | `sub/` | directory containing `g.md` (valid) | no → ignored (1) |
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `S.notes_parsed == 3`; `S.ignored == 4`; `S.skipped == []`; items exist for `do a`, `do B`, `do c` only; no item for `d`, `e`, `f`, `g`; `S.exit_code == 0`.
- **Automation:** tests/unit/test_ingest.py::test_only_top_level_md_case_insensitive_processed
- **Status:** Ready

### TC-ING-032: A subdirectory named `archive.md` is ignored, not parsed or skipped
- **REQ:** REQ-2.4
- **Rule:** I-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** folder with `n1.md` (valid) and directory `archive.md/` (empty).
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `S.notes_parsed == 1`; `S.ignored == 1`; `S.skipped == []` (no `unreadable:` entry for the directory).
- **Automation:** tests/unit/test_ingest.py::test_directory_with_md_suffix_is_ignored
- **Status:** Ready

### TC-ING-033: Ignored entries are never opened
- **REQ:** REQ-2.4
- **Rule:** I-1, I-2
- **Type:** Safety
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB. Monkeypatch `note_parser.parse_note` (as referenced by ingest) with a spy that records `file_name` and delegates; monkeypatch `Path.read_bytes`/`Path.open` with a spy that records paths and delegates.
- **Test data:** folder with `a.md` (valid), `x.txt` (contains NUL bytes), `y.csv`, `sub/` (with `z.md`).
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** the parser spy saw exactly `["a.md"]`; the read spy saw no path ending in `x.txt`, `y.csv` or under `sub/`; `S.ignored == 3`; `S.skipped == []`.
- **Automation:** tests/unit/test_ingest.py::test_ignored_entries_are_never_opened
- **Status:** Ready

### TC-ING-034: `.md` files are parsed in sorted file-name order
- **REQ:** REQ-6.1
- **Rule:** I-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB; parser spy as in TC-ING-033.
- **Test data:** files created in this order: `2026-09-03-c.md`, `2026-09-01-a.md`, `2026-09-02-b.md` (all lowercase names, valid notes).
- **Steps:**
  1. `run_ingest(folder, store)`.
- **Expected:** parser spy call order = `["2026-09-01-a.md", "2026-09-02-b.md", "2026-09-03-c.md"]` regardless of creation order.
- **Automation:** tests/unit/test_ingest.py::test_md_files_parsed_in_name_order
- **Status:** Ready

### TC-ING-035: Sort order for mixed-case file names
- **REQ:** REQ-6.1
- **Rule:** I-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Empty DB; parser spy.
- **Test data:** files `b.md`, `A.md`, `C.MD`.
- **Steps:**
  1. `run_ingest(folder, store)`.
- **Expected:** undefined: spec says "sorted file-name order" without fixing the collation (code-point order gives `A.md, C.MD, b.md`; case-insensitive gives `A.md, b.md, C.MD`). Also affects the order of `S.skipped` and `S.warnings`.
- **Automation:** tests/unit/test_ingest.py::test_mixed_case_file_name_order
- **Status:** Blocked – spec gap

### TC-ING-036: A folder containing only non-`.md` files ingests nothing and exits 1
- **REQ:** REQ-2.4, REQ-5.11
- **Rule:** I-1
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** a copy of `FIX/2026-09-19-offsite-draft.txt` alone in `tmp_path/only_txt/` (contains `- [ ] Book the venue`).
- **Steps:**
  1. `S = run_ingest(tmp_path / "only_txt", store)`.
- **Expected:** `S.notes_parsed == 0`; `S.ignored == 1`; `S.skipped == []`; `store.all_items() == []` (no "Book the venue" item); `S.exit_code == 1`.
- **Automation:** tests/unit/test_ingest.py::test_only_non_md_files_exit_1
- **Status:** Ready

## Area: Pass 1 — parse and skip (I-2)

### TC-ING-037: Unreadable file is skipped with "unreadable: <strerror>" and the others continue
- **REQ:** REQ-2.2, REQ-2.5
- **Rule:** I-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB. Monkeypatch the file read used by ingest so that reading `b.md` raises `PermissionError(13, "Permission denied")`; other files read normally.
- **Test data:** `a.md`, `b.md`, `c.md` — valid notes (Date 2026-09-01, Attendees Sam Okafor, one item each `Sam to do a|b|c`).
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `S.skipped == [SkippedNote("b.md", "unreadable: Permission denied")]`; `S.notes_parsed == 2`; items `do a` and `do c` stored, no `do b`; `S.exit_code == 0`; no exception escapes.
- **Automation:** tests/unit/test_ingest.py::test_unreadable_file_skipped_others_continue
- **Status:** Ready

### TC-ING-038: Parser exception skips that file with "parse error: <exc>" and the others continue
- **REQ:** REQ-2.5, REQ-2.2
- **Rule:** I-2
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB. Monkeypatch `parse_note` so that for `b.md` it raises `RuntimeError("boom")` and otherwise delegates.
- **Test data:** `a.md`, `b.md`, `c.md` as in TC-ING-037.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `S.skipped == [SkippedNote("b.md", "parse error: boom")]`; `S.notes_parsed == 2`; items `do a` and `do c` stored; `S.exit_code == 0`; no exception escapes.
- **Automation:** tests/unit/test_ingest.py::test_parser_exception_skipped_others_continue
- **Status:** Ready

### TC-ING-039: Skipped notes of every reason class are reported, sorted by file
- **REQ:** REQ-2.2, REQ-5.10
- **Rule:** I-2, I-5
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB; `zz.md` read raises `PermissionError(13, "Permission denied")`; `parse_note` raises `ValueError("bad")` for `yy.md`.
- **Test data:**
  | file | content | expected reason |
  |---|---|---|
  | `ok.md` | valid note | (parsed) |
  | `e.md` | 0 bytes | `empty file` |
  | `b.md` | `b"# Meeting: X\x00\nDate: 2026-09-01"` | `binary content` |
  | `u.md` | `b"\xff\xfe# Meeting"` (no NUL) | `not valid UTF-8` |
  | `h.md` | `- [ ] Sam to x` only | `no header` |
  | `d.md` | header with `Date: sometime last week` | `unparseable meeting date: 'sometime last week'` |
  | `yy.md` | valid note | `parse error: bad` |
  | `zz.md` | valid note | `unreadable: Permission denied` |
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `S.notes_parsed == 1`; `[(s.file, s.reason) for s in S.skipped]` equals the 7 skip rows sorted by file: b.md, d.md, e.md, h.md, u.md, yy.md, zz.md with the reasons above; `S.exit_code == 0`.
- **Automation:** tests/unit/test_ingest.py::test_skipped_notes_all_reasons_sorted_by_file
- **Status:** Ready

### TC-ING-040: Parse-time warnings of a parsed note are copied into the summary
- **REQ:** REQ-5.10, REQ-1.8, REQ-2.3
- **Rule:** I-2, I-5
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `w.md`:
  ```
  # Meeting: W                       (line 1)
  Date: 2026-09-01                   (line 2)
                                     (line 3)
  ## Notes                           (line 4)
  | Owner | Task |                   (line 5)
  |---|---|                          (line 6)
  | Sam | write docs |               (line 7)
  ACTION: Sam to ship it             (line 8)
  ```
  (no `Attendees:` line; the parenthesised line numbers are not file content)
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `[(w.file, w.line, w.code) for w in S.warnings] == [("w.md", None, missing-attendees), ("w.md", 7, table-row-task), ("w.md", 8, action-line)]`; `store.all_items() == []`; `S.notes_parsed == 1`; `S.exit_code == 0`.
- **Automation:** tests/unit/test_ingest.py::test_parse_warnings_copied_into_summary
- **Status:** Ready

## Area: Exit code (REQ-5.11)

### TC-ING-041: exit_code is 0 iff at least one note parsed
- **REQ:** REQ-5.11
- **Rule:** I-5
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB per row.
- **Test data:**
  | # | folder contents | notes_parsed | exit_code |
  |---|---|---|---|
  | 1 | empty folder | 0 | 1 |
  | 2 | `e.md` (empty), `h.md` (no header), `d.md` (bad date) | 0 | 1 |
  | 3 | row 2 + `ok.md` (valid, zero checkboxes) | 1 | 0 |
  | 4 | row 2 + `ok.md` (valid, one item) | 1 | 0 |
  | 5 | `x.txt` and `sub/` only | 0 | 1 |
- **Steps:**
  1. `S = run_ingest(folder, store)` for each row.
- **Expected:** `S.notes_parsed` and `S.exit_code` per row; row 1 also `S.skipped == []`, `S.ignored == 0`; row 2 `len(S.skipped) == 3`; row 5 `S.ignored == 2`; no exception in any row.
- **Automation:** tests/unit/test_ingest.py::test_exit_code_zero_iff_one_note_parsed
- **Status:** Ready

## Area: Roster (I-3)

### TC-ING-042: Note without attendees resolves a first name from a note later or earlier in the same batch
- **REQ:** REQ-3.1, REQ-3.2
- **Rule:** I-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB (empty stored roster).
- **Test data:**
  | variant | `a.md` (Date 2026-09-01) | `b.md` (Date 2026-09-02) |
  |---|---|---|
  | later | no Attendees; `- [ ] Sam to rotate keys` | Attendees: Sam Okafor, Meera Iyer; `- [ ] Meera to x` |
  | earlier | Attendees: Sam Okafor, Meera Iyer; `- [ ] Meera to x` | no Attendees; `- [ ] Sam to rotate keys` |
- **Steps:**
  1. `S = run_ingest(folder, store)` for each variant.
- **Expected:** in both variants item `rotate keys` has owner `Sam Okafor` (resolved, no `raw`); no `owner-not-in-roster` warning; one `missing-attendees` warning for the note without attendees.
- **Automation:** tests/unit/test_ingest.py::test_roster_from_same_batch_earlier_or_later_note
- **Status:** Ready

### TC-ING-043: Note without attendees resolves against the roster of a previous run
- **REQ:** REQ-3.1
- **Rule:** I-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** DB already holds roster {Sam Okafor, Rahul Mehta, Rahul Verma} from `run_ingest(folder1, store)` where folder1 has one note with those attendees.
- **Test data:** folder2 `n.md`: line 1 `# Meeting: N`, line 2 `Date: 2026-09-10`, no Attendees, line 3 `- [ ] Sam to rotate keys`, line 4 `- [ ] Rahul to rebase branch`.
- **Steps:**
  1. `S = run_ingest(folder2, store)`.
- **Expected:** `rotate keys` → `Sam Okafor`; `rebase branch` → ambiguous, raw `Rahul`, candidates [Rahul Mehta, Rahul Verma]; warnings `missing-attendees` (n.md, None) and `ambiguous-owner` (n.md:4); no `owner-not-in-roster`.
- **Automation:** tests/unit/test_ingest.py::test_roster_from_previous_run
- **Status:** Ready

### TC-ING-044: Attendees of skipped notes do not join the roster
- **REQ:** REQ-3.1, REQ-2.1
- **Rule:** I-3
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `bad.md`: `# Meeting: X` / `Date: sometime last week` / `Attendees: Zed Quinn`; `good.md`: Date 2026-09-01, no Attendees, line 3 `- [ ] Zed to file the report`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `bad.md` skipped with `unparseable meeting date: 'sometime last week'`; item `file the report` owner name `Zed` (resolved, raw `Zed`); warning `owner-not-in-roster` at good.md:3 with message `'Zed' is not a known attendee`; `"Zed Quinn" not in store.roster()`.
- **Automation:** tests/unit/test_ingest.py::test_skipped_note_attendees_not_in_roster
- **Status:** Ready

### TC-ING-045: New attendee names are persisted to the store roster
- **REQ:** REQ-3.1
- **Rule:** I-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** DB roster = {Sam Okafor}.
- **Test data:** `n.md`: Date 2026-09-01, Attendees `Sam Okafor, Lena Fischer`, no checkboxes.
- **Steps:**
  1. `run_ingest(folder, store)`; close and reopen the store.
- **Expected:** reopened `store.roster() == {"Sam Okafor", "Lena Fischer"}` (persisted even though the note has no items).
- **Automation:** tests/unit/test_ingest.py::test_new_attendees_persisted_to_roster
- **Status:** Ready

## Area: Pass 2 — resolve, warn and store (I-4)

### TC-ING-046: Ambiguous owner produces an ambiguous item and an ambiguous-owner warning with file:line
- **REQ:** REQ-3.2, REQ-5.10
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-17, Attendees `Priya Nair, Priya Shah`, line 4 `- [ ] Priya to sign off the checklist by Monday`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** item owner status `ambiguous`, raw `Priya`, candidates (`Priya Nair`, `Priya Shah`), due 2026-09-21; `S.warnings == [Warning_("n.md", 4, ambiguous-owner, "'Priya' could be Priya Nair, Priya Shah")]`.
- **Automation:** tests/unit/test_ingest.py::test_ambiguous_owner_warning_with_file_line
- **Status:** Ready

### TC-ING-047: Owner not in roster is kept as written with an owner-not-in-roster warning
- **REQ:** REQ-3.2, REQ-5.10
- **Rule:** I-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-01, Attendees `Sam Okafor`, line 4 `- [ ] Bob to order pizza`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** item owner status `resolved`, name `Bob`, raw `Bob`; task `order pizza`; `S.warnings == [Warning_("n.md", 4, owner-not-in-roster, "'Bob' is not a known attendee")]`.
- **Automation:** tests/unit/test_ingest.py::test_owner_not_in_roster_warning
- **Status:** Ready

### TC-ING-048: Unparsed due phrase produces due_raw and one unparsed-due warning
- **REQ:** REQ-4.5, REQ-5.10
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-03, Attendees `Sam Okafor`, line 4 `- [ ] Sam to snapshot the production DB before cutover`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** item task `snapshot the production DB before cutover`, due None, due_raw `before cutover`; `S.warnings == [Warning_("n.md", 4, unparsed-due, "could not read due date 'before cutover'")]`.
- **Automation:** tests/unit/test_ingest.py::test_unparsed_due_warning
- **Status:** Ready

### TC-ING-049: A line split into two owners emits its unparsed-due warning once
- **REQ:** REQ-4.5, REQ-3.4, REQ-5.10
- **Rule:** I-4
- **Type:** Edge
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-18, Attendees `Anita Desai, Rahul Mehta`, line 4 `- [ ] Anita & Rahul to agree on the API before the launch`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** 2 items (Anita Desai, Rahul Mehta), each task `agree on the API before the launch`, due None, due_raw `before the launch`; exactly 1 warning: `("n.md", 4, unparsed-due, "could not read due date 'before the launch'")`.
- **Automation:** tests/unit/test_ingest.py::test_split_line_due_warning_emitted_once
- **Status:** Ready

### TC-ING-050: "Anita & Rahul" produces two items with distinct mentions; re-ingest sees both
- **REQ:** REQ-3.4, REQ-5.9, REQ-5.10
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `2026-09-18-design-review.md` copied alone into `tmp_path/one/`; line 12 = `- [ ] Anita & Rahul to agree on the component API by Wednesday`.
- **Steps:**
  1. `S1 = run_ingest(one, store)`.
  2. `S2 = run_ingest(one, store)`.
- **Expected:** after step 1: items for `Anita Desai` and `Rahul Mehta`, each task `agree on the component API`, due 2026-09-23, each with exactly 1 mention (file `2026-09-18-design-review.md`, line 12); the two stored mention line_texts differ — Anita's equals the original line, Rahul's equals the original line + ` #1`; `S1.items_new == 6`, `S1.duplicate_mentions == 0`. Step 2: `S2.already_seen == 6`, `S2.items_new == 0`, `S2.duplicate_mentions == 0`.
- **Automation:** tests/unit/test_ingest.py::test_ampersand_owner_split_distinct_mentions
- **Status:** Ready

### TC-ING-051: Three owners on one line get line_text suffixes #1 and #2
- **REQ:** REQ-3.4, REQ-5.9
- **Rule:** I-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-01, Attendees `Anita Desai, Rahul Mehta, Sam Okafor`, line 4 `- [ ] Anita & Rahul & Sam to pick a name`.
- **Steps:**
  1. `S = run_ingest(folder, store)`; then `S2 = run_ingest(folder, store)`.
- **Expected:** 3 items (Anita Desai, Rahul Mehta, Sam Okafor), task `pick a name`; mention line_texts: original, original + ` #1`, original + ` #2`; `S.items_new == 3`; `S2.already_seen == 3`, `S2.items_new == 0`.
- **Automation:** tests/unit/test_ingest.py::test_three_owner_split_suffixes
- **Status:** Ready

### TC-ING-052: Two ambiguous owners on one line give two ambiguous items and one warning each
- **REQ:** REQ-3.2, REQ-3.4
- **Rule:** I-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-30, Attendees `Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma`, line 4 `- [ ] Priya & Rahul to plan hiring`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** 2 items, both ambiguous: raw `Priya` [Priya Nair, Priya Shah] and raw `Rahul` [Rahul Mehta, Rahul Verma], task `plan hiring`; `S.warnings` = 2 `ambiguous-owner` warnings at n.md:4 with messages `'Priya' could be Priya Nair, Priya Shah` and `'Rahul' could be Rahul Mehta, Rahul Verma`.
- **Automation:** tests/unit/test_ingest.py::test_two_ambiguous_owners_one_line
- **Status:** Ready

### TC-ING-053: Placeholder owner `Everyone` gives one unassigned item and no owner warning
- **REQ:** REQ-3.3, REQ-1.10
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `n.md`: Date 2026-09-30, Attendees `Sam Okafor`; line 4 `- [ ] Everyone to submit goals by 7 Oct`; line 5 `- [ ] Book the venue`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** item 1 owner status `unassigned`, task `submit goals`, due 2026-10-07; item 2 owner status `unassigned`, task `Book the venue`, due None; `S.warnings == []`; `S.items_new == 2`.
- **Automation:** tests/unit/test_ingest.py::test_everyone_and_no_owner_unassigned
- **Status:** Ready

### TC-ING-054: Notes are upserted in (meeting_date, file) order, not file-name order
- **REQ:** REQ-5.6, REQ-12.3
- **Rule:** I-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `a.md`: Date 2026-09-10, Attendees `Sam Okafor`, `- [ ] Sam to Send The Report`, `- [ ] Sam to fix bug A`; `b.md`: Date 2026-09-01, Attendees `Sam Okafor`, `- [ ] Sam to send the report`, `- [ ] Sam to fix bug B`.
- **Steps:**
  1. `S = run_ingest(folder, store)`; `items = store.all_items()` (ordered by id).
- **Expected:** `[i.task for i in items] == ["send the report", "fix bug B", "fix bug A"]` (b.md items created first, so the merged item keeps b.md's display text and the lowest id); report item mentions = [b.md, a.md]; `S.items_new == 3`, `S.duplicate_mentions == 1`.
- **Automation:** tests/unit/test_ingest.py::test_processing_order_meeting_date_then_file
- **Status:** Ready

### TC-ING-055: Same meeting date falls back to file-name order
- **REQ:** REQ-5.6
- **Rule:** I-4
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `y.md` and `x.md`, both Date 2026-09-01, Attendees `Sam Okafor`; `y.md`: `- [ ] Sam to Ship It`; `x.md`: `- [ ] Sam to ship it`.
- **Steps:**
  1. `run_ingest(folder, store)`; `store.all_items()`.
- **Expected:** 1 item, task `ship it` (from x.md, processed first); mentions ordered [x.md, y.md].
- **Automation:** tests/unit/test_ingest.py::test_same_date_ordered_by_file_name
- **Status:** Ready

### TC-ING-056: All upserts of a run are rolled back if one upsert fails
- **REQ:** REQ-5.1, REQ-6.1
- **Rule:** I-4
- **Type:** Safety
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB. Monkeypatch `Store.upsert` to delegate for the first 2 calls and raise `sqlite3.OperationalError("disk I/O error")` on the 3rd.
- **Test data:** `n.md`: Date 2026-09-01, Attendees `Sam Okafor`, 3 items `Sam to do one|two|three`.
- **Steps:**
  1. Call `run_ingest(folder, store)` inside `pytest.raises(Exception)`.
  2. `store.all_items()` (store reopened from disk).
- **Expected:** `store.all_items() == []` (no items or mentions from the run persisted, per "one store.transaction()").
- **Automation:** tests/unit/test_ingest.py::test_failed_upsert_rolls_back_whole_run
- **Status:** Ready

### TC-ING-057: Error surface and roster state after a failed pass 2
- **REQ:** REQ-3.1, REQ-5.11
- **Rule:** I-3, I-4
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** As TC-ING-056.
- **Test data:** As TC-ING-056.
- **Steps:**
  1. Call `run_ingest(folder, store)`.
- **Expected:** undefined: the spec does not say whether the store error propagates unchanged, is wrapped (e.g. `StoreError`), or is returned as a summary; nor whether the roster names added before pass 2 are rolled back.
- **Automation:** tests/unit/test_ingest.py::test_failed_pass2_error_and_roster_state
- **Status:** Blocked – spec gap

## Area: Summary tallies and ordering (I-5)

### TC-ING-058: Outcome tallies new / updated / duplicate / already_seen are exact for a small batch
- **REQ:** REQ-5.10, REQ-5.9
- **Rule:** I-4, I-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `a.md` (Date 2026-09-01 Tue, Attendees `Sam Okafor`): `- [ ] Sam to send report`, `- [ ] Sam to fix bug by Friday`, `- [ ] Sam to call vendor`. `b.md` (Date 2026-09-08 Tue, same attendee): `- [x] Sam to send report`, `- [ ] Sam to fix bug`, `- [ ] Sam to call vendor`, `- [ ] Sam to book room`.
- **Steps:**
  1. `S1 = run_ingest(folder, store)`.
  2. `S2 = run_ingest(folder, store)`.
- **Expected:** S1: `items_new == 4`, `duplicate_mentions == 3`, `items_updated == 1` (only `send report` changed: open → done; `fix bug` keeps due 2026-09-04; `call vendor` unchanged), `already_seen == 0`. S2: `items_new == 0`, `items_updated == 0`, `duplicate_mentions == 0`, `already_seen == 7`.
- **Automation:** tests/unit/test_ingest.py::test_outcome_tallies_exact
- **Status:** Ready

### TC-ING-059: Warnings are sorted by (file, line or 0, code) across files
- **REQ:** REQ-5.10
- **Rule:** I-5
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB.
- **Test data:** `b.md` (Date 2026-09-01, Attendees `Sam Okafor`): line 4 `- [ ] Bob to x`; `a.md` (Date 2026-09-05, no Attendees): line 3 `- [ ] Zed to y before launch`.
- **Steps:**
  1. `S = run_ingest(folder, store)`.
- **Expected:** `[(w.file, w.line, w.code) for w in S.warnings] == [("a.md", None, missing-attendees), ("a.md", 3, owner-not-in-roster), ("a.md", 3, unparsed-due), ("b.md", 4, owner-not-in-roster)]`.
- **Automation:** tests/unit/test_ingest.py::test_warnings_sorted_by_file_line_code
- **Status:** Ready

## Area: Safety

### TC-ING-060: Ingest never modifies the fixture notes
- **REQ:** REQ-6.1, REQ-12.4
- **Rule:** I-1
- **Type:** Safety
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** SHA-256 and mtime of every file in `FIX` recorded.
- **Test data:** folder `FIX`, DB at `tmp_path/at.db` (outside `FIX`).
- **Steps:**
  1. `run_ingest(FIX, store)` twice.
  2. Recompute hashes, mtimes and the directory listing of `FIX`.
- **Expected:** all 36 hashes and mtimes unchanged; no file or directory added to `FIX`.
- **Automation:** tests/integration/test_ingest_fixtures.py::test_ingest_leaves_fixtures_untouched
- **Status:** Ready

## Spec gaps
- TC-ING-004: spec I-5 shows `97 new, 12 updated, 18 duplicate` as illustrative; QA derivation from the spec rules over the fixtures gives 114 upserts → 91 new, 23 duplicate mentions (18 merged groups), 20 updated, 0 already ingested, 11 warnings. Question for spec/plan I8: confirm and pin these numbers in spec I-5 (or correct the derivation) so the pinned-count test can be unblocked.
- TC-ING-035: "sorted file-name order" does not fix the collation. Is the sort code-point (`A.md, C.MD, b.md`) or case-insensitive (`A.md, b.md, C.MD`)? It also governs the order of `skipped` and of warnings.
- TC-ING-057: when `store.upsert` fails inside the pass-2 transaction, does `run_ingest` re-raise the original error, wrap it (e.g. `StoreError`, CLI exit 1), or report it in the summary? Are the roster names written by `add_to_roster` before pass 2 rolled back too?
- TC-ING-001 (wording, not blocking): requirements §11 says `skipped: not valid text` (scratch.md) and `skipped: unparseable date` (sales-pipeline), while note_parser P-1 fixes `binary content` and `unparseable meeting date: '<value>'`. The cases use the note_parser strings; please align §11.
- TC-ING-002 / TC-ING-040 (not blocking): message text for `missing-attendees`, `table-row-task` and `action-line` warnings is not fixed by any spec; cases assert file, line and code only.
