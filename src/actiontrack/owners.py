"""Owner-phrase splitting and resolution (specs/owners/spec.md).

Pure module: no I/O.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Collection, Iterable, Sequence
from dataclasses import dataclass

from actiontrack.models import OwnerResult

HANDLE_RE = re.compile(r"^@(?P<h>[A-Za-z][\w.-]*):\s*(?P<task>.+)$")
_TOKEN = r"(?:[A-Z]\.|[A-Z][a-zA-Z'’-]*)"
NAME_GROUP = rf"{_TOKEN}(?:\s+{_TOKEN}){{0,2}}"
_JOIN = r"(?:\s*&\s*|\s+and\s+)"
OWNER_EXPR_RE = re.compile(
    rf"(?P<names>{NAME_GROUP}(?:{_JOIN}{NAME_GROUP})*)(?:\s*\((?P<with>with\s[^)]+)\))?"
)
_JOIN_RE = re.compile(_JOIN)
_INITIAL_RE = re.compile(r"^(?P<first>\S+)\s+(?P<initial>[A-Za-z])\.$")

PLACEHOLDERS = frozenset({"everyone", "team", "someone", "tbd"})


@dataclass(frozen=True)
class OwnerSplit:
    phrases: tuple[str, ...]
    task: str


def first_name(full_name: str) -> str:
    """O-3: the first whitespace token of a full name."""
    parts = full_name.split()
    return parts[0] if parts else ""


def _surname(full_name: str) -> str:
    parts = full_name.split()
    return parts[-1] if len(parts) > 1 else ""


def split_owner(text: str) -> OwnerSplit:
    """O-1: split `<owner-phrase> to <task>` or `@handle: <task>` (REQ-1.9, 1.10, 3.3–3.5)."""
    text = text.strip()
    if m := HANDLE_RE.match(text):
        return OwnerSplit((f"@{m['h']}",), m["task"].strip())
    idx = text.find(" to ")
    if idx < 0:
        return OwnerSplit((), text)
    owner_part, task = text[:idx].strip(), text[idx + 4 :].strip()
    if owner_part.casefold() in PLACEHOLDERS:
        return OwnerSplit((), task)
    m = OWNER_EXPR_RE.fullmatch(owner_part)
    if m is None:
        return OwnerSplit((), text)
    if m["with"]:
        task = f"({m['with']}) {task}"
    phrases = tuple(p.strip() for p in _JOIN_RE.split(m["names"]) if p.strip())
    return OwnerSplit(phrases, task)


def _unique(names: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for name in names:
        key = name.casefold()
        if key not in seen:
            seen.add(key)
            out.append(name)
    return out


def _candidates(
    pred: Callable[[str], bool], attendees: Sequence[str], roster: Collection[str]
) -> list[str]:
    """Attendees first; fall back to the roster only when no attendee matches."""
    found = _unique(n for n in attendees if pred(n))
    if found:
        return found
    return _unique(n for n in sorted(roster) if pred(n))


def _outcome(phrase: str, candidates: list[str]) -> OwnerResult:
    if len(candidates) == 1:
        return OwnerResult.resolved(candidates[0])
    if len(candidates) >= 2:
        return OwnerResult.ambiguous(phrase, tuple(candidates))
    return OwnerResult.resolved(phrase, raw=phrase)  # step 7: not in roster


def resolve_owner(phrase: str, attendees: Sequence[str], roster: Collection[str]) -> OwnerResult:
    """O-2: resolve one owner phrase against attendees, then the roster (REQ-3.2, 3.6)."""
    phrase = " ".join(phrase.split())

    if phrase.startswith("@"):  # step 2
        handle = phrase[1:].casefold()
        return _outcome(
            phrase, _candidates(lambda n: first_name(n).casefold() == handle, attendees, roster)
        )

    if m := _INITIAL_RE.match(phrase):  # step 1
        fn, initial = m["first"].casefold(), m["initial"].casefold()

        def has_initial(n: str) -> bool:
            return first_name(n).casefold() == fn and _surname(n)[:1].casefold() == initial

        return _outcome(phrase, _candidates(has_initial, attendees, roster))

    if len(phrase.split()) >= 2:  # step 3
        target = phrase.casefold()
        for name in [*attendees, *sorted(roster)]:
            if name.casefold() == target:
                return OwnerResult.resolved(name)
        return _outcome(phrase, [])

    target = phrase.casefold()  # steps 4–5
    return _outcome(
        phrase, _candidates(lambda n: first_name(n).casefold() == target, attendees, roster)
    )
