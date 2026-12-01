# Test cases — owners

Module: `owners` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated (the owners module itself does not use "today")
Implements: REQ-1.9, REQ-1.10, REQ-3.1–3.6

Conventions used below:
- **R** = the fixture roster from spec.md "Tests": {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}. It equals the union of every attendee list in `tests/fixtures/notes/`. Each case that uses it also spells it out in **Preconditions**.
- "Item text" = the checkbox text after `[ ] ` / `[x] `, trimmed, as `note_parser` returns it in `RawItem.text`.
- `OwnerResult(status, name, raw, candidates)` is the models type. `RESOLVED` without `raw` means raw = None and candidates = ().
- `split_owner` returns `OwnerSplit(phrases, task)`; the task still contains the due phrase (dates removes it later).

## Coverage map
| Item | Covered by |
|---|---|
| REQ-1.9 | TC-OWN-001, TC-OWN-008, TC-OWN-012, TC-OWN-013, TC-OWN-014, TC-OWN-055 |
| REQ-1.10 | TC-OWN-015, TC-OWN-016, TC-OWN-050, TC-OWN-054, TC-OWN-056 |
| REQ-3.1 | TC-OWN-010, TC-OWN-049 |
| REQ-3.2 | TC-OWN-001–TC-OWN-006, TC-OWN-009, TC-OWN-011, TC-OWN-025–TC-OWN-040 |
| REQ-3.3 | TC-OWN-001, TC-OWN-002, TC-OWN-007, TC-OWN-008, TC-OWN-017, TC-OWN-018, TC-OWN-059 |
| REQ-3.4 | TC-OWN-001, TC-OWN-019, TC-OWN-020, TC-OWN-021, TC-OWN-023, TC-OWN-058, TC-OWN-059 |
| REQ-3.5 | TC-OWN-001, TC-OWN-022, TC-OWN-023, TC-OWN-057 |
| REQ-3.6 | TC-OWN-004, TC-OWN-011, TC-OWN-041, TC-OWN-043, TC-OWN-044 |
| Rule O-1 step 1 (handle) | TC-OWN-001, TC-OWN-012, TC-OWN-013, TC-OWN-055 |
| Rule O-1 step 2 (first ` to `) | TC-OWN-008, TC-OWN-014, TC-OWN-015, TC-OWN-053, TC-OWN-057 |
| Rule O-1 step 3 (owner expression / placeholders) | TC-OWN-016, TC-OWN-017, TC-OWN-018, TC-OWN-024, TC-OWN-050, TC-OWN-051, TC-OWN-052, TC-OWN-056, TC-OWN-059, TC-OWN-060, TC-OWN-061 |
| Rule O-1 step 4 (`(with X)`) | TC-OWN-022, TC-OWN-023, TC-OWN-057 |
| Rule O-1 step 5 (`&` / ` and ` split) | TC-OWN-019, TC-OWN-020, TC-OWN-021, TC-OWN-058 |
| Rule O-2 step 1 (initial) | TC-OWN-004, TC-OWN-009, TC-OWN-025, TC-OWN-026, TC-OWN-027, TC-OWN-028 |
| Rule O-2 step 2 (@handle) | TC-OWN-001, TC-OWN-029, TC-OWN-030, TC-OWN-031, TC-OWN-032, TC-OWN-033 |
| Rule O-2 step 3 (full name) | TC-OWN-011, TC-OWN-034, TC-OWN-035 |
| Rule O-2 step 4 (attendee first name, beats roster) | TC-OWN-003, TC-OWN-036, TC-OWN-037, TC-OWN-038 |
| Rule O-2 step 5 (roster first name) | TC-OWN-005, TC-OWN-039, TC-OWN-040 |
| Rule O-2 ambiguity (REQ-3.2 step 6), candidates sorted | TC-OWN-002, TC-OWN-003, TC-OWN-005, TC-OWN-006, TC-OWN-027, TC-OWN-031, TC-OWN-038, TC-OWN-040, TC-OWN-042 |
| Rule O-2 step 7 (not in roster, RESOLVED with raw) | TC-OWN-028, TC-OWN-033, TC-OWN-035, TC-OWN-048, TC-OWN-049, TC-OWN-051 |
| Rule O-2 casefold + canonical spelling | TC-OWN-041 |
| Rule O-3 `first_name` | TC-OWN-044, TC-OWN-045 |
| Determinism / purity | TC-OWN-042, TC-OWN-043, TC-OWN-046, TC-OWN-047 |
| §11 row: 2026-09-23-standup.md no attendees; "Sam" → Sam Okafor (roster); "Rahul" → ambiguous | TC-OWN-005 |
| §11 row: 2026-09-01 / 09-08 / 09-15 quote-portal "send (the) revised quote to Acme", `Priya N.` | TC-OWN-009 |
| §11 row: 2026-09-17-billing-migration-sync.md "Priya to sign off…" both Priyas → ambiguous | TC-OWN-003 |
| §11 row: 2026-09-29-billing-cutover-planning.md `Priya S.` / `Priya N.` | TC-OWN-004 |
| §11 row: 2026-09-30-q4-offsite.md both Priyas & Rahuls ambiguous, `Everyone` unassigned | TC-OWN-002 |
| §11 row: 2026-10-07-standup.md "Rahul to review…" both Rahuls → ambiguous | TC-OWN-006 |
| §11 row: 2026-09-18-design-review.md `@anita:`, `Anita & Rahul`, `Lena (with Priya)`, `Everyone`, `TBD` | TC-OWN-001 |
| §11 row: 2026-09-10-acme-renewal-prep.md "Someone to update the CRM notes" | TC-OWN-007 |
| §11 row: 2026-10-01-quote-portal-weekly.md "Team to decide on the launch date" | TC-OWN-008 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 10 | | P1 | 25 |
| Positive | 25 | | P2 | 20 |
| Negative | 8 | | P3 | 16 |
| Edge | 13 | | | |
| Boundary | 2 | | | |
| Idempotency | 2 | | | |
| Safety | 1 | | | |
| **Total** | **61** | | **Total** | **61** |

## Area: Business flows — resolving every owner in a real note

### TC-OWN-001: Design review note — handle, "&" split, "(with X)", Everyone and TBD all resolve as specified
- **REQ:** REQ-1.9, REQ-3.2, REQ-3.3, REQ-3.4, REQ-3.5
- **Rule:** O-1, O-2
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-18-design-review.md`; attendees (line 3) = (Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer); item texts from lines 11–15:
  | Line | Item text | phrases | task | resolve result(s) |
  |---|---|---|---|---|
  | 11 | `@anita: audit colour contrast on the dashboard by Mon` | (`@anita`,) | `audit colour contrast on the dashboard by Mon` | RESOLVED Anita Desai |
  | 12 | `Anita & Rahul to agree on the component API by Wednesday` | (`Anita`, `Rahul`) | `agree on the component API by Wednesday` | RESOLVED Anita Desai; RESOLVED Rahul Mehta |
  | 13 | `Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` | (`Lena`,) | `(with Priya) collect user feedback on the prototype by 2026-09-25` | RESOLVED Lena Fischer |
  | 14 | `Everyone to review the prototype before the next review` | () | not asserted (see TC-OWN-018) | — (unassigned) |
  | 15 | `TBD to write the design-system changelog` | () | not asserted (see TC-OWN-018) | — (unassigned) |
- **Steps:**
  1. For each row, call `split_owner(item_text)`.
  2. For each returned phrase, call `resolve_owner(phrase, attendees, R)`.
- **Expected:** phrases and task exactly as in the table. Every resolve result is status RESOLVED with the listed name, raw = None, candidates = (). Line 12 yields two owners in the order Anita Desai, Rahul Mehta. Line 13 yields no Priya owner. Lines 14 and 15 yield phrases = () (unassigned). In total 4 RESOLVED results, 0 AMBIGUOUS, 2 unassigned lines.
- **Automation:** tests/integration/test_owners_fixtures.py::test_design_review_owners_resolve_per_fixture_matrix
- **Status:** Ready

### TC-OWN-002: Q4 offsite note — single-name owners with two Priyas and two Rahuls attending are ambiguous, Everyone unassigned
- **REQ:** REQ-3.2, REQ-3.3
- **Rule:** O-1, O-2
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-30-q4-offsite.md`; attendees (line 3) = (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer, Priya Shah, Rahul Verma); checkbox item texts:
  | Line | Item text | phrases | resolve result |
  |---|---|---|---|
  | 9 | `Meera to finalise the Q4 sales targets by Oct 3rd` | (`Meera`,) | RESOLVED Meera Iyer |
  | 10 | `Karan to validate targets against the budget by Oct 5th` | (`Karan`,) | RESOLVED Karan Joshi |
  | 11 | `Lena to run the customer survey, results due 15 October` | (`Lena`,) | RESOLVED Lena Fischer |
  | 12 | `Sam to propose the on-call rotation by mid-October` | (`Sam`,) | RESOLVED Sam Okafor |
  | 16 | `Priya to own the hiring plan for the two QA roles` | (`Priya`,) | AMBIGUOUS raw `Priya`, candidates (Priya Nair, Priya Shah) |
  | 17 | `Rahul to prepare the architecture overview by Friday` | (`Rahul`,) | AMBIGUOUS raw `Rahul`, candidates (Rahul Mehta, Rahul Verma) |
  | 18 | `Everyone to submit their Q4 goals by 7 Oct` | () | — (unassigned) |
- **Steps:**
  1. For each row, call `split_owner(item_text)`.
  2. For each phrase, call `resolve_owner(phrase, attendees, R)`.
- **Expected:** phrases and results as in the table. RESOLVED rows: raw = None, candidates = (). AMBIGUOUS rows: name = None, candidates in the sorted order shown. The table row (line 22) and the `ACTION:` line (line 24) are not checkbox items and are not inputs to this case.
- **Automation:** tests/integration/test_owners_fixtures.py::test_q4_offsite_duplicate_first_names_are_ambiguous
- **Status:** Ready

### TC-OWN-003: Billing migration sync — "Priya" with both Priyas attending is ambiguous; "Rahul" with one Rahul attending resolves to him
- **REQ:** REQ-3.2
- **Rule:** O-2 step 4, step 6
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-17-billing-migration-sync.md`; attendees (line 3) = (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair):
  | Line | Item text | resolve result |
  |---|---|---|
  | 9 | `Priya to sign off the cutover checklist by Monday` | AMBIGUOUS raw `Priya`, candidates (Priya Nair, Priya Shah) |
  | 10 | `Sam to run the dry-run migration on staging by 2026-09-22` | RESOLVED Sam Okafor |
  | 11 | `Karan to export last quarter invoices` | RESOLVED Karan Joshi |
  | 12 | `Rahul to review the schema mapping doc` | RESOLVED Rahul Verma |
- **Steps:**
  1. For each row, call `split_owner(item_text)`; each returns exactly one phrase (the first word).
  2. Call `resolve_owner(phrase, attendees, R)`.
- **Expected:** results as in the table. Line 9 candidates are (Priya Nair, Priya Shah) even though the attendee line lists Priya Shah first. Line 12 is Rahul Verma (the only attending Rahul), not AMBIGUOUS, although R holds two Rahuls.
- **Automation:** tests/integration/test_owners_fixtures.py::test_billing_sync_priya_ambiguous_rahul_attendee_wins
- **Status:** Ready

### TC-OWN-004: Billing cutover planning — `Priya S.` and `Priya N.` resolve to two different people
- **REQ:** REQ-3.2, REQ-3.6
- **Rule:** O-2 step 1
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-29-billing-cutover-planning.md`; attendees (line 3) = (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair):
  | Line | Item text | phrases | task | resolve result |
  |---|---|---|---|---|
  | 9 | `Priya S. to run the invoice rounding tests by Thursday` | (`Priya S.`,) | `run the invoice rounding tests by Thursday` | RESOLVED Priya Shah |
  | 10 | `Priya N. to notify customers about the maintenance window by 2026-10-05` | (`Priya N.`,) | `notify customers about the maintenance window by 2026-10-05` | RESOLVED Priya Nair |
  | 11 | `Sam to schedule cutover for Saturday 10 Oct` | (`Sam`,) | `schedule cutover for Saturday 10 Oct` | RESOLVED Sam Okafor |
  | 12 | `Karan to freeze invoice edits from 9 Oct` | (`Karan`,) | `freeze invoice edits from 9 Oct` | RESOLVED Karan Joshi |
- **Steps:**
  1. For each row, call `split_owner(item_text)`, then `resolve_owner(phrase, attendees, R)`.
- **Expected:** values as in the table; all results raw = None, candidates = (). The owners of lines 9 and 10 are different names (`Priya Shah` != `Priya Nair`).
- **Automation:** tests/integration/test_owners_fixtures.py::test_billing_cutover_initials_pick_distinct_priyas
- **Status:** Ready

### TC-OWN-005: Standup without attendees — "Sam" falls back to the roster, "Rahul" is ambiguous in the roster
- **REQ:** REQ-3.2
- **Rule:** O-2 step 5, step 6
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-23-standup.md` (no `Attendees:` line, so attendees = ()):
  | Line | Item text | resolve result |
  |---|---|---|
  | 8 | `Rahul to rebase the feature branch by Thursday` | AMBIGUOUS raw `Rahul`, candidates (Rahul Mehta, Rahul Verma) |
  | 9 | `Sam to rotate the staging credentials` | RESOLVED Sam Okafor |
- **Steps:**
  1. For each row, call `split_owner(item_text)`, then `resolve_owner(phrase, (), R)`.
- **Expected:** results as in the table; Sam Okafor has raw = None, candidates = (); the Rahul result has name = None.
- **Automation:** tests/integration/test_owners_fixtures.py::test_standup_without_attendees_uses_roster
- **Status:** Ready

### TC-OWN-006: Standup with both Rahuls attending — "Rahul" is ambiguous, "Anita" resolves
- **REQ:** REQ-3.2
- **Rule:** O-2 step 4, step 6
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-10-07-standup.md`; attendees (line 3) = (Rahul Mehta, Rahul Verma, Anita Desai):
  | Line | Item text | task | resolve result |
  |---|---|---|---|
  | 9 | `Rahul to review Anita's PR by tomorrow` | `review Anita's PR by tomorrow` | AMBIGUOUS raw `Rahul`, candidates (Rahul Mehta, Rahul Verma) |
  | 10 | `Anita to update the style guide` | `update the style guide` | RESOLVED Anita Desai |
- **Steps:**
  1. For each row, call `split_owner(item_text)`, then `resolve_owner(phrase, attendees, R)`.
- **Expected:** task and results as in the table. The name "Anita" inside the line-9 task does not create an owner.
- **Automation:** tests/integration/test_owners_fixtures.py::test_standup_both_rahuls_attending_is_ambiguous
- **Status:** Ready

### TC-OWN-007: Acme renewal prep — "Someone" is unassigned, the other owners resolve
- **REQ:** REQ-3.3, REQ-3.2
- **Rule:** O-1 step 3, O-2 step 4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-09-10-acme-renewal-prep.md`; attendees (line 3) = (Meera Iyer, Lena Fischer, Priya Nair, Karan Joshi):
  | Line | Item text | phrases | task | resolve result |
  |---|---|---|---|---|
  | 9 | `Lena to pull Acme's usage report for the last 6 months by tomorrow` | (`Lena`,) | `pull Acme's usage report for the last 6 months by tomorrow` | RESOLVED Lena Fischer |
  | 10 | `Karan to confirm discount ceiling with the CFO by 2026-09-14` | (`Karan`,) | `confirm discount ceiling with the CFO by 2026-09-14` | RESOLVED Karan Joshi |
  | 11 | `Meera to book the renewal call with Acme's CTO` | (`Meera`,) | `book the renewal call with Acme's CTO` | RESOLVED Meera Iyer |
  | 12 | `Someone to update the CRM notes` | () | not asserted (see TC-OWN-018) | — (unassigned) |
- **Steps:**
  1. For each row, call `split_owner(item_text)`; for each phrase call `resolve_owner(phrase, attendees, R)`.
- **Expected:** values as in the table. Line 12 has phrases = () and so no `resolve_owner` call.
- **Automation:** tests/integration/test_owners_fixtures.py::test_acme_prep_someone_is_unassigned
- **Status:** Ready

### TC-OWN-008: Quote portal weekly — "Team" is unassigned; the split uses the first " to " only
- **REQ:** REQ-3.3, REQ-1.9
- **Rule:** O-1 step 2, step 3
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `tests/fixtures/notes/2026-10-01-quote-portal-weekly.md`; attendees (line 3) = (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer):
  | Line | Item text | phrases | task | resolve result |
  |---|---|---|---|---|
  | 9 | `Meera to send Acme the procurement form` | (`Meera`,) | `send Acme the procurement form` | RESOLVED Meera Iyer |
  | 10 | `Rahul to deploy the beta to staging by Friday` | (`Rahul`,) | `deploy the beta to staging by Friday` | RESOLVED Rahul Mehta |
  | 11 | `Anita to hand over final designs to dev by 2026-10-06` | (`Anita`,) | `hand over final designs to dev by 2026-10-06` | RESOLVED Anita Desai |
  | 12 | `Team to decide on the launch date` | () | not asserted (see TC-OWN-018) | — (unassigned) |
- **Steps:**
  1. For each row, call `split_owner(item_text)`; for each phrase call `resolve_owner(phrase, attendees, R)`.
- **Expected:** values as in the table. Lines 10 and 11 keep their second ` to ` inside the task.
- **Automation:** tests/integration/test_owners_fixtures.py::test_quote_portal_team_is_unassigned
- **Status:** Ready

### TC-OWN-009: Quote portal "revised quote" mentions across three meetings all resolve to the same full name
- **REQ:** REQ-3.2
- **Rule:** O-2 step 1, step 4
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | File | Line | Attendees | Item text | phrases | task |
  |---|---|---|---|---|---|
  | 2026-09-01-quote-portal-kickoff.md | 9 | (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor) | `Priya to send the revised quote to Acme by Friday` | (`Priya`,) | `send the revised quote to Acme by Friday` |
  | 2026-09-08-quote-portal-weekly.md | 9 | (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer) | `Priya N. to send revised quote to Acme — by Friday` | (`Priya N.`,) | `send revised quote to Acme — by Friday` |
  | 2026-09-15-quote-portal-weekly.md | 9 | (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer) | `Priya to send the revised quote to Acme` | (`Priya`,) | `send the revised quote to Acme` |
- **Steps:**
  1. For each row, call `split_owner(item_text)`, then `resolve_owner(phrase, attendees, R)`.
- **Expected:** phrases and task as in the table; all three results are RESOLVED, name = `Priya Nair`, raw = None, candidates = (). The single-name form and the initial form give the identical OwnerResult, which is what lets store dedup them into one item.
- **Automation:** tests/integration/test_owners_fixtures.py::test_revised_quote_mentions_resolve_to_priya_nair
- **Status:** Ready

### TC-OWN-010: Ingest builds the roster from the whole batch before resolving (two passes)
- **REQ:** REQ-3.1
- **Rule:** O-2 step 5
- **Type:** Flow
- **Priority:** P1
- **Level:** Integration
- **Preconditions:** Empty DB (store.roster() = empty). A temp folder that contains copies of exactly two fixtures: `2026-09-23-standup.md` and `2026-09-29-billing-cutover-planning.md` (fixtures themselves untouched).
- **Test data:** 2026-09-23-standup.md has no attendees and items `Rahul to rebase the feature branch by Thursday` (line 8), `Sam to rotate the staging credentials` (line 9). 2026-09-29-billing-cutover-planning.md (processed later) has attendees (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair), so the batch roster holds exactly one Rahul (Rahul Verma).
- **Steps:**
  1. Call `run_ingest(temp_folder, store)` with `today = 2026-10-15`.
  2. Read the items whose first mention is 2026-09-23-standup.md lines 8 and 9.
- **Expected:** line 8 item owner = RESOLVED `Rahul Verma` (raw None); line 9 item owner = RESOLVED `Sam Okafor` (raw None). The summary has no `ambiguous-owner` and no `owner-not-in-roster` warning for 2026-09-23-standup.md, and has one `missing-attendees` warning for it. notes_parsed = 2.
- **Automation:** tests/integration/test_owners_fixtures.py::test_roster_includes_later_notes_in_batch
- **Status:** Ready

### TC-OWN-011: Every attendee full name in the fixtures resolves to itself
- **REQ:** REQ-3.2, REQ-3.6
- **Rule:** O-2 step 3
- **Type:** Flow
- **Priority:** P2
- **Level:** Integration
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** every (note, attendee) pair from the `Attendees:` lines and YAML `attendees:` lists of all `tests/fixtures/notes/*.md` that have a header (e.g. 2026-09-16-standup.md → Anita Desai, Lena Fischer, Meera Iyer; 2026-09-30-q4-offsite.md → all nine names).
- **Steps:**
  1. For each pair, call `resolve_owner(full_name, that_note_attendees, R)`.
- **Expected:** for every pair: status RESOLVED, name == the input full name (same spelling), raw = None, candidates = (). No pair is AMBIGUOUS, including `Priya Nair`/`Priya Shah` and `Rahul Mehta`/`Rahul Verma` in 2026-09-30-q4-offsite.md.
- **Automation:** tests/integration/test_owners_fixtures.py::test_every_fixture_attendee_full_name_resolves_to_itself
- **Status:** Ready

## Area: split_owner rules (O-1)

### TC-OWN-012: `@handle:` line gives the handle as owner phrase
- **REQ:** REQ-1.9
- **Rule:** O-1 step 1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `@anita: audit colour contrast on the dashboard by Mon` (2026-09-18-design-review.md line 11)
- **Steps:**
  1. Call `split_owner("@anita: audit colour contrast on the dashboard by Mon")`.
- **Expected:** phrases = (`@anita`,); task = `audit colour contrast on the dashboard by Mon`.
- **Automation:** tests/unit/test_owners.py::test_handle_line_gives_handle_phrase
- **Status:** Ready

### TC-OWN-013: Handle rule wins over a later " to " in the same line
- **REQ:** REQ-1.9
- **Rule:** O-1 step 1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `@anita: talk to Sam about the contrast`
- **Steps:**
  1. Call `split_owner("@anita: talk to Sam about the contrast")`.
- **Expected:** phrases = (`@anita`,); task = `talk to Sam about the contrast` (no split at ` to `).
- **Automation:** tests/unit/test_owners.py::test_handle_rule_takes_precedence_over_to_split
- **Status:** Ready

### TC-OWN-014: Split at the first " to " only
- **REQ:** REQ-1.9
- **Rule:** O-1 step 2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Priya to send the revised quote to Acme by Friday` (2026-09-01-quote-portal-kickoff.md line 9)
- **Steps:**
  1. Call `split_owner("Priya to send the revised quote to Acme by Friday")`.
- **Expected:** phrases = (`Priya`,); task = `send the revised quote to Acme by Friday`.
- **Automation:** tests/unit/test_owners.py::test_split_at_first_to
- **Status:** Ready

### TC-OWN-015: Line with no " to " and no handle is unassigned with the full text as task
- **REQ:** REQ-1.10
- **Rule:** O-1 step 2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Book the venue`
- **Steps:**
  1. Call `split_owner("Book the venue")`.
- **Expected:** phrases = (); task = `Book the venue`.
- **Automation:** tests/unit/test_owners.py::test_no_owner_phrase_keeps_full_text
- **Status:** Ready

### TC-OWN-016: Text before " to " that is not an owner expression leaves the whole line unassigned
- **REQ:** REQ-1.10
- **Rule:** O-1 step 3
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Send slides to Bob` ("slides" is not a capitalised word, so "Send slides" is not a name group)
- **Steps:**
  1. Call `split_owner("Send slides to Bob")`.
- **Expected:** phrases = (); task = `Send slides to Bob` (whole text, not `Bob`).
- **Automation:** tests/unit/test_owners.py::test_invalid_owner_expression_makes_line_unassigned
- **Status:** Ready

### TC-OWN-017: Placeholders Everyone/Team/Someone/TBD are unassigned in any letter case
- **REQ:** REQ-3.3
- **Rule:** O-1 step 3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases |
  |---|---|
  | `Everyone to review the prototype before the next review` | () |
  | `Team to decide on the launch date` | () |
  | `Someone to update the CRM notes` | () |
  | `TBD to write the design-system changelog` | () |
  | `everyone to review the prototype` | () |
  | `EVERYONE to review the prototype` | () |
  | `team to decide on the launch date` | () |
  | `TEAM to decide on the launch date` | () |
  | `someone to update the CRM notes` | () |
  | `SOMEONE to update the CRM notes` | () |
  | `tbd to write the changelog` | () |
  | `Tbd to write the changelog` | () |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** phrases = () for every row (no owner phrase is passed to resolution). Task text is covered separately by TC-OWN-018.
- **Automation:** tests/unit/test_owners.py::test_placeholders_are_unassigned_case_insensitive
- **Status:** Ready

### TC-OWN-018: Task text of a placeholder line
- **REQ:** REQ-3.3
- **Rule:** O-1 step 3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Everyone to review the prototype before the next review`; `TBD to write the design-system changelog`
- **Steps:**
  1. Call `split_owner(input)` for each value and read `task`.
- **Expected:** Not specified. O-1 step 3 gives phrases = () for a placeholder but does not say whether task is the text after ` to ` (`review the prototype before the next review`) or the whole line (`Everyone to review the prototype before the next review`). The choice changes the stored task and the dedup key. See Spec gaps.
- **Automation:** tests/unit/test_owners.py::test_placeholder_line_task_text
- **Status:** Blocked – spec gap

### TC-OWN-019: "A & B" gives one phrase per owner, in order
- **REQ:** REQ-3.4
- **Rule:** O-1 step 5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Anita & Rahul to agree on the component API by Wednesday` (2026-09-18-design-review.md line 12)
- **Steps:**
  1. Call `split_owner("Anita & Rahul to agree on the component API by Wednesday")`.
- **Expected:** phrases = (`Anita`, `Rahul`); task = `agree on the component API by Wednesday`.
- **Automation:** tests/unit/test_owners.py::test_ampersand_splits_into_two_phrases
- **Status:** Ready

### TC-OWN-020: "A and B" gives one phrase per owner, in order
- **REQ:** REQ-3.4
- **Rule:** O-1 step 5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Rahul and Anita to agree on the component API by Wednesday`
- **Steps:**
  1. Call `split_owner("Rahul and Anita to agree on the component API by Wednesday")`.
- **Expected:** phrases = (`Rahul`, `Anita`); task = `agree on the component API by Wednesday`.
- **Automation:** tests/unit/test_owners.py::test_and_splits_into_two_phrases
- **Status:** Ready

### TC-OWN-021: Three owners and mixed joiners keep source order
- **REQ:** REQ-3.4
- **Rule:** O-1 step 5
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `Sam & Anita & Rahul to plan the demo` | (`Sam`, `Anita`, `Rahul`) | `plan the demo` |
  | `Priya N. and Karan to reconcile invoices` | (`Priya N.`, `Karan`) | `reconcile invoices` |
  | `Sam Okafor & Lena to draft the agenda` | (`Sam Okafor`, `Lena`) | `draft the agenda` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** phrases and task as in the table.
- **Automation:** tests/unit/test_owners.py::test_multiple_owners_keep_order
- **Status:** Ready

### TC-OWN-022: "(with X)" is removed from the owner and kept at the start of the task
- **REQ:** REQ-3.5
- **Rule:** O-1 step 4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Lena (with Priya) to collect user feedback on the prototype by 2026-09-25` (2026-09-18-design-review.md line 13)
- **Steps:**
  1. Call `split_owner("Lena (with Priya) to collect user feedback on the prototype by 2026-09-25")`.
- **Expected:** phrases = (`Lena`,); task = `(with Priya) collect user feedback on the prototype by 2026-09-25`.
- **Automation:** tests/unit/test_owners.py::test_with_suffix_moves_to_task
- **Status:** Ready

### TC-OWN-023: "(with X)" after several names; X may be any text
- **REQ:** REQ-3.4, REQ-3.5
- **Rule:** O-1 step 4, step 5
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `Anita & Rahul (with Priya) to agree on the component API` | (`Anita`, `Rahul`) | `(with Priya) agree on the component API` |
  | `Lena (with the design team) to collect user feedback` | (`Lena`,) | `(with the design team) collect user feedback` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** phrases and task as in the table; the `(with …)` person never becomes a phrase.
- **Automation:** tests/unit/test_owners.py::test_with_suffix_after_multiple_names
- **Status:** Ready

### TC-OWN-024: Valid name-group shapes (1–3 tokens, capitalised words or initials)
- **REQ:** REQ-1.9
- **Rule:** O-1 step 3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `Sam to rotate the staging credentials` | (`Sam`,) | `rotate the staging credentials` |
  | `Priya N. to notify customers` | (`Priya N.`,) | `notify customers` |
  | `Sam Okafor to rotate the staging credentials` | (`Sam Okafor`,) | `rotate the staging credentials` |
  | `Anna Maria Lopez to review the contract` | (`Anna Maria Lopez`,) | `review the contract` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** phrases and task as in the table.
- **Automation:** tests/unit/test_owners.py::test_valid_name_group_shapes
- **Status:** Ready

## Area: resolve_owner decision table (O-2)

### TC-OWN-025: Initial form picks the attendee with that first name and surname initial
- **REQ:** REQ-3.2
- **Rule:** O-2 step 1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** attendees A = (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair) (2026-09-29-billing-cutover-planning.md)
  | Phrase | Expected |
  |---|---|
  | `Priya N.` | RESOLVED name `Priya Nair`, raw None |
  | `Priya S.` | RESOLVED name `Priya Shah`, raw None |
- **Steps:**
  1. Call `resolve_owner(phrase, A, R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_initial_resolves_among_attendees
- **Status:** Ready

### TC-OWN-026: Initial form falls back to the roster when no attendee matches
- **REQ:** REQ-3.2
- **Rule:** O-2 step 1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya S.`; A = (Priya Nair, Meera Iyer)
- **Steps:**
  1. Call `resolve_owner("Priya S.", ("Priya Nair", "Meera Iyer"), R)`.
- **Expected:** RESOLVED, name = `Priya Shah`, raw = None, candidates = () (the attending Priya Nair is not chosen).
- **Automation:** tests/unit/test_owners.py::test_initial_falls_back_to_roster
- **Status:** Ready

### TC-OWN-027: Initial form with two matching attendees is ambiguous
- **REQ:** REQ-3.2
- **Rule:** O-2 step 1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Roster R2 = R ∪ {Priya Naidu}, where R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya N.`; A = (Priya Nair, Priya Naidu)
- **Steps:**
  1. Call `resolve_owner("Priya N.", ("Priya Nair", "Priya Naidu"), R2)`.
- **Expected:** AMBIGUOUS, name = None, raw = `Priya N.`, candidates = (`Priya Naidu`, `Priya Nair`).
- **Automation:** tests/unit/test_owners.py::test_initial_with_two_matches_is_ambiguous
- **Status:** Ready

### TC-OWN-028: Initial form with no match in attendees or roster is kept as written
- **REQ:** REQ-3.2
- **Rule:** O-2 step 1, step 7
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya K.`; A = (Priya Nair, Priya Shah)
- **Steps:**
  1. Call `resolve_owner("Priya K.", ("Priya Nair", "Priya Shah"), R)`.
- **Expected:** RESOLVED, name = `Priya K.`, raw = `Priya K.`, candidates = ().
- **Automation:** tests/unit/test_owners.py::test_initial_without_match_is_not_in_roster
- **Status:** Ready

### TC-OWN-029: @handle resolves to the attendee whose first name equals the handle
- **REQ:** REQ-3.2
- **Rule:** O-2 step 2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** A = (Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer) (2026-09-18-design-review.md)
  | Phrase | Expected |
  |---|---|
  | `@anita` | RESOLVED `Anita Desai`, raw None |
  | `@ANITA` | RESOLVED `Anita Desai`, raw None |
  | `@rahul` | RESOLVED `Rahul Mehta`, raw None (attendee beats roster) |
- **Steps:**
  1. Call `resolve_owner(phrase, A, R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_handle_resolves_to_attendee
- **Status:** Ready

### TC-OWN-030: @handle falls back to the roster when no attendee matches
- **REQ:** REQ-3.2
- **Rule:** O-2 step 2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `@meera` | (Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer) | RESOLVED `Meera Iyer`, raw None |
  | `@anita` | () | RESOLVED `Anita Desai`, raw None |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_handle_falls_back_to_roster
- **Status:** Ready

### TC-OWN-031: @handle matching two attendees is ambiguous with the handle as raw
- **REQ:** REQ-3.2
- **Rule:** O-2 step 2
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `@rahul`; A = (Rahul Mehta, Rahul Verma, Anita Desai) (2026-10-07-standup.md)
- **Steps:**
  1. Call `resolve_owner("@rahul", A, R)`.
- **Expected:** AMBIGUOUS, name = None, raw = `@rahul`, candidates = (`Rahul Mehta`, `Rahul Verma`).
- **Automation:** tests/unit/test_owners.py::test_handle_with_two_attendee_matches_is_ambiguous
- **Status:** Ready

### TC-OWN-032: @handle matching two roster people (no attendee match) is ambiguous
- **REQ:** REQ-3.2
- **Rule:** O-2 step 2
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `@priya`; A = (Sam Okafor, Karan Joshi)
- **Steps:**
  1. Call `resolve_owner("@priya", ("Sam Okafor", "Karan Joshi"), R)`.
- **Expected:** AMBIGUOUS, name = None, raw = `@priya`, candidates = (`Priya Nair`, `Priya Shah`).
- **Automation:** tests/unit/test_owners.py::test_handle_ambiguous_in_roster
- **Status:** Ready

### TC-OWN-033: @handle with no match is kept as written (not in roster)
- **REQ:** REQ-3.2
- **Rule:** O-2 step 2, step 7
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Expected |
  |---|---|
  | `@bob` | RESOLVED name `@bob`, raw `@bob` |
  | `@desai` (surname, not a first name) | RESOLVED name `@desai`, raw `@desai` |
- **Steps:**
  1. Call `resolve_owner(phrase, ("Anita Desai", "Rahul Mehta"), R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_unknown_handle_is_not_in_roster
- **Status:** Ready

### TC-OWN-034: Full name resolves by exact match in attendees ∪ roster, even when that person did not attend
- **REQ:** REQ-3.2
- **Rule:** O-2 step 3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `Rahul Verma` | (Rahul Mehta, Anita Desai) | RESOLVED `Rahul Verma`, raw None |
  | `Priya Shah` | (Priya Nair, Priya Shah) | RESOLVED `Priya Shah`, raw None |
  | `Sam Okafor` | () | RESOLVED `Sam Okafor`, raw None |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_full_name_exact_match
- **Status:** Ready

### TC-OWN-035: Full name not in attendees or roster is kept as written
- **REQ:** REQ-3.2
- **Rule:** O-2 step 3, step 7
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya Kapoor`; A = (Priya Nair, Meera Iyer)
- **Steps:**
  1. Call `resolve_owner("Priya Kapoor", ("Priya Nair", "Meera Iyer"), R)`.
- **Expected:** RESOLVED, name = `Priya Kapoor`, raw = `Priya Kapoor`, candidates = () (no first-name fallback to Priya Nair: steps 4–5 apply to single tokens only).
- **Automation:** tests/unit/test_owners.py::test_unknown_full_name_is_not_in_roster
- **Status:** Ready

### TC-OWN-036: Single first name resolves to the unique attendee with that first name
- **REQ:** REQ-3.2
- **Rule:** O-2 step 4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya`; A = (Priya Nair, Meera Iyer)
- **Steps:**
  1. Call `resolve_owner("Priya", ("Priya Nair", "Meera Iyer"), R)`.
- **Expected:** RESOLVED, name = `Priya Nair`, raw = None, candidates = ().
- **Automation:** tests/unit/test_owners.py::test_first_name_unique_attendee
- **Status:** Ready

### TC-OWN-037: Attendee match beats a roster that holds two people with the first name
- **REQ:** REQ-3.2
- **Rule:** O-2 step 4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Rahul`; A = (Rahul Mehta, Anita Desai)
- **Steps:**
  1. Call `resolve_owner("Rahul", ("Rahul Mehta", "Anita Desai"), R)`.
- **Expected:** RESOLVED, name = `Rahul Mehta`, raw = None, candidates = () (not AMBIGUOUS, although R has Rahul Mehta and Rahul Verma).
- **Automation:** tests/unit/test_owners.py::test_attendee_beats_roster
- **Status:** Ready

### TC-OWN-038: Single first name shared by two attendees is ambiguous
- **REQ:** REQ-3.2
- **Rule:** O-2 step 4, step 6
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrase `Priya`; A = (Priya Nair, Priya Shah, Rahul Mehta)
- **Steps:**
  1. Call `resolve_owner("Priya", ("Priya Nair", "Priya Shah", "Rahul Mehta"), R)`.
- **Expected:** AMBIGUOUS, name = None, raw = `Priya`, candidates = (`Priya Nair`, `Priya Shah`).
- **Automation:** tests/unit/test_owners.py::test_ambiguous_among_attendees
- **Status:** Ready

### TC-OWN-039: Roster fallback when attendees exist but none has the first name, and when there are no attendees
- **REQ:** REQ-3.2
- **Rule:** O-2 step 5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `Sam` | (Priya Nair, Meera Iyer) | RESOLVED `Sam Okafor`, raw None |
  | `Sam` | () | RESOLVED `Sam Okafor`, raw None |
  | `Lena` | (Rahul Mehta, Rahul Verma, Anita Desai) | RESOLVED `Lena Fischer`, raw None |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_roster_fallback_unique_first_name
- **Status:** Ready

### TC-OWN-040: Single first name shared by two roster people, no attendee match, is ambiguous
- **REQ:** REQ-3.2
- **Rule:** O-2 step 5, step 6
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `Rahul` | () | AMBIGUOUS raw `Rahul`, candidates (`Rahul Mehta`, `Rahul Verma`) |
  | `Rahul` | (Anita Desai, Lena Fischer) | AMBIGUOUS raw `Rahul`, candidates (`Rahul Mehta`, `Rahul Verma`) |
  | `Priya` | (Sam Okafor) | AMBIGUOUS raw `Priya`, candidates (`Priya Nair`, `Priya Shah`) |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table; name = None in every row.
- **Automation:** tests/unit/test_owners.py::test_ambiguous_in_roster
- **Status:** Ready

## Area: Case-insensitivity, canonical spelling and ordering

### TC-OWN-041: Matching is case-insensitive and results use the canonical spelling
- **REQ:** REQ-3.2, REQ-3.6
- **Rule:** O-2 (casefold, canonical spelling)
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `priya n.` | (Priya Nair, Priya Shah) | RESOLVED `Priya Nair` |
  | `RAHUL` | (Rahul Mehta, Anita Desai) | RESOLVED `Rahul Mehta` |
  | `rahul verma` | () | RESOLVED `Rahul Verma` |
  | `sam` | () | RESOLVED `Sam Okafor` |
  | `@Anita` | (Anita Desai) | RESOLVED `Anita Desai` |
  | `PRIYA` | (Priya Nair, Priya Shah) | AMBIGUOUS raw `PRIYA`, candidates (`Priya Nair`, `Priya Shah`) |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table. RESOLVED rows have raw = None (they are found, so not "not in roster"); the returned name has the attendee/roster spelling, not the phrase spelling.
- **Automation:** tests/unit/test_owners.py::test_case_insensitive_match_returns_canonical_name
- **Status:** Ready

### TC-OWN-042: Ambiguous candidates are sorted whatever the attendee order
- **REQ:** REQ-3.2
- **Rule:** O-2 step 6
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees (in this order) | Expected candidates |
  |---|---|---|
  | `Priya` | (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair) | (`Priya Nair`, `Priya Shah`) |
  | `Rahul` | (Rahul Verma, Rahul Mehta) | (`Rahul Mehta`, `Rahul Verma`) |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** AMBIGUOUS with candidates exactly as in the table (ascending).
- **Automation:** tests/unit/test_owners.py::test_candidates_sorted
- **Status:** Ready

### TC-OWN-043: Two people with the same first name stay separate full names
- **REQ:** REQ-3.6
- **Rule:** O-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected name |
  |---|---|---|
  | `Rahul` | (Rahul Mehta, Anita Desai, Priya Nair, Lena Fischer) | `Rahul Mehta` |
  | `Rahul` | (Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair) | `Rahul Verma` |
  | `Priya N.` | (Priya Nair, Priya Shah) | `Priya Nair` |
  | `Priya S.` | (Priya Nair, Priya Shah) | `Priya Shah` |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** all RESOLVED with the names in the table, raw = None. The two `Rahul` results are different (`Rahul Mehta` != `Rahul Verma`); the two Priya results are different. No result name is a bare first name.
- **Automation:** tests/unit/test_owners.py::test_same_first_name_different_people_stay_separate
- **Status:** Ready

## Area: first_name helper (O-3)

### TC-OWN-044: first_name returns the first whitespace token
- **REQ:** REQ-3.6
- **Rule:** O-3
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | Expected |
  |---|---|
  | `Priya Nair` | `Priya` |
  | `Anna Maria Lopez` | `Anna` |
  | `Priya` | `Priya` |
  | `Sam  Okafor` (two spaces) | `Sam` |
- **Steps:**
  1. Call `first_name(input)` for each row.
- **Expected:** as in the table.
- **Automation:** tests/unit/test_owners.py::test_first_name_is_first_token
- **Status:** Ready

### TC-OWN-045: first_name of an empty or whitespace-only string
- **REQ:** REQ-3.6
- **Rule:** O-3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `""`; `"   "`
- **Steps:**
  1. Call `first_name("")` and `first_name("   ")`.
- **Expected:** Not specified. O-3 says "first whitespace token" but a string with no token has none: return `""` or raise `ValueError`? See Spec gaps.
- **Automation:** tests/unit/test_owners.py::test_first_name_of_empty_string
- **Status:** Blocked – spec gap

## Area: Determinism and purity

### TC-OWN-046: Results are independent of attendee and roster order and of repeated calls
- **REQ:** REQ-3.2
- **Rule:** O-2
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** phrases `Rahul`, `Priya N.`, `Sam`, `Bob`; A = (Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer, Priya Shah, Rahul Verma) (2026-09-30-q4-offsite.md) in its file order, reversed, and sorted; R as a set, list and reversed list.
- **Steps:**
  1. For each phrase and each ordering of A and R, call `resolve_owner(phrase, A, R)` twice.
- **Expected:** for each phrase all calls return equal OwnerResults: `Rahul` → AMBIGUOUS raw `Rahul`, candidates (`Rahul Mehta`, `Rahul Verma`); `Priya N.` → RESOLVED `Priya Nair`; `Sam` → RESOLVED `Sam Okafor`; `Bob` → RESOLVED name `Bob`, raw `Bob`.
- **Automation:** tests/unit/test_owners.py::test_resolution_independent_of_input_order
- **Status:** Ready

### TC-OWN-047: split_owner is deterministic on repeated calls
- **REQ:** REQ-1.9
- **Rule:** O-1
- **Type:** Idempotency
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Anita & Rahul to agree on the component API by Wednesday`
- **Steps:**
  1. Call `split_owner(text)` three times.
- **Expected:** every call returns OwnerSplit(phrases=(`Anita`, `Rahul`), task=`agree on the component API by Wednesday`); the returned objects compare equal.
- **Automation:** tests/unit/test_owners.py::test_split_owner_is_deterministic
- **Status:** Ready

## Area: Edge, negative and robustness

### TC-OWN-048: Single token that is nobody's first name is kept as written (not in roster)
- **REQ:** REQ-3.2
- **Rule:** O-2 step 7
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:**
  | Phrase | Attendees | Expected |
  |---|---|---|
  | `Bob` | (Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer) | RESOLVED name `Bob`, raw `Bob` |
  | `Okafor` (surname only) | (Sam Okafor) | RESOLVED name `Okafor`, raw `Okafor` |
  | `Acme` | (Priya Nair) | RESOLVED name `Acme`, raw `Acme` |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, R)` for each row.
- **Expected:** as in the table; candidates = () in every row.
- **Automation:** tests/unit/test_owners.py::test_unknown_first_name_is_resolved_with_raw
- **Status:** Ready

### TC-OWN-049: Resolution uses only the roster passed in
- **REQ:** REQ-3.1, REQ-3.2
- **Rule:** O-2 step 5, step 7
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Phrase | Attendees | Roster | Expected |
  |---|---|---|---|
  | `Sam` | () | {} (empty) | RESOLVED name `Sam`, raw `Sam` |
  | `Sam` | () | {Sam Okafor} | RESOLVED name `Sam Okafor`, raw None |
  | `Rahul` | () | {Rahul Verma} | RESOLVED name `Rahul Verma`, raw None |
- **Steps:**
  1. Call `resolve_owner(phrase, attendees, roster)` for each row.
- **Expected:** as in the table; candidates = ().
- **Automation:** tests/unit/test_owners.py::test_resolution_uses_given_roster_only
- **Status:** Ready

### TC-OWN-050: Lower-case first name before " to " is not an owner expression
- **REQ:** REQ-1.10
- **Rule:** O-1 step 3
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `priya to send the revised quote to Acme`
- **Steps:**
  1. Call `split_owner("priya to send the revised quote to Acme")`.
- **Expected:** phrases = (); task = `priya to send the revised quote to Acme`.
- **Automation:** tests/unit/test_owners.py::test_lowercase_name_is_not_owner_expression
- **Status:** Ready

### TC-OWN-051: Capitalised non-person word before " to " is a valid owner phrase
- **REQ:** REQ-1.9, REQ-3.2
- **Rule:** O-1 step 3, O-2 step 7
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}
- **Test data:** `Acme to confirm the PO number`; attendees (Meera Iyer, Lena Fischer)
- **Steps:**
  1. Call `split_owner("Acme to confirm the PO number")`.
  2. Call `resolve_owner("Acme", ("Meera Iyer", "Lena Fischer"), R)`.
- **Expected:** step 1: phrases = (`Acme`,), task = `confirm the PO number`. Step 2: RESOLVED, name = `Acme`, raw = `Acme`, candidates = () (accepted per plan.md "Risks").
- **Automation:** tests/unit/test_owners.py::test_capitalised_non_person_is_owner_not_in_roster
- **Status:** Ready

### TC-OWN-052: Four-token name group is not a valid owner expression
- **REQ:** REQ-1.10
- **Rule:** O-1 step 3
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `Anna Maria Lopez to review the contract` (3 tokens) | (`Anna Maria Lopez`,) | `review the contract` |
  | `Anna Maria Lopez Garcia to review the contract` (4 tokens) | () | `Anna Maria Lopez Garcia to review the contract` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** as in the table.
- **Automation:** tests/unit/test_owners.py::test_name_group_max_three_tokens
- **Status:** Ready

### TC-OWN-053: Only a lower-case, space-delimited " to " splits
- **REQ:** REQ-1.9, REQ-1.10
- **Rule:** O-1 step 2
- **Type:** Boundary
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `Priya TO send the deck` | () | `Priya TO send the deck` |
  | `Priya To send the deck` | () | `Priya To send the deck` |
  | `Sam onboarding tomorrow` | () | `Sam onboarding tomorrow` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** as in the table (no ` to ` match, so unassigned with the full text).
- **Automation:** tests/unit/test_owners.py::test_to_split_is_lowercase_and_space_delimited
- **Status:** Ready

### TC-OWN-054: Lines that look like handles but fail the handle pattern
- **REQ:** REQ-1.10
- **Rule:** O-1 step 1, step 3
- **Type:** Negative
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | phrases | task |
  |---|---|---|
  | `@1abc: send the report` (handle starts with a digit) | () | `@1abc: send the report` |
  | `@anita:` (no task after the colon) | () | `@anita:` |
  | `@anita to audit colour contrast` (no colon; `@anita` is not a name group) | () | `@anita to audit colour contrast` |
- **Steps:**
  1. Call `split_owner(input)` for each row.
- **Expected:** as in the table.
- **Automation:** tests/unit/test_owners.py::test_malformed_handles_are_unassigned
- **Status:** Ready

### TC-OWN-055: Handle pattern accepts dots, hyphens and digits after the first letter
- **REQ:** REQ-1.9
- **Rule:** O-1 step 1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `@priya.n-2: send the deck`
- **Steps:**
  1. Call `split_owner("@priya.n-2: send the deck")`.
- **Expected:** phrases = (`@priya.n-2`,); task = `send the deck`.
- **Automation:** tests/unit/test_owners.py::test_handle_allows_dot_hyphen_digit
- **Status:** Ready

### TC-OWN-056: Empty item text
- **REQ:** REQ-1.10
- **Rule:** O-1 step 2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `""`
- **Steps:**
  1. Call `split_owner("")`.
- **Expected:** phrases = (); task = `""`.
- **Automation:** tests/unit/test_owners.py::test_empty_text_is_unassigned
- **Status:** Ready

### TC-OWN-057: First " to " inside a "(with …)" suffix breaks the owner expression
- **REQ:** REQ-1.10, REQ-3.5
- **Rule:** O-1 step 2, step 3, step 4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Lena (with the team to help) to collect feedback`
- **Steps:**
  1. Call `split_owner("Lena (with the team to help) to collect feedback")`.
- **Expected:** phrases = (); task = `Lena (with the team to help) to collect feedback` (the first ` to ` gives owner part `Lena (with the team`, which is not a valid owner expression).
- **Automation:** tests/unit/test_owners.py::test_to_inside_with_suffix_makes_line_unassigned
- **Status:** Ready

### TC-OWN-058: "&" without surrounding spaces still splits
- **REQ:** REQ-3.4
- **Rule:** O-1 step 5
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Anita&Rahul to agree on the component API`
- **Steps:**
  1. Call `split_owner("Anita&Rahul to agree on the component API")`.
- **Expected:** phrases = (`Anita`, `Rahul`); task = `agree on the component API` (O-1 step 3 joins names "by `&`"; only ` and ` requires spaces).
- **Automation:** tests/unit/test_owners.py::test_ampersand_without_spaces_splits
- **Status:** Ready

### TC-OWN-059: Placeholder combined with a name in a multi-owner phrase
- **REQ:** REQ-3.3, REQ-3.4
- **Rule:** O-1 step 3, step 5
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Priya & Everyone to review the prototype`; `Team and Sam to decide on the launch date`
- **Steps:**
  1. Call `split_owner(input)` for each value.
- **Expected:** Not specified. O-1 lists a placeholder only as a whole owner expression. A capitalised placeholder also fits the name-group grammar, which would give phrases (`Priya`, `Everyone`) and an owner "Everyone" not in roster; REQ-3.3 says such phrases are unassigned. See Spec gaps.
- **Automation:** tests/unit/test_owners.py::test_placeholder_inside_multi_owner_phrase
- **Status:** Blocked – spec gap

### TC-OWN-060: Names with non-ASCII capitals
- **REQ:** REQ-1.9
- **Rule:** O-1 step 3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Émile to review the contract`; `Łukasz to deploy the beta`
- **Steps:**
  1. Call `split_owner(input)` for each value.
- **Expected:** Not specified. Spec O-1 says "capitalised word"; plan.md's NAME_GROUP uses `[A-Z]`, which rejects `É`/`Ł` and would make the whole line unassigned. Valid owner or unassigned? See Spec gaps.
- **Automation:** tests/unit/test_owners.py::test_non_ascii_capitalised_name
- **Status:** Blocked – spec gap

### TC-OWN-061: Names with apostrophes or hyphens
- **REQ:** REQ-1.9
- **Rule:** O-1 step 3
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `Sean O'Brien to review the contract`; `Anne-Marie to deploy the beta`
- **Steps:**
  1. Call `split_owner(input)` for each value.
- **Expected:** Not specified. plan.md's NAME_GROUP accepts `'`, `’` and `-` inside a capitalised word, but spec O-1 only says "capitalised word (`Priya`, `Okafor`)". The requirements/spec must confirm that phrases = (`Sean O'Brien`,) and (`Anne-Marie`,). See Spec gaps.
- **Automation:** tests/unit/test_owners.py::test_apostrophe_and_hyphen_names
- **Status:** Blocked – spec gap

## Spec gaps
- TC-OWN-018: spec O-1 step 3 makes a placeholder line (`Everyone to …`, `Team to …`, `Someone to …`, `TBD to …`) unassigned but does not say what `task` is: the text after ` to ` (`review the prototype before the next review`) or the whole line (REQ-1.10 style). This changes the stored task and the REQ-5.5 dedup key for unassigned items. Question for requirements.md / spec O-1.
- TC-OWN-045: O-3 `first_name` does not define the result for an empty or whitespace-only string (return `""` or raise `ValueError`?). Question for spec O-3.
- TC-OWN-059: a placeholder inside a multi-owner phrase (`Priya & Everyone to …`, `Team and Sam to …`) is not covered: is the placeholder dropped (Priya only), is the line unassigned, or is "Everyone" treated as a name (owner not in roster)? REQ-3.3 vs REQ-3.4 interaction. Question for requirements.md.
- TC-OWN-060: spec O-1 "capitalised word" does not say whether non-ASCII capitals (`Émile`, `Łukasz`) count; plan.md's `[A-Z]` regex would make such lines unassigned. Question for spec O-1 (REQ-12.2 requires UTF-8 safety).
- TC-OWN-061: spec O-1 does not say whether apostrophes or hyphens are allowed inside a name token (`O'Brien`, `Anne-Marie`); only plan.md's regex allows them. Question for spec O-1, so the spec and the plan agree.
