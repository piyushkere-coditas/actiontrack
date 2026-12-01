"""Validate and export actiontrack test case documents.

Usage:
    python testcases.py check  specs/<module>/testcases.md [--requirements requirements.md]
    python testcases.py export specs/<module>/testcases.md [--out specs/<module>/testcases.csv]

The markdown format is described in ../references/format.md.
Stdlib only, so it runs before the project's own dependencies are installed.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED = ["REQ", "Type", "Priority", "Level", "Preconditions", "Test data", "Steps", "Expected", "Automation", "Status"]
ALLOWED = {
    "Type": {"Flow", "Positive", "Negative", "Edge", "Boundary", "State", "Idempotency", "Safety"},
    "Priority": {"P1", "P2", "P3"},
    "Level": {"Unit", "Integration", "CLI"},
    "Status": {"Ready", "Blocked – spec gap", "Blocked - spec gap", "Deprecated"},
}
PREFIXES = {"models": "MOD", "dates": "DAT", "owners": "OWN", "note_parser": "PAR", "store": "STO",
            "ingest": "ING", "query": "QRY", "followup": "FUP", "cli": "CLI"}
CSV_COLUMNS = ["ID", "Title", "Module", "Area", "REQ", "Rule", "Type", "Priority", "Level", "Preconditions",
               "Test Data", "Steps", "Expected Result", "Automation", "Status"]

TC_HEAD = re.compile(r"^###\s+(TC-([A-Z]+)-(\d{3})):\s*(.+?)\s*$")
AREA_HEAD = re.compile(r"^##\s+Area:\s*(.+?)\s*$")
FIELD = re.compile(r"^- \*\*(.+?):\*\*\s?(.*)$")
REQ_TOKEN = re.compile(r"REQ-(\d+)(?:\.(\d+))?(?:\s*[–-]\s*(?:(\d+)\.)?(\d+))?")


@dataclass
class Case:
    id: str
    prefix: str
    title: str
    area: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)


def requirement_ids(req_path: Path) -> list[str]:
    text = req_path.read_text(encoding="utf-8")
    return re.findall(r"^- (REQ-\d+\.\d+)", text, re.M)


def expand(text: str, known: list[str]) -> set[str]:
    """Expand 'REQ-4.1–4.7', 'REQ-1.4', 'REQ-8' into concrete ids (whole requirement = all its sub-ids)."""
    out: set[str] = set()
    for m in REQ_TOKEN.finditer(text):
        major, minor, major2, hi = m.group(1), m.group(2), m.group(3), m.group(4)
        if minor is None:
            out |= {k for k in known if k.startswith(f"REQ-{major}.")}
        elif hi is None:
            out.add(f"REQ-{major}.{minor}")
        else:
            if major2 is not None and major2 != major:
                raise ValueError(f"cross-requirement range not supported: {m.group(0)}")
            out |= {f"REQ-{major}.{n}" for n in range(int(minor), int(hi) + 1)}
    return out


def parse(md_path: Path) -> tuple[str, list[Case], list[str]]:
    lines = md_path.read_text(encoding="utf-8").splitlines()
    implements = ""
    cases: list[Case] = []
    area = ""
    current: Case | None = None
    last_field: str | None = None
    for i, line in enumerate(lines, 1):
        if line.startswith("Implements:") and not implements:
            implements = line.split(":", 1)[1]
            continue
        if m := AREA_HEAD.match(line):
            area, current, last_field = m.group(1), None, None
            continue
        if line.startswith("## ") or line.startswith("# "):
            current, last_field = None, None
            continue
        if m := TC_HEAD.match(line):
            current = Case(m.group(1), m.group(2), m.group(4), area, i)
            cases.append(current)
            last_field = None
            continue
        if current is None:
            continue
        if m := FIELD.match(line):
            last_field = m.group(1).strip()
            current.fields[last_field] = m.group(2).strip()
        elif last_field and (line.startswith("  ") or line.strip() == ""):
            prev = current.fields[last_field]
            current.fields[last_field] = (prev + "\n" + line.strip()).strip() if line.strip() else prev
    return implements, cases, lines


def check(md_path: Path, req_path: Path) -> int:
    known = requirement_ids(req_path)
    implements, cases, _ = parse(md_path)
    errors: list[str] = []
    module = md_path.parent.name
    prefix = PREFIXES.get(module)

    if not cases:
        errors.append("no test cases found (headings must look like '### TC-DAT-001: title')")
    seen: dict[str, int] = {}
    covered: set[str] = set()
    for c in cases:
        where = f"{c.id} (line {c.line})"
        if c.id in seen:
            errors.append(f"{where}: duplicate id, first at line {seen[c.id]}")
        seen.setdefault(c.id, c.line)
        if prefix and c.prefix != prefix:
            errors.append(f"{where}: prefix should be TC-{prefix}- for module '{module}'")
        if not c.area:
            errors.append(f"{where}: not under an '## Area: …' heading")
        for f in REQUIRED:
            if not c.fields.get(f):
                errors.append(f"{where}: missing field '{f}'")
        for f, allowed in ALLOWED.items():
            v = c.fields.get(f)
            if v and v not in allowed:
                errors.append(f"{where}: {f} '{v}' not in {sorted(allowed)}")
        try:
            reqs = expand(c.fields.get("REQ", ""), known)
        except ValueError as e:
            errors.append(f"{where}: {e}")
            reqs = set()
        if c.fields.get("REQ") and not reqs:
            errors.append(f"{where}: REQ field has no REQ ids")
        for r in sorted(reqs - set(known)):
            errors.append(f"{where}: {r} does not exist in {req_path.name}")
        auto = c.fields.get("Automation", "")
        if auto and not re.match(r"^tests/[\w/]+\.py::test_\w+$", auto):
            errors.append(f"{where}: Automation should look like tests/<layer>/test_x.py::test_behaviour")
        if c.fields.get("Status") != "Deprecated":
            covered |= reqs

    module_reqs = expand(implements, known) & set(known) if implements else set()
    if not implements:
        errors.append("no 'Implements:' line at the top of the document")
    missing = sorted(module_reqs - covered, key=lambda s: tuple(map(int, s[4:].split("."))))
    for r in missing:
        errors.append(f"coverage: {r} is implemented by this module but no active test case covers it")

    by_type: dict[str, int] = {}
    by_prio: dict[str, int] = {}
    for c in cases:
        by_type[c.fields.get("Type", "?")] = by_type.get(c.fields.get("Type", "?"), 0) + 1
        by_prio[c.fields.get("Priority", "?")] = by_prio.get(c.fields.get("Priority", "?"), 0) + 1
    print(f"{md_path}: {len(cases)} cases | types {dict(sorted(by_type.items()))} | priorities {dict(sorted(by_prio.items()))}")
    print(f"module REQs: {len(module_reqs)}, covered: {len(module_reqs) - len(missing)}")
    if errors:
        print(f"{len(errors)} problem(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("OK")
    return 0


def export(md_path: Path, out: Path) -> int:
    _, cases, _ = parse(md_path)
    module = md_path.parent.name
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_COLUMNS)
        for c in cases:
            g = c.fields.get
            w.writerow([c.id, c.title, module, c.area, g("REQ", ""), g("Rule", ""), g("Type", ""), g("Priority", ""),
                        g("Level", ""), g("Preconditions", ""), g("Test data", ""), g("Steps", ""), g("Expected", ""),
                        g("Automation", ""), g("Status", "")])
    print(f"wrote {len(cases)} cases to {out}")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "export"])
    ap.add_argument("testcases", type=Path)
    ap.add_argument("--requirements", type=Path, default=Path("requirements.md"))
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.command == "check":
        return check(a.testcases, a.requirements)
    return export(a.testcases, a.out or a.testcases.with_suffix(".csv"))


if __name__ == "__main__":
    sys.exit(main())
