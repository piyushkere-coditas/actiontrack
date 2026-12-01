# Plan — followup

Spec: [spec.md](spec.md) · Build order: **8 of 9** · Depends on: models, owners, query (`sort_items`), config (`People`, from the cli module) · Status: Draft

## Goal
Build the per-owner follow-up email (selection, subject, body), write the draft JSON, and add the
`/followup` Claude Code command that turns it into a Gmail draft and never sends it.

## Files
| File | Action |
|---|---|
| `src/actiontrack/followup.py` | create |
| `.claude/commands/followup.md` | create (spec F-7) |
| `tests/unit/test_followup.py` | create |
| `tests/unit/golden/followup_body.txt` | create (golden body) |
| `tests/unit/golden/.gitattributes` | create: `*.txt text eol=lf` |
| `tests/unit/test_followup_command.py` | create (static checks on `.claude/commands/followup.md`) |

## Internal design
- `build_followup` is pure. It returns a `FollowupResult` and does no file I/O.
- Body assembly: a list of sections joined with `"\n\n"`. Each section is a header line plus bullet lines.
  Empty sections are dropped before joining, which handles the "omit section" rule without special cases.
- `_bullet(item)` gives `- {task} — due {due or 'no due date'} (from "{title}", {date})`.
- `write_draft` is the only I/O function. It uses `Path.write_text(..., encoding="utf-8")`.
- `People` is imported from `config.py`. If config doesn't exist yet, a minimal `People` dataclass is
  implemented first as cli plan step C1.

## Steps (test-first)
1. **F1** Write the golden body file and a test for 2 overdue items, 1 open item with no due date, and a sender name.
2. **F2** Selection (F-1): resolved and open only, overdue/open split, sorting, `needs_confirmation` for ambiguous candidates, `None` when empty.
3. **F3** Subject (F-3) with and without overdue items. Missing-email warning (F-2).
4. **F4** Body template (F-4): omitted sections, no-sender sign-off, `item_ids` order.
5. **F5** `owner_slug` and `write_draft` (F-5): the exact JSON keys and overwrite behaviour.
6. **F6** Static test: `followup.py` imports no network modules (parse with `ast`).
7. **F7** Write `.claude/commands/followup.md` per F-7. Review it by hand against CLAUDE.md's hard rules: only `create_draft`, and no tool that sends.
8. **F8** Static test (`@pytest.mark.req("REQ-10.9")`): parse the command file's frontmatter. `allowed-tools` contains no Gmail tool other than `create_draft`, and the body names `create_draft` and never instructs a `send_message`/`reply`/`forward` call. Without it, REQ-10.9 has no automated test and the cli traceability check fails.

## REQ coverage
REQ-10.2, 10.3 (F2) · REQ-10.4 (F3) · REQ-10.5 (F3) · REQ-10.6 (F1, F4) · REQ-10.7 (F5) · REQ-10.8 (F6) · REQ-10.9 (F7, F8) · REQ-11.1 (People usage).

## Done when
- The golden test passes byte-for-byte. All spec tests pass.
- The command file exists, and its `allowed-tools` has no Gmail send tool.
- mypy and ruff are clean.

## Risks / notes
- **Gmail tool name**: the connector's `create_draft` tool name depends on the installed connector, so the command refers to it by function, not by its full MCP name. Check it manually in one live run with a test owner, after you approve.
- **Golden file line endings**: the golden file must use LF endings, enforced by `tests/unit/golden/.gitattributes`.
- **Spec vs requirements (resolved: D22, no `owner` key)**: spec F-5 writes an extra `owner` key, but REQ-10.7 and CLAUDE.md list only `{to, subject, body, item_ids}`. Either drop `owner` from the spec, or amend REQ-10.7 and the Decision log.
- **Drafts location (resolved: D23, always `./.actiontrack/drafts/`)**: cli spec C-2 puts drafts at `<db parent>/drafts`, so `--db elsewhere/x.db` moves them away from the `./.actiontrack/drafts/` named in CLAUDE.md and REQ-10.7. Confirm which one is intended.
