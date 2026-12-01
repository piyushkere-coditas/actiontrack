# Spec — owners (`src/actiontrack/owners.py`)

Status: Draft · Implements: REQ-1.9, REQ-1.10, REQ-3.1–3.6 · Pure module

## Public interface
```python
@dataclass(frozen=True)
class OwnerSplit:
    phrases: tuple[str, ...]   # empty ⇒ unassigned
    task: str                  # text after the owner phrase (still contains the due phrase)

def split_owner(text: str) -> OwnerSplit
def resolve_owner(phrase: str, attendees: Sequence[str], roster: Collection[str]) -> OwnerResult
def first_name(full_name: str) -> str
```

## O-1 `split_owner(text)` (REQ-1.9, 1.10, 3.3–3.5)
Applied in order. The first matching rule wins.
1. **Handle**: `^@(?P<h>[A-Za-z][\w.-]*):\s*(?P<task>.+)$` → phrases `("@h",)`, task.
2. **"to" split**: find the first ` to ` (lower-case, space-delimited). No match → `phrases=()`, task = text.
3. The owner part (before ` to `) must be a valid **owner expression**. Otherwise the whole line is
   unassigned: `phrases=()`, task = text. Valid owner expressions:
   - a placeholder `everyone|team|someone|tbd` (case-insensitive) → `phrases=()` (unassigned, REQ-3.3);
   - `<names> [(with <anything>)]`, where `<names>` is one or more *name tokens groups* joined by `&` or
     ` and `. A name group is 1–3 tokens, each either a capitalised word (`Priya`, `Okafor`) or a
     capital initial with a dot (`N.`).
4. `(with X)` suffix: removed from the owner part and prefixed to the task as `(with X) ` (REQ-3.5).
5. Names joined by `&` / ` and ` → one phrase each, in order (REQ-3.4).

The design rule in step 3 stops a line like `Send slides to Bob` from treating "Send slides" as an owner.
REQ-1.10 already covers this: such a line has no owner phrase.

## O-2 `resolve_owner(phrase, attendees, roster)` (REQ-3.2, 3.6)
All comparisons use casefold. Results use the canonical spelling from attendees or the roster.
Let `A` = attendees, `R` = roster (full names).

| Step | Phrase shape | Rule |
|---|---|---|
| 1 | `First X.` (initial) | candidates = people in A with that first name and a surname starting with X; if none, the same search in R |
| 2 | `@handle` | candidates = people in A whose first name = handle; if none, the same in R |
| 3 | 2–3 tokens, full name | exact match in A ∪ R → RESOLVED |
| 4 | single token | candidates = people in A with that first name |
| 5 | single token, step 4 empty | candidates = people in R with that first name |

Outcome for steps 1, 2, 4 and 5: exactly 1 candidate → `RESOLVED(name)`; ≥2 → `AMBIGUOUS(raw=phrase,
candidates=sorted)`; 0 (after the roster fallback) → step 7.
- Step 7 (not found): `RESOLVED(name=phrase as written, raw=phrase)`. A RESOLVED result with `raw` set
  means "owner not in roster". The caller emits `OWNER_NOT_IN_ROSTER`.
- The caller emits `AMBIGUOUS_OWNER` for AMBIGUOUS results.
- Step 4 takes precedence over the roster. If one Rahul attended, that Rahul is the owner, even though
  the roster holds two Rahuls.

## O-3 `first_name(full_name)` → first whitespace token.

## Tests (`tests/unit/test_owners.py`), using fixture-derived data
Roster R = {Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Anita Desai, Sam Okafor, Meera Iyer, Karan Joshi, Lena Fischer}.
- split: `Priya to send the revised quote to Acme by Friday` → (`Priya`,), task `send the revised quote to Acme by Friday`.
- split: `@anita: audit colour contrast on the dashboard by Mon` → (`@anita`,).
- split: `Anita & Rahul to agree on the component API by Wednesday` → (`Anita`, `Rahul`).
- split: `Lena (with Priya) to collect user feedback…` → (`Lena`,), task starts `(with Priya) collect`.
- split: `Everyone to review…`, `Team to decide…`, `Someone to update…`, `TBD to write…` → ().
- split: `Book the venue` → (), task unchanged. `Send slides to Bob` → (), task = whole text.
- resolve: `Priya N.` with A = both Priyas → Priya Nair. `Priya S.` → Priya Shah.
- resolve: `Priya`, A = {Priya Nair, Priya Shah, …} → AMBIGUOUS [Priya Nair, Priya Shah].
- resolve: `Priya`, A = {Priya Nair, Meera Iyer} → Priya Nair.
- resolve: `Rahul`, A = {Rahul Mehta, Anita Desai} → Rahul Mehta (attendee beats roster).
- resolve: `Sam`, A = () → Sam Okafor (roster). `Rahul`, A = () → AMBIGUOUS [Rahul Mehta, Rahul Verma].
- resolve: `@anita` → Anita Desai. `Bob` → RESOLVED name `Bob`, raw `Bob` (not in roster).
