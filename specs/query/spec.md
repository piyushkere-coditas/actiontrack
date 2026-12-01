# Spec — query (`src/actiontrack/query.py`)

Status: Draft · Implements: REQ-7.1–7.7, owner matching for REQ-9.1 and REQ-10.1

## Public interface
```python
UNASSIGNED = "unassigned"

def match_owner(arg: str, known: Collection[str], allow_unassigned: bool) -> str   # canonical name or UNASSIGNED
class UnknownOwner(ActionTrackError): ...           # message: "No owner matches '<arg>'"
class AmbiguousOwnerArg(ActionTrackError):          # message lists candidates
    candidates: tuple[str, ...]

@dataclass(frozen=True)
class ListFilter:
    owner: str | None = None            # canonical name, UNASSIGNED, or None
    status: DisplayStatus | None = None
    due_before: date | None = None

def select_items(items: Iterable[Item], f: ListFilter, today: date) -> list[Item]
def sort_items(items: Iterable[Item]) -> list[Item]
def to_json(items: Sequence[Item], today: date) -> str
def render_table(items: Sequence[Item], today: date, console: Console) -> None
```

## Q-1 `match_owner` (REQ-7.4, 9.1, 10.1)
`known` = store roster ∪ owner names of RESOLVED items (this includes not-in-roster names).
1. `arg.casefold() == "unassigned"` → UNASSIGNED if `allow_unassigned`, else `UnknownOwner`.
2. Exact full-name match (casefold) → that name.
3. First-name match (casefold of `owners.first_name`): exactly one → that name; ≥2 → `AmbiguousOwnerArg`
   (e.g. `Priya` → Priya Nair, Priya Shah); none → `UnknownOwner`.

Spec decision (refines REQ-7.4): an owner argument that matches nobody is an error (exit 1), the same as
for `assign`. It does not silently return an empty list.

## Q-2 `select_items` (REQ-7.4–7.7)
Filters combine with AND:
- `owner = name` → items with `owner.status == RESOLVED` and `owner.name == name`. Ambiguous items are not
  included, even when the name is a candidate (consistent with REQ-10.2).
- `owner = UNASSIGNED` → items with status UNASSIGNED.
- `status = OPEN` → stored status `open` (includes overdue). `OVERDUE` → `display_status == OVERDUE`.
  `DONE` → stored `done`.
- `due_before = d` → `item.due is not None and item.due < d`.

## Q-3 `sort_items` (REQ-7.1)
Key: `(due is None, due or date.max, id)`.

## Q-4 Table (REQ-7.2), rich `Table`
| Column | Value |
|---|---|
| ID | `item.id` |
| Owner | `item.display_owner()` |
| Task | `item.task` (wraps, never truncated) |
| Due | ISO date, else `due_raw` in dim italics, else `—` |
| Status | `display_status(today)` |
| Source | `first_mention.file` |
- Overdue rows use style `bold red`. Done rows use `dim`.
- No rows → print `No items match.`, exit 0.

## Q-5 JSON (REQ-7.3)
A UTF-8 JSON array, `indent=2`, same order as the table:
```json
{"id": 3, "owner": "Priya Nair", "owner_status": "resolved", "candidates": [],
 "task": "send the revised quote to Acme", "due": "2026-09-04", "due_raw": null,
 "status": "done", "source": "2026-09-01-quote-portal-kickoff.md",
 "mentions": [{"file": "…", "line": 9, "meeting_title": "Quote portal kickoff",
               "meeting_date": "2026-09-01", "checked": false}]}
```
`owner` is the display owner string. `status` is the display status. An empty result is `[]`.

## Tests (`tests/unit/test_query.py`)
- match_owner: `priya nair` → Priya Nair. `Priya` → AmbiguousOwnerArg (2 candidates). `Sam` → Sam Okafor.
  `Zed` → UnknownOwner. `unassigned` with and without allow_unassigned.
- select: each status, due_before boundary (strictly before), no-due excluded by due_before, owner
  excludes ambiguous items, combined filters.
- sort: due ascending, no-due last, ties by id.
- to_json round-trips via `json.loads`. The keys are exactly the ones listed.
- render_table with a recording console: overdue row has red style; empty → "No items match.".
