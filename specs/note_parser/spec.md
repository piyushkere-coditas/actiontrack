# Spec — note_parser (`src/actiontrack/note_parser.py`)

Status: Draft · Implements: REQ-1.1–1.8, REQ-2.1, REQ-2.3 · Pure (takes bytes, never reads disk)

## Public interface
```python
def parse_note(file_name: str, data: bytes) -> ParsedNote | SkippedNote
```
`parse_note` does not resolve owners or due dates. It returns raw checkbox lines (`RawItem`).
Owner and due resolution need the roster, which ingest builds in pass 2.

## P-1 Decoding and fatal checks (REQ-1.3, 2.1)
Applied in order. Each failure returns `SkippedNote(file, reason)` with these fixed reason strings:

| Check | Reason |
|---|---|
| `data.strip()` is empty | `empty file` |
| contains a NUL byte (`\x00`) | `binary content` |
| `data.decode("utf-8-sig")` fails | `not valid UTF-8` |
| no header (P-2) | `no header` |
| header has no date value | `missing meeting date` |
| date value fails `dates.parse_meeting_date` | `unparseable meeting date: '<value>'` |
| frontmatter is not valid YAML or not a mapping | `invalid frontmatter` |

Lines are split with `str.splitlines()`, so LF and CRLF are both handled. Line numbers are 1-based.

## P-2 Header (REQ-1.1, 1.2)
- **Frontmatter**: the first line is `---`, ending at the next line that is exactly `---`.
  Parsed with `yaml.safe_load`. Keys are case-insensitive: `title`, `date`, `attendees` (a list, or a
  comma-separated string).
- **Line header**: otherwise, the *preamble* = lines before the first `## ` heading or the first checkbox
  line. In it:
  - `# Meeting: <title>` (or else the first `# ` heading) → title;
  - `Date: <value>` → date (key case-insensitive);
  - `Attendees: <a, b, c>` → attendees.
  A header exists only if a `Date:` line is present in the preamble.
- Attendees: split on `,`, strip, drop empties, de-duplicate keeping order. If there are none, the note
  is still parsed, with warning `MISSING_ATTENDEES` (line = None) (REQ-2.3).
- Title defaults to `""`.

## P-3 Region scanner (REQ-1.5, 1.7)
The body after the header is scanned line by line with this state:
- **Fence**: a line whose stripped form starts with ```` ``` ```` or `~~~` toggles fence mode. The closing
  fence must use the same character. Lines inside the fence are ignored.
- **HTML comment**: from `<!--` to `-->`, possibly multi-line. Lines in or touching a comment span are
  ignored. A single-line `<!-- … -->` is ignored.
- **Blockquote**: a line whose stripped form starts with `>` is ignored.
- **Checkbox**: `^\s*[-*+]\s+\[(?P<m>[ xX])\]\s+(?P<text>\S.*?)\s*$` → `RawItem(line, text,
  line_text=original line, checked = m in "xX")`. Any section, any indentation (REQ-1.5, 1.6).

## P-4 Non-item warnings (REQ-1.8)
Neither of these produces an item.
- **Table rows**: a table starts at a `|` line followed by a separator line (`|---|`). If its header row
  contains a cell `owner`, `action` or `task` (case-insensitive), every data row produces `TABLE_ROW_TASK`
  with that line number.
- **ACTION lines**: `^\s*ACTION:\s*\S` produces `ACTION_LINE`.
These rules apply only outside ignored regions.

## Tests (`tests/unit/test_note_parser.py`), reading fixture bytes in the test
- Skips: `2026-09-09-notes-final-v2.md` → `empty file`; `scratch.md` → `binary content`;
  `untitled.md` → `no header`; `2026-10-03-sales-pipeline.md` → `unparseable meeting date: 'sometime last week'`.
- Frontmatter: `2026-09-16-standup.md` → date 2026-09-16, attendees [Anita Desai, Lena Fischer, Meera Iyer], 2 items.
- CRLF + `[X]` + `*`/`+`: `2026-10-02-finance-sync.md` → 4 items, first checked, no `\r` in text.
- Date forms: `2026-09-09-qa-standup.md`, `2026-09-14-onboarding-flow-design.md` parse.
- Missing attendees: `2026-09-23-standup.md` → parsed, 2 items, one `MISSING_ATTENDEES` warning.
- Blockquote: `2026-09-21-incident-review.md` → 4 items. The quoted `Karan to refund … by Friday` line is excluded.
- Fence + comment: `2026-10-09-security-review.md` → 4 items. `Owner to remediate…` and `buy hardware tokens` are excluded.
- Offsite: `2026-09-30-q4-offsite.md` → 7 items (including the nested Karan line, `*` and `+`), one
  `TABLE_ROW_TASK` (Anita row), one `ACTION_LINE` (Karan circulate).
- Synthetic: an unclosed fence ignores everything after it; a multi-line comment is ignored; a BOM is handled.
