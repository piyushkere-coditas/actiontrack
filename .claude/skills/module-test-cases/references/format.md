# testcases.md format

`scripts/testcases.py` parses this format. Keep the field labels exactly as shown
(bold label, colon, value). Fields can be in any order, but every required field must be present.

## Document template

```markdown
# Test cases — <module>

Module: `<module>` · Spec: [spec.md](spec.md) · Plan: [plan.md](plan.md) · Today for all cases: 2026-10-15 unless stated
Implements: REQ-x.y, REQ-x.y–x.z            ← copy from the spec's Implements line

## Coverage map
| Item | Covered by |
|---|---|
| REQ-4.1 | TC-DAT-010, TC-DAT-011 |
| Rule D-3 | TC-DAT-006 |
| §11 row: 2026-10-02-finance-sync.md "by 10% — proposal by …" | TC-DAT-012 |

## Summary
| Type | Count |  | Priority | Count |
|---|---|---|---|---|
| Flow | n | | P1 | n |
| …    |   | |    |   |

## Area: <name, e.g. "Due phrase extraction">

### TC-DAT-001: <one-line behaviour statement>
- **REQ:** REQ-4.2, REQ-4.7
- **Rule:** D-2
- **Type:** Positive
- **Priority:** P1
- **Level:** Unit
- **Preconditions:** None
- **Test data:** meeting date 2026-09-01 (Tue); phrase `by Friday`
- **Steps:**
  1. Call `extract_due("send the revised quote to Acme by Friday", 2026-09-01)`.
- **Expected:** due = 2026-09-04; task = `send the revised quote to Acme`; due_raw = None.
- **Automation:** tests/unit/test_dates.py::test_weekday_resolves_to_first_occurrence_after_meeting
- **Status:** Ready

## Spec gaps
- None.   ← or: "TC-DAT-0xx: spec does not say what … — question for requirements.md"
```

## Field rules
| Field | Required | Allowed values / notes |
|---|---|---|
| heading | yes | `### TC-<PREFIX>-NNN: <title>`, 3-digit number, unique |
| REQ | yes | comma-separated ids that exist in requirements.md (`REQ-4.2`). A whole requirement `REQ-8` is allowed |
| Rule | no | spec rule ids (`D-2`, `S-4`), or `—` |
| Type | yes | `Flow`, `Positive`, `Negative`, `Edge`, `Boundary`, `State`, `Idempotency`, `Safety` |
| Priority | yes | `P1` (core business rule / data loss / safety), `P2` (important variant), `P3` (rare edge) |
| Level | yes | `Unit`, `Integration`, `CLI` |
| Preconditions | yes | state that must exist first (DB contents, files, env vars), or `None` |
| Test data | yes | concrete values. A markdown table is allowed on the following lines (indent 2 spaces) for parametrised cases |
| Steps | yes | numbered list on the following lines, indented 2 spaces |
| Expected | yes | exact observable outcome(s). For parametrised cases, refer to the expected column of the data table |
| Automation | yes | `tests/<layer>/test_<x>.py::test_<behaviour>` |
| Status | yes | `Ready`, `Blocked – spec gap`, `Deprecated` |

## CSV columns (generated)
`ID, Title, Module, Area, REQ, Rule, Type, Priority, Level, Preconditions, Test Data, Steps, Expected Result, Automation, Status`
Multi-line values (steps, data tables) are kept as embedded newlines in quoted CSV cells. TestRail,
Zephyr and Xray importers accept this.
