# Spec — cli + config (`src/actiontrack/cli.py`, `src/actiontrack/config.py`)

Status: Draft · Implements: REQ-6, 7, 8, 9, 10 (command surface), REQ-11.1–11.2, REQ-12.2, 12.3

## C-1 Command surface (Typer app `app`, entry point `actiontrack = "actiontrack.cli:app"`)
Global options are set on the root callback and must come before the command:
```
actiontrack [--db PATH] [--people PATH] [--today YYYY-MM-DD] <command>

  ingest <folder>
  list [--owner NAME] [--status open|done|overdue] [--due-before YYYY-MM-DD] [--json]
  done <id>
  assign <id> <owner>
  followup <owner>
```

## C-2 Configuration resolution (`config.py`, REQ-11.2)
```python
@dataclass(frozen=True)
class Settings: db_path: Path; people_path: Path; drafts_dir: Path; today: date
def load_settings(db: Path | None, people: Path | None, today: str | None, env: Mapping[str,str], cwd: Path, clock: Callable[[], date]) -> Settings
```
Precedence: flag > env var > default.
| Setting | Flag | Env | Default |
|---|---|---|---|
| DB | `--db` | `ACTIONTRACK_DB` | `<cwd>/.actiontrack/actiontrack.db` |
| People | `--people` | — | `<cwd>/people.yaml` |
| Today | `--today` | `ACTIONTRACK_TODAY` | `clock()` (system date) |
| Drafts | — | — | `<cwd>/.actiontrack/drafts` (D23, independent of `--db`) |
An invalid `--today`/`ACTIONTRACK_TODAY` value (anything other than `YYYY-MM-DD`) → usage error, exit 2.

## C-3 people.yaml (REQ-11.1)
```yaml
sender:
  name: Your Name
people:
  - name: Priya Nair
    email: priya.nair@example.com
```
```python
@dataclass(frozen=True)
class People:
    sender_name: str | None
    emails: Mapping[str, str]      # casefolded full name → email
    def email_for(self, name: str) -> str | None
def load_people(path: Path) -> People   # missing file ⇒ empty People; bad YAML/schema ⇒ ConfigError
```
- `load_people` is called only by `followup`. Other commands work without people.yaml.
- The repository ships `people.example.yaml` with the fixture names and `@example.com` addresses.
  `people.yaml` and `.actiontrack/` are listed in `.gitignore`.

## C-4 Command behaviour
| Command | Calls | Output | Exit |
|---|---|---|---|
| `ingest` | `ingest.run_ingest` | summary (ingest spec I-5) | `summary.exit_code` |
| `list` | `query.match_owner(allow_unassigned=True)`, `select_items`, `sort_items`, table or JSON | table / JSON | 0 |
| `done` | `store.mark_done` | `Marked #<id> as done: <task>` or `#<id> is already done.` | 0 |
| `assign` | `query.match_owner(allow_unassigned=False)`, `store.assign` | `Assigned #<id> to <name>` (+ ` (merged into #<sid>)` when merged) | 0 |
| `followup` | `query.match_owner(allow_unassigned=False)`, `followup.build_followup`, `write_draft` | followup spec F-6 | 0 |
The store is opened per command and closed in a `finally` block.

## C-5 Errors and exit codes
- `ActionTrackError` subclasses (FolderNotFound, ItemNotFound, UnknownOwner, AmbiguousOwnerArg,
  ConfigError, StoreError) → `Error: <message>` on stderr, exit **1**.
- Usage errors (unknown option, invalid `--status` choice, malformed date, non-integer id) → Typer/Click
  usage message, exit **2**. (REQ-7.7 requires only a non-zero exit.)
- Any other exception → `Error: unexpected failure: <exc>` on stderr, exit 1. A traceback is shown only
  when `ACTIONTRACK_DEBUG=1`.

## C-6 Console and encoding (REQ-12.2)
At startup, `sys.stdout`/`sys.stderr` are reconfigured with `encoding="utf-8", errors="replace"` when
supported, so `—` and `…` never crash on Windows cp1252 consoles. All output goes through a single
`rich.Console`. Colour is disabled automatically when output is not a TTY (rich default).

## C-7 Determinism (REQ-12.3)
No command reads the clock except through `Settings.today`. No command reads files other than the
given folder, the DB and people.yaml.

## Tests (`tests/cli/test_cli.py`, `typer.testing.CliRunner`, tmp DB via `--db`, `--today 2026-10-15`)
- Full flow on fixtures: `ingest` (exit 0) → `list --json` → `done <id>` → `list --status done` contains it.
- `ingest` missing folder → exit 1, stderr "Error:".
- `list --owner Priya` → exit 1 listing Priya Nair, Priya Shah. `--owner unassigned` works.
- `list --status bogus` → exit 2. `--due-before 2026-13-01` → exit 2.
- `done 9999` → exit 1. `done <id>` twice → second prints already done, exit 0.
- `assign <ambiguous id> "Priya Shah"` → owner updated, or a merge message.
- `followup "Priya Nair"` with tmp people.yaml → draft file exists, JSON keys valid, exit 0.
  `followup unassigned` → exit 1.
- Env: `ACTIONTRACK_TODAY=2026-10-15` equals `--today 2026-10-15`. The flag beats the env var.
- Output containing `—` succeeds when stdout encoding is cp1252 (subprocess test on Windows CI).
