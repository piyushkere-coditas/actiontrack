# Plan — cli + config

Spec: [spec.md](spec.md) · Build order: **9 of 9** (C1 config can be built early, before followup) · Depends on: all modules · Status: Draft

## Goal
Wire everything into the `actiontrack` Typer app, with settings resolution, people.yaml loading,
error-to-exit-code mapping and Windows-safe UTF-8 output.

## Files
| File | Action |
|---|---|
| `src/actiontrack/config.py` | create (`Settings`, `load_settings`, `People`, `load_people`) |
| `src/actiontrack/cli.py` | create (Typer `app`, root callback, 5 commands, summary rendering) |
| `src/actiontrack/__main__.py` | create (`python -m actiontrack`, used by the subprocess encoding test) |
| `tests/unit/test_config.py` | create |
| `tests/cli/test_cli.py` | create (`CliRunner`) |
| `README.md` | create: install, the 5 commands with examples, people.yaml, `/followup` usage, never-sends note |

## Internal design
- Root `@app.callback()` stores `Settings` in `ctx.obj`. Commands read `ctx.obj`.
- `--today` is validated with a Typer callback that raises `typer.BadParameter` (exit 2). `--status` uses a `DisplayStatus` enum choice.
- A `_run(fn)` wrapper catches `ActionTrackError` → stderr `Error: …`, exit 1. Any other `Exception` → exit 1,
  with the traceback shown only if `ACTIONTRACK_DEBUG=1`.
- `_configure_stdio()` is called at import of `cli.main`. It reconfigures stdout and stderr to UTF-8 with `errors="replace"`.
- `render_ingest_summary(summary, console)` lives in cli (ingest spec I-5 format).

## Steps (test-first)
1. **C1** `config.py`: `load_settings` precedence (flag > env > default), invalid today → error, `load_people` (missing file → empty; bad YAML → ConfigError). Unit tests.
2. **C2** App skeleton: root callback, `_run` wrapper, `_configure_stdio`, `__main__.py`. Smoke test `actiontrack --help`.
3. **C3** `ingest` command and summary rendering. CLI test on fixtures (exit 0) and on a missing folder (exit 1).
4. **C4** `list` command: options → `match_owner`/`ListFilter`, table or `--json`. Tests for an ambiguous owner arg (exit 1) and a bad status/date (exit 2).
5. **C5** `done` and `assign` commands with their messages and exit codes.
6. **C6** `followup` command: renders F-6 output and writes the draft. `followup unassigned` → exit 1.
7. **C7** Full-flow CLI test (ingest → list → done → list --status done → followup). Env-vs-flag today test.
8. **C8** Subprocess test of `python -m actiontrack list` with `PYTHONIOENCODING=cp1252` (Windows-only marker) to confirm `—` output doesn't crash.
9. **C9** README.md.

## REQ coverage
REQ-6.1 (C3) · REQ-7.x (C4) · REQ-8.x (C5) · REQ-9.1, 9.3 (C5) · REQ-10.1, 10.3 (C6) · REQ-11.1, 11.2 (C1) · REQ-12.2 (C8) · REQ-12.3 (C1, no clock outside Settings) · REQ-12.4 (traceability check below; REQ-10.9 relies on followup F8).

## Done when
- All cli and config tests pass. The full `pytest`, `ruff check .`, `ruff format --check .` and `mypy src` runs are clean.
- `pip install -e .` exposes `actiontrack`, and a manual run on `tests/fixtures/notes` matches requirements §11.
- Final traceability check: every REQ id appears in at least one test's `req` marker (a small script in `tests/test_traceability.py`).

## Risks / notes
- **Global option placement**: Typer global options must come before the command. This is documented in the README and `--help`.
- **Console encoding on Windows**: the cp1252 encoding issue showed up in this very session, so C8 is a real regression guard, not a hypothetical one.
