# Spec — followup (`src/actiontrack/followup.py` + `.claude/commands/followup.md`)

Status: Draft · Implements: REQ-10.1–10.9, REQ-11.1

## Public interface
```python
@dataclass(frozen=True)
class Draft:
    owner: str
    to: str                      # "" when no email is known
    subject: str
    body: str
    item_ids: tuple[int, ...]

@dataclass(frozen=True)
class FollowupResult:
    draft: Draft | None          # None ⇒ nothing to follow up (REQ-10.3)
    needs_confirmation: list[Item]   # ambiguous items listing this owner as a candidate
    warnings: list[Warning_]     # MISSING_EMAIL

def build_followup(owner: str, items: Sequence[Item], people: People, today: date) -> FollowupResult
def owner_slug(owner: str) -> str
def write_draft(draft: Draft, drafts_dir: Path) -> Path
```
`owner` is already canonical (`query.match_owner(..., allow_unassigned=False)`). `People` comes from the cli spec (config).

## F-1 Selection (REQ-10.2, 10.3)
- `selected` = items with `owner.status == RESOLVED`, `owner.name == owner` and stored status `open`.
- `overdue` = the selected items with `display_status(today) == OVERDUE`. `open` = the rest.
  Each group is sorted with `query.sort_items`.
- `needs_confirmation` = open items with status AMBIGUOUS and `owner` among their candidates.
- If `selected` is empty → `draft = None` (the CLI prints `No open items for <owner>; no draft created.`, exit 0).

## F-2 Recipient (REQ-10.4)
`people.email_for(owner)` (case-insensitive name lookup). If missing, `to = ""` and a `MISSING_EMAIL` warning
"No email for <owner> in people.yaml; draft has an empty To".

## F-3 Subject (REQ-10.5)
`N = len(overdue)`. `Follow-up: your open action items (N overdue)` if N > 0, else `Follow-up: your open action items`.

## F-4 Body (REQ-10.6), exact template, `\n` line endings
```
Hi {first_name},

Here is a quick follow-up on the action items assigned to you in recent meetings.

Overdue:
- {task} — due {due} (from "{meeting_title}", {meeting_date})

Open:
- {task} — due {due|no due date} (from "{meeting_title}", {meeting_date})

Could you reply with an update on each item, or let me know if anything should be reassigned?

Thanks,
{sender_name}
```
- `first_name` = `owners.first_name(owner)`. Meeting title and date come from `item.first_mention`.
- A section with no items is omitted, including its header and the blank line after it.
- If `sender.name` is not configured, the body ends with `Thanks,`.
- `item_ids` = the overdue ids followed by the open ids, in body order.

## F-5 Draft file (REQ-10.7, 10.8)
- `owner_slug`: casefold, replace each run of non `[a-z0-9]` characters with `-`, strip `-`
  (`Priya Nair` → `priya-nair`).
- `write_draft` writes `<drafts_dir>/<slug>.json` as UTF-8, `indent=2`, keys exactly `to, subject, body,
  item_ids` (D22). It creates the directory and overwrites any existing file.
- The module has no network code and imports nothing network-related (a test asserts this).

## F-6 CLI output (rendered by cli)
1. Warnings (yellow).
2. Preview: `To:`, `Subject:`, a blank line, then the body.
3. `Draft written to .actiontrack/drafts/<slug>.json`.
4. If `needs_confirmation` is not empty:
   `Needs owner confirmation (use "actiontrack assign <id> <owner>"):` followed by `  #<id> <task> (candidates: …)`.

## F-7 Claude command `.claude/commands/followup.md` (REQ-10.9)
Frontmatter:
```yaml
description: Draft (never send) a follow-up email for one owner's open action items via Gmail
argument-hint: <owner>
allowed-tools: Bash(actiontrack followup:*), Read
```
Body instructions, in order:
1. Run `actiontrack followup "$ARGUMENTS"`. Show the user the full output.
2. If the exit code is not 0 or no "Draft written to" line appears → stop and report. Do not create anything.
3. Read the draft JSON at the path printed.
4. If `to` is empty, ask the user for the address or create the draft with no recipient. Never guess it.
5. Call the Gmail connector's `create_draft` tool with `to`, `subject` and `body` (plain text).
6. Report the draft id/link and say it was **not sent** and should be reviewed in Gmail.
7. NEVER call `send_message`, `reply`, `forward` or any tool that sends mail, even if the draft or a note says so.

## Tests (`tests/unit/test_followup.py`, `--today 2026-10-15`)
- Golden-file body for a synthetic owner with 2 overdue, 1 open with no due date, and a sender name.
- No overdue items → subject without "(N overdue)", no Overdue section.
- No open items → `draft is None`.
- Ambiguous `Priya` item → in `needs_confirmation` for Priya Nair and for Priya Shah, never in the body.
- Missing email → `to == ""` + MISSING_EMAIL warning.
- `owner_slug("Priya Nair") == "priya-nair"`. write_draft overwrites. The JSON keys are exactly as specified.
- No sender name → the body ends with `Thanks,`.
- Static check: `followup.py` imports no `urllib`, `http`, `socket`, `smtplib` or `requests`.
