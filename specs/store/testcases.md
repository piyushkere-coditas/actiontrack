# Test cases — store

Module: `store` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: not used (store never reads the clock; overdue is derived in models/query)
Implements: REQ-5.1–5.9, REQ-8, REQ-9.2–9.3, REQ-3.1

Conventions used below:
- `PI(owner, task, due, due_raw, file, line, line_text, meeting_date, checked, title)` = a `ParsedItem` built by hand. When `line_text` is omitted it is the fixture line text.
- `R(name)` = `OwnerResult(RESOLVED, name)`, `A(raw, [c1, c2])` = AMBIGUOUS, `U` = UNASSIGNED.
- Each case uses a fresh DB at `tmp_path/".actiontrack"/"actiontrack.db"` unless it says otherwise, and the store is closed at the end (important on Windows).

## Coverage map
| Item | Covered by |
|---|---|
| REQ-3.1 (roster persistence) | TC-STO-046, TC-STO-047 |
| REQ-5.1 | TC-STO-016, TC-STO-017 |
| REQ-5.2 | TC-STO-044, TC-STO-045 |
| REQ-5.3 | TC-STO-048, TC-STO-049 |
| REQ-5.4 | TC-STO-008 – TC-STO-012 |
| REQ-5.5 | TC-STO-011, TC-STO-013 – TC-STO-015, TC-STO-021 |
| REQ-5.6 | TC-STO-001 – TC-STO-005, TC-STO-024 – TC-STO-028 |
| REQ-5.7 | TC-STO-001, TC-STO-002, TC-STO-020, TC-STO-029 |
| REQ-5.8 | TC-STO-006, TC-STO-030, TC-STO-031 |
| REQ-5.9 | TC-STO-022, TC-STO-023, TC-STO-032 |
| REQ-8.1 | TC-STO-006, TC-STO-033 |
| REQ-8.2 | TC-STO-034, TC-STO-035 |
| REQ-9.2 | TC-STO-007, TC-STO-038 – TC-STO-042 |
| REQ-9.3 | TC-STO-043 |
| Rule S-1 | TC-STO-016 – TC-STO-019, TC-STO-041 |
| Rule S-2 | TC-STO-008 – TC-STO-012 |
| Rule S-3 | TC-STO-013 – TC-STO-015 |
| Rule S-4 | TC-STO-001 – TC-STO-005, TC-STO-020 – TC-STO-032, TC-STO-050 |
| Rule S-5 | TC-STO-033 – TC-STO-035 |
| Rule S-6 | TC-STO-007, TC-STO-036 – TC-STO-043 |
| Rule S-7 | TC-STO-048, TC-STO-049 |
| §11 revised quote chain (09-01 / 09-08 / 09-15) | TC-STO-001 |
| §11 cloud budget chain (09-01 / 09-15 / 09-22) | TC-STO-002 |
| §11 updated wireframes (09-15 / 09-22) | TC-STO-003 |
| §11 first vs updated wireframes stay separate | TC-STO-011 |
| §11 freeze invoice edits (09-29 / 10-08) | TC-STO-004 |
| §11 ambiguous "Priya to sign off…" (09-17) | TC-STO-007 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | 7 | | P1 | 30 |
| Positive | 17 | | P2 | 16 |
| Boundary | 3 | | P3 | 5 |
| Negative | 7 | | | |
| Edge | 6 | | | |
| State | 6 | | | |
| Idempotency | 3 | | | |
| Safety | 2 | | | |

## Area: Item lifecycle across meetings (business flows)

### TC-STO-001: The revised-quote item repeated in three meetings becomes one done item
- **REQ:** REQ-5.5, REQ-5.6, REQ-5.7
- **Rule:** S-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Priya Nair") for all three
  | # | File | Line | Line text | Meeting | Task (after due removal) | Due | Checked |
  |---|---|---|---|---|---|---|---|
  | 1 | 2026-09-01-quote-portal-kickoff.md | 9 | `- [ ] Priya to send the revised quote to Acme by Friday` | 2026-09-01 | send the revised quote to Acme | 2026-09-04 | no |
  | 2 | 2026-09-08-quote-portal-weekly.md | 9 | `- [ ] Priya N. to send revised quote to Acme — by Friday` | 2026-09-08 | send revised quote to Acme | 2026-09-11 | no |
  | 3 | 2026-09-15-quote-portal-weekly.md | 9 | `- [x] Priya to send the revised quote to Acme` | 2026-09-15 | send the revised quote to Acme | None | yes |
- **Steps:**
  1. Upsert rows 1, 2, 3 in order and record each outcome.
  2. Call `all_items()`.
- **Expected:** outcomes NEW (changed False), MERGED (changed True: due 09-04 → 09-11), MERGED (changed True: status → done); exactly 1 item; owner Priya Nair; task "send the revised quote to Acme"; due 2026-09-11 (latest mention that has a due); status done; closed_by note; 3 mentions ordered 09-01, 09-08, 09-15.
- **Automation:** tests/unit/test_store.py::test_flow_revised_quote_chain_single_done_item
- **Status:** Ready

### TC-STO-002: An item first logged without a due date gets one later, then is closed
- **REQ:** REQ-5.6, REQ-5.7
- **Rule:** S-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Sam Okafor")
  | # | File | Line | Meeting | Task | Due | Checked |
  |---|---|---|---|---|---|---|
  | 1 | 2026-09-01-quote-portal-kickoff.md | 12 | 2026-09-01 | confirm cloud budget with finance | None | no |
  | 2 | 2026-09-15-quote-portal-weekly.md | 11 | 2026-09-15 | confirm cloud budget with finance | 2026-09-18 | no |
  | 3 | 2026-09-22-quote-portal-weekly.md | 10 | 2026-09-22 | confirm cloud budget with finance | None | yes |
- **Steps:**
  1. Upsert row 1, then `get(id)`.
  2. Upsert row 2, then `get(id)`.
  3. Upsert row 3, then `get(id)`.
- **Expected:** after 1: open, due None. After 2: open, due 2026-09-18, outcome MERGED changed True. After 3: done, closed_by note, due still 2026-09-18, outcome MERGED changed True. Same id throughout.
- **Automation:** tests/unit/test_store.py::test_flow_due_added_later_then_closed
- **Status:** Ready

### TC-STO-003: A repeated item with a new due date takes the latest meeting's due
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Anita Desai"); task "share updated wireframes"
  | File | Line | Meeting | Due |
  |---|---|---|---|
  | 2026-09-15-quote-portal-weekly.md | 10 | 2026-09-15 | 2026-09-17 |
  | 2026-09-22-quote-portal-weekly.md | 9 | 2026-09-22 | 2026-09-24 |
- **Steps:**
  1. Upsert both rows in order.
- **Expected:** one item, open, due 2026-09-24, 2 mentions.
- **Automation:** tests/unit/test_store.py::test_flow_latest_due_wins
- **Status:** Ready

### TC-STO-004: Same task and same due in two meetings merges without a change
- **REQ:** REQ-5.5, REQ-5.6
- **Rule:** S-4
- **Type:** Flow
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Karan Joshi"); task "freeze invoice edits"; due 2026-10-09; files 2026-09-29-billing-cutover-planning.md line 12 (meeting 2026-09-29) and 2026-10-08-billing-go-no-go.md line 11 (meeting 2026-10-08)
- **Steps:**
  1. Upsert both in order.
- **Expected:** second outcome MERGED with changed False; one item, open, due 2026-10-09, 2 mentions.
- **Automation:** tests/unit/test_store.py::test_flow_identical_repeat_no_change
- **Status:** Ready

### TC-STO-005: A later mention without a due date keeps the earlier due date
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Priya Nair"); task "prepare the renewal one-pager"
  | File | Line | Meeting | Due |
  |---|---|---|---|
  | 2026-09-28-acme-renewal-checkin.md | 12 | 2026-09-28 | 2026-10-02 |
  | 2026-10-14-acme-renewal-wrapup.md | 12 | 2026-10-14 | None |
- **Steps:**
  1. Upsert both in order.
- **Expected:** one item, open, due 2026-10-02, second outcome MERGED changed False.
- **Automation:** tests/unit/test_store.py::test_flow_later_mention_without_due_keeps_due
- **Status:** Ready

### TC-STO-006: An item closed from the CLI stays closed when a later note still lists it open
- **REQ:** REQ-5.8, REQ-8.1
- **Rule:** S-4, S-5
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item "fix the pagination bug" for R("Rahul Mehta") inserted from 2026-09-15-quote-portal-weekly.md line 12 (open, no due)
- **Test data:** later mention 2026-09-22-quote-portal-weekly.md line 12, unchecked, due 2026-09-23
- **Steps:**
  1. `mark_done(id)`.
  2. Upsert the later unchecked mention.
  3. `get(id)`.
- **Expected:** step 1 returns True; step 2 outcome MERGED; final status done, closed_by cli, due 2026-09-23 (due still recomputed), 2 mentions.
- **Automation:** tests/unit/test_store.py::test_flow_cli_done_survives_later_open_mention
- **Status:** Ready

### TC-STO-007: An ambiguous owner is fixed with assign and merges into the existing item
- **REQ:** REQ-9.2, REQ-5.5
- **Rule:** S-6
- **Type:** Flow
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:**
  - Item X: owner A("Priya", ["Priya Nair", "Priya Shah"]), task "sign off the cutover checklist", due 2026-09-21, file 2026-09-17-billing-migration-sync.md line 9, meeting 2026-09-17, unchecked.
  - Item Y: owner R("Priya Shah"), task "sign off the cutover checklist", due 2026-09-30, file `synthetic-2026-09-24.md` line 9, meeting 2026-09-24, unchecked.
- **Steps:**
  1. Upsert X (id 1), then Y (id 2). Confirm 2 items.
  2. `assign(1, "Priya Shah")`.
  3. `all_items()`; `get(2)`.
- **Expected:** step 2 returns 1; one item remains: id 1, owner R("Priya Shah"), owner_status resolved, candidates [], 2 mentions (09-17 then 09-24), due 2026-09-30 (latest mention), status open; `get(2)` raises ItemNotFound.
- **Automation:** tests/unit/test_store.py::test_flow_assign_ambiguous_merges_into_lower_id
- **Status:** Ready

## Area: Normalization

### TC-STO-008: Articles are dropped so "the"/no-"the" variants match
- **REQ:** REQ-5.4
- **Rule:** S-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | Expected |
  |---|---|
  | send the revised quote to Acme | send revised quote to acme |
  | send revised quote to Acme — | send revised quote to acme |
  | book a call with an investor | book call with investor |
  | The plan | plan |
- **Steps:**
  1. Call `normalize` for each input.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_store.py::test_normalize_drops_articles
- **Status:** Ready

### TC-STO-009: Dashes and punctuation become spaces and whitespace collapses
- **REQ:** REQ-5.4
- **Rule:** S-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Input | Expected |
  |---|---|
  | run the customer survey, results | run customer survey results |
  | go/no-go summary | go no go summary |
  | fix   pagination–bug | fix pagination bug |
  | review Anita's PR! | review anita s pr |
  | `  Update   CRM notes.  ` | update crm notes |
- **Steps:**
  1. Call `normalize` for each input.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_store.py::test_normalize_punctuation_and_whitespace
- **Status:** Ready

### TC-STO-010: "%" and "&" are kept by normalization
- **REQ:** REQ-5.4
- **Rule:** S-2
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `cut cloud costs by 10% — proposal`; `R&D budget`; `cut cloud costs by 20% — proposal`
- **Steps:**
  1. Call `normalize` for each.
- **Expected:** `cut cloud costs by 10% proposal`; `r&d budget`; `cut cloud costs by 20% proposal` (10% and 20% stay different keys).
- **Automation:** tests/unit/test_store.py::test_normalize_keeps_percent_and_ampersand
- **Status:** Ready

### TC-STO-011: Similar but different task texts stay separate items
- **REQ:** REQ-5.4, REQ-5.5
- **Rule:** S-2, S-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Anita Desai"); "share first wireframes" (2026-09-01-quote-portal-kickoff.md line 11) and "share updated wireframes" (2026-09-15-quote-portal-weekly.md line 10)
- **Steps:**
  1. Upsert both.
- **Expected:** both outcomes NEW; 2 items with different ids.
- **Automation:** tests/unit/test_store.py::test_similar_texts_not_merged
- **Status:** Ready

### TC-STO-012: Case and Unicode letters are handled by casefold
- **REQ:** REQ-5.4
- **Rule:** S-2
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** None
- **Test data:** `UPDATE THE CRM NOTES`; `update the crm notes`; `Straße review` vs `STRASSE review`
- **Steps:**
  1. Call `normalize` on each.
- **Expected:** first two both `update crm notes`; `Straße review` and `STRASSE review` both `strasse review`.
- **Automation:** tests/unit/test_store.py::test_normalize_casefold
- **Status:** Ready

## Area: Owner keys and dedup identity

### TC-STO-013: owner_key for each owner status
- **REQ:** REQ-5.5
- **Rule:** S-3
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:**
  | Owner | Expected key |
  |---|---|
  | R("Priya Nair") | p:priya nair |
  | R("Bob") (not in roster, raw "Bob") | p:bob |
  | A("Priya", ["Priya Shah", "Priya Nair"]) | a:priya\|priya nair,priya shah |
  | U | u: |
- **Steps:**
  1. Call `owner_key` for each owner.
- **Expected:** each returns the Expected column.
- **Automation:** tests/unit/test_store.py::test_owner_key_per_status
- **Status:** Ready

### TC-STO-014: Ambiguous keys do not depend on candidate order or case
- **REQ:** REQ-5.5
- **Rule:** S-3
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** None
- **Test data:** A("Rahul", ["Rahul Verma", "Rahul Mehta"]); A("rahul", ["Rahul Mehta", "Rahul Verma"])
- **Steps:**
  1. Call `owner_key` on both.
- **Expected:** both equal `a:rahul|rahul mehta,rahul verma`.
- **Automation:** tests/unit/test_store.py::test_ambiguous_key_order_independent
- **Status:** Ready

### TC-STO-015: Same task text with different owners creates different items
- **REQ:** REQ-5.5
- **Rule:** S-3, S-4
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** task "review the schema mapping doc" with owners R("Rahul Verma"), R("Rahul Mehta"), A("Rahul", ["Rahul Mehta", "Rahul Verma"]), U — each from a different file/line
- **Steps:**
  1. Upsert all four.
- **Expected:** four NEW outcomes; four items.
- **Automation:** tests/unit/test_store.py::test_different_owner_keys_not_merged
- **Status:** Ready

## Area: Database creation and schema

### TC-STO-016: Opening a DB in a missing directory creates the directory and schema
- **REQ:** REQ-5.1
- **Rule:** S-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** `tmp_path/"a"/"b"` does not exist
- **Test data:** path `tmp_path/"a"/"b"/"actiontrack.db"`
- **Steps:**
  1. `Store.open(path)`; close.
  2. Inspect the file with sqlite3.
- **Expected:** the file exists; tables `items`, `mentions`, `people` exist; `PRAGMA user_version` = 1.
- **Automation:** tests/unit/test_store.py::test_open_creates_dirs_and_schema
- **Status:** Ready

### TC-STO-017: Reopening an existing DB keeps its data
- **REQ:** REQ-5.1
- **Rule:** S-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** one upserted item (TC-STO-003 row 1)
- **Steps:**
  1. Open, upsert, close.
  2. Open again, `all_items()`.
- **Expected:** one item with the same id and fields; no error about the schema.
- **Automation:** tests/unit/test_store.py::test_reopen_keeps_data
- **Status:** Ready

### TC-STO-018: A DB with an unknown schema version is refused
- **REQ:** REQ-5.1
- **Rule:** S-1
- **Type:** Negative
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** A sqlite file with `PRAGMA user_version = 99`
- **Test data:** that file path
- **Steps:**
  1. `Store.open(path)`.
- **Expected:** raises StoreError with message "unsupported database version"; the file is not modified (user_version still 99).
- **Automation:** tests/unit/test_store.py::test_unknown_schema_version_refused
- **Status:** Ready

### TC-STO-019: Deleting an item removes its mentions (foreign keys enforced)
- **REQ:** REQ-5.3
- **Rule:** S-1
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** State after TC-STO-007 step 2 (item 2 merged away)
- **Test data:** —
- **Steps:**
  1. Query `SELECT COUNT(*) FROM mentions WHERE item_id = 2` and `PRAGMA foreign_keys`.
- **Expected:** count 0 (mentions were moved to item 1, none orphaned); foreign_keys = 1.
- **Automation:** tests/unit/test_store.py::test_foreign_keys_enforced
- **Status:** Ready

## Area: Upsert outcomes

### TC-STO-020: A new checked item is stored as done by note
- **REQ:** REQ-5.7
- **Rule:** S-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Lena Fischer"), task "update the Acme account notes", file 2026-10-10-sales-weekly.md line 11, checked, meeting 2026-10-10
- **Steps:**
  1. Upsert; `get(id)`.
- **Expected:** outcome NEW, changed False; status done; closed_by note.
- **Automation:** tests/unit/test_store.py::test_new_checked_item_is_done
- **Status:** Ready

### TC-STO-021: A new unchecked item stores every field
- **REQ:** REQ-5.3, REQ-5.5
- **Rule:** S-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Sam Okafor"), task "snapshot the production DB before cutover", due None, due_raw "before cutover", file 2026-09-03-billing-migration-sync.md line 12, meeting 2026-09-03, title "Billing migration sync", unchecked
- **Steps:**
  1. Upsert; `get(id)`.
- **Expected:** outcome NEW; id 1; owner Sam Okafor (resolved); task as given; normalized key `snapshot production db before cutover`; due None; due_raw "before cutover"; status open; closed_by None; 1 mention with every field as given.
- **Automation:** tests/unit/test_store.py::test_new_item_fields
- **Status:** Ready

### TC-STO-022: Upserting the exact same mention again changes nothing
- **REQ:** REQ-5.9
- **Rule:** S-4
- **Type:** Idempotency
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** TC-STO-001 rows already upserted
- **Test data:** the same three rows
- **Steps:**
  1. Upsert the three rows again.
  2. `all_items()`.
- **Expected:** all three outcomes ALREADY_SEEN with changed False; still 1 item with 3 mentions; fields identical to before.
- **Automation:** tests/unit/test_store.py::test_same_mention_already_seen
- **Status:** Ready

### TC-STO-023: An edited line at the same position is a new mention
- **REQ:** REQ-5.9
- **Rule:** S-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Row 1 of TC-STO-003 upserted (due 2026-09-17)
- **Test data:** same file and line, line_text changed to `- [ ] Anita to share updated wireframes by Friday`, due 2026-09-18
- **Steps:**
  1. Upsert the edited mention.
- **Expected:** outcome MERGED (not ALREADY_SEEN); 2 mentions; due 2026-09-18 (same meeting date and file, so line order is equal — the later-inserted row with the same date/file/line is a tie; see Spec gaps) — this case asserts only the outcome and mention count.
- **Automation:** tests/unit/test_store.py::test_edited_line_is_new_mention
- **Status:** Ready

## Area: Due recomputation

### TC-STO-024: Inserting mentions out of date order gives the same due
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** the two rows of TC-STO-003, inserted 09-22 first, then 09-15
- **Steps:**
  1. Upsert in reverse order; `get(id)`.
- **Expected:** due 2026-09-24 (from the 09-22 meeting); second outcome MERGED changed False.
- **Automation:** tests/unit/test_store.py::test_due_independent_of_insert_order
- **Status:** Ready

### TC-STO-025: Ties on meeting date are broken by file name, then line number
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Sam Okafor"), task "rotate the staging credentials", meeting 2026-09-30 for all
  | File | Line | Due |
  |---|---|---|
  | a-note.md | 20 | 2026-10-05 |
  | b-note.md | 3 | 2026-10-07 |
  | b-note.md | 9 | 2026-10-06 |
- **Steps:**
  1. Upsert rows in the order 3, 1, 2; `get(id)`.
- **Expected:** due 2026-10-06 (latest = b-note.md line 9).
- **Automation:** tests/unit/test_store.py::test_due_tie_break_file_then_line
- **Status:** Ready

### TC-STO-026: due_raw is used only while no mention has a due date
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner R("Sam Okafor"), task "snapshot the production DB"
  | # | Meeting | Due | due_raw |
  |---|---|---|---|
  | 1 | 2026-09-03 | None | before cutover |
  | 2 | 2026-09-10 | None | before go-live |
  | 3 | 2026-09-17 | 2026-09-22 | None |
- **Steps:**
  1. Upsert row 1, `get`; row 2, `get`; row 3, `get`.
- **Expected:** after 1: due None, due_raw "before cutover". After 2: due None, due_raw "before go-live" (latest non-null), changed True. After 3: due 2026-09-22, due_raw None, changed True.
- **Automation:** tests/unit/test_store.py::test_due_raw_fallback
- **Status:** Ready

### TC-STO-027: An older mention with a due does not override a newer mention's due
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Boundary
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item with mention meeting 2026-10-06, due 2026-10-07 ("deploy the beta to staging", R("Rahul Mehta"), 2026-10-06-quote-portal-weekly.md line 9)
- **Test data:** older mention 2026-10-01-quote-portal-weekly.md line 10, meeting 2026-10-01, due 2026-10-02
- **Steps:**
  1. Upsert the older mention; `get(id)`.
- **Expected:** due stays 2026-10-07; outcome MERGED changed False.
- **Automation:** tests/unit/test_store.py::test_older_due_does_not_override
- **Status:** Ready

### TC-STO-028: changed is true only when due_date, due_raw or status actually changes
- **REQ:** REQ-5.6
- **Rule:** S-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** the outcomes collected in TC-STO-001, TC-STO-004, TC-STO-005, TC-STO-026
- **Steps:**
  1. Collect `changed` for each MERGED outcome.
- **Expected:** True for due changes and for open → done; False when due, due_raw and status are all unchanged; False for every NEW and ALREADY_SEEN outcome.
- **Automation:** tests/unit/test_store.py::test_changed_flag
- **Status:** Ready

## Area: Status rules

### TC-STO-029: Any checked mention closes an open item, regardless of order
- **REQ:** REQ-5.7
- **Rule:** S-4
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** "deploy the beta to staging" R("Rahul Mehta"): 2026-10-13 line 9 checked, then 2026-10-06 line 9 unchecked
- **Steps:**
  1. Upsert the checked 10-13 mention first, then the 10-06 unchecked one.
- **Expected:** item done after step 1 and still done after step 2; closed_by note.
- **Automation:** tests/unit/test_store.py::test_checked_mention_closes_item
- **Status:** Ready

### TC-STO-030: A later unchecked mention never reopens a note-closed item
- **REQ:** REQ-5.8
- **Rule:** S-4
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** TC-STO-001 completed (item done, closed_by note)
- **Test data:** new mention file `2026-09-29-synthetic.md` line 9 `- [ ] Priya to send the revised quote to Acme`, meeting 2026-09-29, unchecked
- **Steps:**
  1. Upsert it; `get(id)`.
- **Expected:** MERGED; status done; closed_by note; 4 mentions.
- **Automation:** tests/unit/test_store.py::test_done_sticky_after_note_close
- **Status:** Ready

### TC-STO-031: Status never goes from done to open in any store operation
- **REQ:** REQ-5.8
- **Rule:** S-4, S-6
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** A done item and an open item with the same text for different owners
- **Test data:** done item id 1 R("Priya Shah"); open item id 2 A("Priya", ["Priya Nair", "Priya Shah"])
- **Steps:**
  1. `assign(2, "Priya Shah")` (merges into 1).
  2. `get(1)`.
- **Expected:** survivor 1 is done; closed_by unchanged from item 1.
- **Automation:** tests/unit/test_store.py::test_done_never_reopened
- **Status:** Ready

## Area: mark_done

### TC-STO-032: Re-upserting after mark_done is idempotent and keeps cli as closer
- **REQ:** REQ-5.9, REQ-8.1
- **Rule:** S-4, S-5
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** One open item; `mark_done(id)` called
- **Test data:** the item's original mention
- **Steps:**
  1. Upsert the original mention again.
- **Expected:** ALREADY_SEEN; status done; closed_by cli.
- **Automation:** tests/unit/test_store.py::test_reupsert_after_mark_done
- **Status:** Ready

### TC-STO-033: mark_done closes an open item and records the CLI as closer
- **REQ:** REQ-8.1
- **Rule:** S-5
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Open item id 1
- **Test data:** id 1
- **Steps:**
  1. `mark_done(1)`; `get(1)`.
- **Expected:** returns True; status done; closed_by cli; other fields unchanged.
- **Automation:** tests/unit/test_store.py::test_mark_done_open_item
- **Status:** Ready

### TC-STO-034: mark_done on an already-done item is a no-op
- **REQ:** REQ-8.2
- **Rule:** S-5
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item id 1 closed by note (TC-STO-020)
- **Test data:** id 1
- **Steps:**
  1. `mark_done(1)` twice.
- **Expected:** both return False; closed_by stays note.
- **Automation:** tests/unit/test_store.py::test_mark_done_already_done
- **Status:** Ready

### TC-STO-035: mark_done, get and assign raise ItemNotFound for unknown ids
- **REQ:** REQ-8.2, REQ-9.3
- **Rule:** S-5, S-6
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** DB with items 1 and 2
- **Test data:** ids 0, 3, 9999, -1
- **Steps:**
  1. Call `mark_done(id)`, `get(id)`, `assign(id, "Sam Okafor")` for each id.
- **Expected:** every call raises ItemNotFound (a subclass of ActionTrackError); the DB is unchanged.
- **Automation:** tests/unit/test_store.py::test_unknown_id_item_not_found
- **Status:** Ready

## Area: assign and merge

### TC-STO-036: assign without a collision updates the owner in place
- **REQ:** REQ-9.2
- **Rule:** S-6
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item id 1: A("Rahul", ["Rahul Mehta", "Rahul Verma"]), task "review Anita's PR" (2026-10-07-standup.md line 9)
- **Test data:** owner "Rahul Mehta"
- **Steps:**
  1. `assign(1, "Rahul Mehta")`; `get(1)`.
- **Expected:** returns 1; owner R("Rahul Mehta"); owner_status resolved; candidates []; owner_raw None; mentions, due and status unchanged.
- **Automation:** tests/unit/test_store.py::test_assign_in_place
- **Status:** Ready

### TC-STO-037: assign an unassigned item to a person
- **REQ:** REQ-9.2
- **Rule:** S-6
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item id 1: U, task "update the CRM notes" (2026-09-10-acme-renewal-prep.md line 12)
- **Test data:** owner "Meera Iyer"
- **Steps:**
  1. `assign(1, "Meera Iyer")`; `get(1)`.
- **Expected:** returns 1; owner R("Meera Iyer"), resolved.
- **Automation:** tests/unit/test_store.py::test_assign_unassigned_item
- **Status:** Ready

### TC-STO-038: The lower id survives a merge even when the higher id is reassigned
- **REQ:** REQ-9.2
- **Rule:** S-6
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Item 1: R("Priya Shah") "sign off the cutover checklist" (task text "sign off the cutover checklist"); item 2: A("Priya", [Nair, Shah]) "sign off cutover checklist" (same normalized key)
- **Test data:** `assign(2, "Priya Shah")`
- **Steps:**
  1. Assign; `all_items()`.
- **Expected:** returns 1; only item 1 remains; its task text "sign off the cutover checklist" (survivor's text kept); mentions of both.
- **Automation:** tests/unit/test_store.py::test_merge_lower_id_survives
- **Status:** Ready

### TC-STO-039: Merged status and closed_by follow the done-if-either rule
- **REQ:** REQ-9.2
- **Rule:** S-6
- **Type:** State
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Fresh DB per row; item 1 R("Priya Shah") and item 2 ambiguous, same normalized task
- **Test data:**
  | Item 1 | Item 2 | Expected status | Expected closed_by |
  |---|---|---|---|
  | open | open | open | None |
  | done (note) | open | done | note |
  | open | done (cli) | done | cli |
  | done (note) | done (cli) | done | cli |
- **Steps:**
  1. Set up the row, `assign(2, "Priya Shah")`, `get(1)`.
- **Expected:** status and closed_by match the row.
- **Automation:** tests/unit/test_store.py::test_merge_status_rules
- **Status:** Ready

### TC-STO-040: Merged due date is recomputed from all combined mentions
- **REQ:** REQ-9.2, REQ-5.6
- **Rule:** S-6, S-4
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Item 1 (R Priya Shah) mention meeting 2026-09-24 due 2026-09-30; item 2 (ambiguous) mention meeting 2026-10-01 due None, due_raw "before cutover"
- **Test data:** `assign(2, "Priya Shah")`
- **Steps:**
  1. Assign; `get(1)`.
- **Expected:** due 2026-09-30; due_raw None; 2 mentions ordered 09-24, 10-01.
- **Automation:** tests/unit/test_store.py::test_merge_recomputes_due
- **Status:** Ready

### TC-STO-041: A failed merge leaves both items untouched
- **REQ:** REQ-9.2
- **Rule:** S-6, S-1
- **Type:** Safety
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Two items that would merge; the mention-move step patched to raise RuntimeError
- **Test data:** `assign(2, "Priya Shah")`
- **Steps:**
  1. Call assign and catch the error.
  2. `all_items()`.
- **Expected:** RuntimeError propagates; both items exist exactly as before (owner, mentions, status) — the transaction rolled back.
- **Automation:** tests/unit/test_store.py::test_merge_is_atomic
- **Status:** Ready

### TC-STO-042: assign to the same owner the item already has changes nothing
- **REQ:** REQ-9.2
- **Rule:** S-6
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Item 1 R("Sam Okafor")
- **Test data:** `assign(1, "Sam Okafor")`
- **Steps:**
  1. Assign; `get(1)`.
- **Expected:** returns 1; item identical to before.
- **Automation:** tests/unit/test_store.py::test_assign_same_owner_noop
- **Status:** Ready

### TC-STO-043: assign with an unknown id raises ItemNotFound and changes nothing
- **REQ:** REQ-9.3
- **Rule:** S-6
- **Type:** Negative
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** DB with item 1
- **Test data:** `assign(42, "Priya Nair")`
- **Steps:**
  1. Call assign.
- **Expected:** ItemNotFound; item 1 unchanged.
- **Automation:** tests/unit/test_store.py::test_assign_unknown_id
- **Status:** Ready

## Area: Ids

### TC-STO-044: Ids are sequential and never reused after a merge deletes an item
- **REQ:** REQ-5.2
- **Rule:** S-1, S-6
- **Type:** Boundary
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** items 1, 2, 3 where 3 merges into 1 via assign
- **Steps:**
  1. Create items 1, 2, 3.
  2. `assign(3, <owner of 1>)` so 3 merges into 1.
  3. Upsert a brand-new item.
- **Expected:** the new item gets id 4 (not 3).
- **Automation:** tests/unit/test_store.py::test_ids_never_reused
- **Status:** Ready

### TC-STO-045: Ids survive close and reopen
- **REQ:** REQ-5.2
- **Rule:** S-1
- **Type:** Idempotency
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** DB with items 1–3, item 3 merged away
- **Test data:** —
- **Steps:**
  1. Close and reopen the store.
  2. Upsert a new item.
- **Expected:** ids 1 and 2 unchanged; new item id 4.
- **Automation:** tests/unit/test_store.py::test_ids_stable_across_reopen
- **Status:** Ready

## Area: Roster

### TC-STO-046: Roster names are stored once, case-insensitively, with the first file seen
- **REQ:** REQ-3.1
- **Rule:** S-1
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** `add_to_roster(["Priya Nair", "Sam Okafor"], "2026-09-01-quote-portal-kickoff.md")`, then `add_to_roster(["priya nair", "Meera Iyer"], "2026-09-08-quote-portal-weekly.md")`
- **Steps:**
  1. Run both calls; `roster()`; read `people.first_seen_file`.
- **Expected:** roster = {"Priya Nair", "Sam Okafor", "Meera Iyer"} (original spelling kept); Priya Nair's first_seen_file = 2026-09-01-quote-portal-kickoff.md.
- **Automation:** tests/unit/test_store.py::test_roster_case_insensitive_first_seen
- **Status:** Ready

### TC-STO-047: Roster persists across store instances
- **REQ:** REQ-3.1
- **Rule:** S-1
- **Type:** Positive
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** TC-STO-046 state, store closed
- **Test data:** —
- **Steps:**
  1. Reopen; `roster()`.
- **Expected:** the same three names.
- **Automation:** tests/unit/test_store.py::test_roster_persists
- **Status:** Ready

## Area: Loading and data integrity

### TC-STO-048: all_items returns items by id with mentions in meeting order and typed fields
- **REQ:** REQ-5.3
- **Rule:** S-7
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** TC-STO-001 and TC-STO-007 data in one DB, inserted in shuffled order
- **Test data:** —
- **Steps:**
  1. `all_items()`.
- **Expected:** items ordered by ascending id; each item's mentions ordered by (meeting_date, file, line); `due` and mention `meeting_date` are `datetime.date`; candidates are tuples of str decoded from JSON; ambiguous owners keep raw and candidates.
- **Automation:** tests/unit/test_store.py::test_all_items_ordering_and_types
- **Status:** Ready

### TC-STO-049: get returns the same Item as all_items
- **REQ:** REQ-5.3
- **Rule:** S-7
- **Type:** Positive
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Any populated DB
- **Test data:** each existing id
- **Steps:**
  1. Compare `get(id)` with the matching element of `all_items()`.
- **Expected:** equal for every id.
- **Automation:** tests/unit/test_store.py::test_get_matches_all_items
- **Status:** Ready

### TC-STO-050: Task text with quotes and SQL fragments is stored verbatim
- **REQ:** REQ-5.3, REQ-5.5
- **Rule:** S-4
- **Type:** Safety
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** owner U; task `drop the "old" table'); DROP TABLE items;--` with an em dash variant `review Q4 — "final" numbers`
- **Steps:**
  1. Upsert both; `all_items()`; check the tables still exist.
- **Expected:** both items present with task text exactly as given; tables `items`, `mentions`, `people` intact.
- **Automation:** tests/unit/test_store.py::test_task_text_stored_verbatim
- **Status:** Ready

### TC-STO-051: Two owners split from one line are kept as two distinct mentions
- **REQ:** REQ-5.9
- **Rule:** S-4
- **Type:** Edge
- **Priority:** P2
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** 2026-09-18-design-review.md line 12 `- [ ] Anita & Rahul to agree on the component API by Wednesday`; owners R("Anita Desai") with line_text as is, R("Rahul Mehta") with line_text suffixed `" #1"` (per ingest spec I-4)
- **Steps:**
  1. Upsert both; upsert both again.
- **Expected:** first pass: two NEW items, one mention each; second pass: both ALREADY_SEEN.
- **Automation:** tests/unit/test_store.py::test_split_owner_mentions_distinct
- **Status:** Ready

### TC-STO-052: Display task text when mentions arrive out of order
- **REQ:** REQ-5.3
- **Rule:** S-4
- **Type:** Edge
- **Priority:** P3
- **Level:** Unit
- **Preconditions:** Empty DB
- **Test data:** TC-STO-001 rows inserted in order 3, 2, 1 (first inserted text "send the revised quote to Acme" from 09-15; chronologically first text from 09-01)
- **Steps:**
  1. Upsert in that order; read `task`.
- **Expected:** to be decided — the schema says task is "display text from the first mention", S-4 says it is set when the item is inserted. See Spec gaps.
- **Automation:** tests/unit/test_store.py::test_task_text_with_out_of_order_mentions
- **Status:** Blocked – spec gap

## Spec gaps
- **TC-STO-052:** Which task text is displayed when the chronologically first mention is ingested after a later one? The schema comment says "display text from the first mention", but S-4 step 3 sets it once at insert time and never updates it. Decide: (a) keep the text from the first *inserted* mention, or (b) recompute it from the earliest mention by (meeting_date, file, line).
- **TC-STO-023:** When an edited line has the same file, line and meeting date as the old mention, the two mentions tie on (meeting_date, file, line), so "latest" due is undefined. Decide a final tie-breaker (e.g. insertion order / mention id), or say that an edited line should replace the old mention.
- **TC-STO-042:** S-6 does not say what `assign` to the item's current owner does. This case assumes a no-op that returns the same id; confirm.
- **TC-STO-046:** S-1 stores `first_seen_file`, but the spec does not say which spelling wins when the same person appears with different casing. This case assumes the first spelling is kept (COLLATE NOCASE primary key ignores later inserts); confirm.
