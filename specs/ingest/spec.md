# Spec — ingest (`src/actiontrack/ingest.py`)

Status: Draft · Implements: REQ-2.2, 2.4, 2.5, REQ-3.1, REQ-5.10, 5.11, REQ-6.1, REQ-12.1

## Public interface
```python
@dataclass
class IngestSummary:
    notes_parsed: int
    skipped: list[SkippedNote]        # sorted by file
    ignored: int                      # non-.md files + subfolders
    items_new: int
    items_updated: int                # existing items whose due/status changed (UpsertOutcome.changed)
    duplicate_mentions: int           # MERGED outcomes
    already_seen: int                 # ALREADY_SEEN outcomes (re-ingest)
    warnings: list[Warning_]          # sorted by (file, line or 0, code)
    @property
    def exit_code(self) -> int        # 0 if notes_parsed ≥ 1 else 1 (REQ-5.11)

def run_ingest(folder: Path, store: Store) -> IngestSummary   # raises FolderNotFound
class FolderNotFound(ActionTrackError): ...
```

## I-1 Folder scan (REQ-2.4, 6.1)
- `folder` missing or not a directory → `FolderNotFound` (CLI exit 1).
- Direct children only. Files whose suffix is `.md` (case-insensitive) are processed in sorted file-name
  order. All other entries (other files, subdirectories) are counted in `ignored` and never opened.

## I-2 Pass 1: parse (REQ-2.1, 2.2, 2.5)
For each `.md` file:
- read bytes; an `OSError` → `SkippedNote(file, "unreadable: <strerror>")`;
- `note_parser.parse_note(name, data)` inside `try/except Exception` → `SkippedNote(file, "parse error: <exc>")`;
- collect `ParsedNote`s and `SkippedNote`s, and copy each ParsedNote's warnings into the summary.

## I-3 Roster (REQ-3.1)
`roster = store.roster() ∪ {attendees of every ParsedNote in this batch}`. New names are persisted with
`store.add_to_roster` before pass 2. So a note without attendees can resolve against names from any
other note, earlier or later in the batch, or from previous runs.

## I-4 Pass 2: resolve and store (REQ-1.9, 3.x, 4.x, 5.x)
Inside one `store.transaction()`, notes are processed in `(meeting_date, file)` order. For each RawItem:
1. `split = owners.split_owner(raw.text)`.
2. `due = dates.extract_due(split.task, note.meeting_date)`.
3. If `split.phrases` is empty → one owner `UNASSIGNED`. Else, for each phrase →
   `owners.resolve_owner(phrase, note.attendees, roster)`.
4. Warnings (file + line): `AMBIGUOUS_OWNER` ("'Priya' could be Priya Nair, Priya Shah"),
   `OWNER_NOT_IN_ROSTER` ("'Bob' is not a known attendee"), `UNPARSED_DUE` ("could not read due date
   'before cutover'"). A line split into 2 owners emits its due warning once.
5. For each owner, build `ParsedItem(owner, task=due.task, due=due.due, due_raw=due.due_raw,
   mention=Mention(file, raw.line, raw.line_text, note.title, note.meeting_date, raw.checked))` and call
   `store.upsert`. Tally the outcomes.

Mention identity includes `line_text`. When one line splits into two owners, both mentions share
`(file, line, line_text)`. To keep them distinct, the mention's stored `line_text` is suffixed with
`" #<owner index>"` for index ≥ 1. (This is internal; it is not shown to users.)

## I-5 Summary output (rendered by cli, REQ-5.10)
```
Ingested 31 notes from <folder>  (4 skipped, 1 ignored)
Items: 97 new, 12 updated, 18 duplicate mentions, 0 already ingested
Skipped:
  2026-09-09-notes-final-v2.md — empty file
  …
Warnings (n):
  2026-09-17-billing-migration-sync.md:10  ambiguous-owner  'Priya' could be Priya Nair, Priya Shah
  …
```
(The numbers above are only illustrative. Exact fixture counts are pinned by the integration test once
the implementation exists.)

## Tests
- Unit (`tests/unit/test_ingest.py`, tmp folders): missing folder → FolderNotFound. A folder with only bad
  notes → exit_code 1. A `.txt` file and a subdir count as ignored. A parser exception (monkeypatched) →
  that file is skipped with `parse error:` and others continue.
- Integration (`tests/integration/test_ingest_fixtures.py`, fixtures folder, `--today 2026-10-15`):
  - 31 parsed, 4 skipped with the reasons in requirements §11, 1 ignored, exit 0;
  - every row of requirements §11 is asserted against `store.all_items()`;
  - a second ingest of the same folder → 0 new, 0 updated, 0 duplicate, all already_seen (REQ-5.9);
  - runtime < 2 s (REQ-12.1, loose assert).
