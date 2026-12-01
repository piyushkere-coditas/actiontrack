# Plan — models (+ project scaffold)

Spec: [spec.md](spec.md) · Build order: **1 of 9** · Depends on: nothing · Status: Draft

## Goal
Set up the project skeleton so that `pytest`, `ruff` and `mypy` run, then implement the shared
types every other module imports.

## Files
| File | Action |
|---|---|
| `pyproject.toml` | create: name `actiontrack`, Python ≥3.11, deps typer/pyyaml/rich, extras `dev` = pytest/ruff/mypy/types-PyYAML, script `actiontrack = "actiontrack.cli:app"`, ruff + mypy strict + pytest config (`testpaths = ["tests"]`, marker `req`) |
| `.gitignore` | create: `.actiontrack/`, `people.yaml`, `__pycache__/`, `.venv/`, `*.egg-info/`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/` |
| `people.example.yaml` | create: sender name placeholder plus the 9 fixture people with `@example.com` addresses |
| `src/actiontrack/__init__.py` | create: `__version__ = "0.1.0"` |
| `src/actiontrack/models.py` | create |
| `tests/conftest.py` | create: `FIXTURES = Path(__file__).parent / "fixtures" / "notes"`, `TODAY = date(2026, 10, 15)`, registers the `req` marker |
| `tests/unit/test_models.py` | create |

## Steps (test-first)
1. **M1 Scaffold**: pyproject, .gitignore, people.example.yaml, empty package, conftest. Check: `pip install -e .[dev]` succeeds, `pytest` collects 0 tests, ruff and mypy are clean.
2. **M2 Errors and enums**: `ActionTrackError`, `ConfigError`, `StoreError`, `OwnerStatus`, `ItemStatus`, `DisplayStatus`, `ClosedBy`, `WarningCode`.
3. **M3 Value types**: `Warning_`, `RawItem`, `ParsedNote`, `SkippedNote`, `DueResult`, `Mention`, `ParsedItem` (frozen, slots).
4. **M4 OwnerResult** with `__post_init__` invariants (M-2). Write the invariant tests first.
5. **M5 Item** with `display_status(today)`, `display_owner()`, `first_mention`. Write the tests first (M-1 cases).

## REQ coverage
M-1 → REQ-7.2, 7.5, 7.6 · M-2 → REQ-3.2 · WarningCode values → REQ-1.8, 2.3, 3.2, 4.5, 10.4.

## Done when
- All tests in the spec's test section pass, each tagged `@pytest.mark.req("REQ-x.y")`.
- `ruff check .`, `ruff format --check .` and `mypy src` are clean.
- No module imports anything outside the standard library except in later modules.

## Risks / notes
- `Warning_` is named to avoid shadowing the builtin. Keep that name everywhere.
- Python 3.11 `StrEnum` is required. Pin `requires-python = ">=3.11"`.
