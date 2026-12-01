# Spec — store (`src/actiontrack/store.py`)

Status: Draft · Implements: REQ-5.1–5.9, REQ-8, REQ-9.2–9.3, roster persistence for REQ-3.1

## Public interface
```python
def normalize(task: str) -> str                         # pure, REQ-5.4
def owner_key(owner: OwnerResult) -> str                # pure, REQ-5.5

class UpsertKind(StrEnum): NEW = "new"; MERGED = "merged"; ALREADY_SEEN = "already_seen"
@dataclass(frozen=True)
class UpsertOutcome: kind: UpsertKind; item_id: int; changed: bool   # changed = due/status changed on an existing item

class Store:
    @classmethod
    def open(cls, path: Path) -> "Store"                # creates parent dirs + schema (REQ-5.1)
    def close(self) -> None
    def transaction(self) -> ContextManager[None]       # BEGIN … COMMIT / ROLLBACK
    def roster(self) -> set[str]
    def add_to_roster(self, names: Iterable[str], source_file: str) -> None
    def upsert(self, item: ParsedItem) -> UpsertOutcome
    def get(self, item_id: int) -> Item                 # raises ItemNotFound
    def all_items(self) -> list[Item]
    def mark_done(self, item_id: int) -> bool           # False if already done; raises ItemNotFound
    def assign(self, item_id: int, owner_name: str) -> int   # returns surviving id; raises ItemNotFound

class ItemNotFound(ActionTrackError): ...               # ActionTrackError defined in models
```

## S-1 Schema (SQLite, `PRAGMA foreign_keys=ON`, `PRAGMA user_version=1`)
```sql
CREATE TABLE items (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,      -- AUTOINCREMENT ⇒ ids never reused (REQ-5.2)
  owner_key      TEXT NOT NULL,
  owner_status   TEXT NOT NULL CHECK (owner_status IN ('resolved','ambiguous','unassigned')),
  owner_name     TEXT,                                   -- full name, or as-written when not in roster
  owner_raw      TEXT,
  candidates     TEXT NOT NULL DEFAULT '[]',             -- JSON array
  task           TEXT NOT NULL,                          -- display text from the first mention
  normalized_key TEXT NOT NULL,
  due_date       TEXT,                                   -- ISO or NULL, derived per S-4
  due_raw        TEXT,
  status         TEXT NOT NULL CHECK (status IN ('open','done')),
  closed_by      TEXT CHECK (closed_by IN ('note','cli')),
  UNIQUE (owner_key, normalized_key)
);
CREATE TABLE mentions (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id       INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  file          TEXT NOT NULL, line INTEGER NOT NULL, line_text TEXT NOT NULL,
  meeting_title TEXT NOT NULL, meeting_date TEXT NOT NULL,
  checked       INTEGER NOT NULL,
  due_date      TEXT, due_raw TEXT,
  UNIQUE (file, line, line_text)                         -- mention identity (REQ-5.9)
);
CREATE TABLE people (name TEXT PRIMARY KEY COLLATE NOCASE, first_seen_file TEXT NOT NULL);
```
A DB with an unknown `user_version` → `StoreError("unsupported database version")`.

## S-2 `normalize(task)` (REQ-5.4)
casefold → replace `—`, `–`, `-` with a space → replace every char matching `[^\w\s%&]` with a space →
split → drop tokens `a`, `an`, `the` → join with a single space.
`normalize` receives the task with the due phrase already removed by `dates.extract_due`.

## S-3 `owner_key(owner)` (REQ-5.5)
- RESOLVED → `p:` + casefold(name)
- AMBIGUOUS → `a:` + casefold(raw) + `|` + `,`.join(sorted casefold(candidates))
- UNASSIGNED → `u:`

## S-4 `upsert(item)` (REQ-5.5–5.9)
1. If a mention with the same `(file, line, line_text)` exists → `ALREADY_SEEN`, no changes.
2. Look up the item by `(owner_key, normalize(task))`.
3. Not found → insert the item (task = this task, status = `done`/closed_by=`note` if checked, else `open`)
   and the mention → `NEW`.
4. Found → insert the mention, then recompute:
   - **due**: `due_date`/`due_raw` come from the latest mention, ordered by `(meeting_date, file, line)`,
     that has a `due_date`. If no mention has one, `due_date = NULL` and `due_raw` = the latest non-null
     mention `due_raw` (REQ-5.6).
   - **status**: if any mention is checked and the status is `open` → `done`, closed_by=`note` (REQ-5.7).
     Never changes `done` → `open` (REQ-5.8).
   - → `MERGED`, `changed` = whether due_date, due_raw or status differs from before.
5. Because "latest" is computed from stored mention dates and not from processing order, ingesting files
   out of order gives the same result.

## S-5 `mark_done(id)` (REQ-8)
Unknown id → `ItemNotFound`. Already done → return False. Otherwise set `done`, closed_by=`cli`, return True.

## S-6 `assign(id, owner_name)` (REQ-9.1–9.3)
`owner_name` is already validated by the caller (query.match_owner).
1. Load the item (`ItemNotFound` if missing). Set owner to `RESOLVED(owner_name)`, recompute owner_key.
2. If another item has the same `(owner_key, normalized_key)` → **merge**: survivor = lower id. Move all
   mentions to the survivor. Status = done if either was done (closed_by: `cli` if either was cli, else
   `note`). Recompute due per S-4. Keep the survivor's task text. Delete the other item. Return the survivor id.
3. Otherwise update in place, return the same id.
All within one transaction.

## S-7 Loading
`all_items()` returns items ordered by id with their mentions ordered by `(meeting_date, file, line)`.
Candidates are decoded from JSON. Dates are parsed to `date`.

## Tests (`tests/unit/test_store.py`, tmp_path DBs)
- normalize: `send the revised quote to Acme` == `send revised quote to Acme —` → `send revised quote to acme`.
- normalize: `share first wireframes` ≠ `share updated wireframes`.
- owner_key for each status. Ambiguous keys are equal regardless of candidate order.
- upsert: new; same mention twice → ALREADY_SEEN (idempotent, REQ-5.9); dup on another file → MERGED.
- due: an older mention with due + a newer mention with due → newer wins. Inserting the newer one first
  gives the same result. A newer mention without due keeps the older due.
- status: a checked later mention closes the item. An unchecked mention after done stays done.
  `mark_done` then an unchecked mention → still done, closed_by=cli.
- ids never reused: create 3, merge 3 into 1 via assign, create new → id 4.
- assign: ambiguous `Priya` item for "sign off the cutover checklist" assigned to Priya Shah. With an
  existing Priya Shah item of the same text → merged into the lower id, mentions combined.
- mark_done / assign / get with unknown id → ItemNotFound.
- Schema created on first open in a missing directory.
