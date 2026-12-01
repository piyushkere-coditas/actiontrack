---
name: module-test-cases
description: Write QA test case documents for one actiontrack module (models, dates, owners, note_parser, store, ingest, query, followup, cli) from its requirements.md, spec.md and plan.md, covering business rules, end-to-end flows and edge cases, in an automation-ready format (specs/<module>/testcases.md plus a CSV export for test-management tools). Use this whenever the user asks for test cases, test scenarios, a test plan, QA coverage, edge-case lists, or "what should we test" for any module or command of actiontrack, even if they don't say "test cases" explicitly — e.g. "cover the ingest flow", "QA the followup module", "list negative scenarios for dates". Documents only: it does not write pytest code.
---

# Module test cases (actiontrack QA)

You are writing test cases as a QA engineer for one module of `actiontrack`. The audience is the
engineer who will automate them later with pytest. They should be able to turn each case into a test
without asking anything. That is why every case needs concrete input data and an exact expected
result, and why the cases test **business behaviour** (what the requirements promise) rather than
internal implementation details.

## Inputs (read these first, every time)
1. `CLAUDE.md`: project rules. The important ones: deterministic `--today`, fixtures are read-only, never send email.
2. `requirements.md`: the REQ ids, the fixture edge-case matrix (§11) and the Decision log.
3. `specs/<module>/spec.md`: rules (D-1, S-4, …), the interface and the spec's own test list.
4. `specs/<module>/plan.md`: the step ids and planned test file names (for the Automation field).
5. The fixture notes in `tests/fixtures/notes/` that the module touches. Open the specific files you
   cite, so the expected values come from real data and not from memory.

If the user names no module, ask which one. One module per run keeps each document reviewable.

## Workflow
1. **Build a coverage map before writing any case.** List:
   - every REQ id the module implements (the spec's `Implements:` line; expand ranges);
   - every spec rule id (D-1, O-2, S-4, …);
   - every §11 fixture row that touches the module.
   Each one needs at least one test case. The map goes at the top of the document (see the template).
2. **Design the cases** with the techniques below. Group them into *areas*: business flows first, then
   rule-by-rule validation, then edge, negative and robustness cases.
3. **Write** `specs/<module>/testcases.md` using the format in `references/format.md`. Read that file:
   the script parses it, so field names matter.
4. **Export and check**:
   ```
   python .claude/skills/module-test-cases/scripts/testcases.py check  specs/<module>/testcases.md
   python .claude/skills/module-test-cases/scripts/testcases.py export specs/<module>/testcases.md
   ```
   `check` validates ids, required fields and REQ ids, and reports any module REQ that no case covers.
   Fix everything it reports. `export` writes `specs/<module>/testcases.csv`. Never hand-edit the CSV:
   the markdown is the source and the CSV is regenerated from it.
5. **Report** to the user: the case count by type and priority, the coverage result, and the
   *Spec gaps* you found (below).

## What good coverage means here
Cover each of these where it applies to the module:
- **Business flow**: the path a real user hits. For example, a duplicate item across three meetings
  ends as one item marked done; a follow-up is drafted for the owner with overdue items listed first.
  Flow cases may cross into neighbouring modules through the module's public interface. Mark them
  `Level: Integration`.
- **Business validation**: every rule in the spec, with its exact outcome (dates, owner names, status,
  warning codes, exit codes, message text where the spec fixes it).
- **Equivalence classes**: one representative per input class (each date form, each owner form, each
  skip reason, each filter).
- **Boundaries**: due == today (not overdue) vs due < today; `--due-before` is strict; the weekday on the
  same weekday as the meeting; month and year rollover; day 31 in a 30-day month; empty vs one vs many.
- **Decision tables** for rules with several conditions (owner resolution order, status reconciliation,
  dedup keys). One case per meaningful combination.
- **State transitions**: open → done, done → (an unchecked mention) stays done, `assign` merge.
- **Negative and robustness**: malformed input, unknown ids and names, invalid option values, and things
  that must be *ignored* (quoted, fenced and commented checkboxes). Expected result = the precise
  rejection or skip behaviour, never "handles gracefully".
- **Idempotency and determinism**: re-running gives the same result; the result is independent of
  processing order; there is no dependence on the real clock.
- **Fixture-driven**: every §11 row for this module, citing the fixture file and line text.
- **Safety rules from CLAUDE.md**, where relevant: never send email, no network, fixtures untouched.

Not wanted: cases about UI cosmetics (column colours, wrapping) beyond what the spec requires, cases
that restate implementation details ("calls helper X"), and vague expectations.

## Rules that keep cases automatable
- Pin time: every case that depends on "today" states `today = 2026-10-15`, unless the case is about
  "today" itself. Meeting dates are explicit.
- One behaviour per case. A parametrised family (e.g. the 14 rows of REQ-4.7) can be one case with a
  data table in **Test data**, if the expected value is given per row.
- Expected results are exact values (`2026-09-04`, `AMBIGUOUS [Priya Nair, Priya Shah]`,
  `exit 1`, `SkippedNote reason "empty file"`).
- Each expected result must be derivable from requirements.md or spec.md. If it isn't, do not invent
  behaviour. Write the case with `Status: Blocked – spec gap` and add the question to the *Spec gaps*
  section. In SDD the requirements must answer it first.
- The **Automation** field names the target pytest file and test function (snake_case, behaviour-named),
  matching the file names in plan.md.
- Ids: `TC-<PREFIX>-NNN`, numbered in document order, never reused. Prefixes: MOD (models),
  DAT (dates), OWN (owners), PAR (note_parser), STO (store), ING (ingest), QRY (query),
  FUP (followup), CLI (cli).

## Updating an existing document
If `testcases.md` already exists, keep the existing ids and add new cases at the end of their area with
new numbers. Mark removed cases `Status: Deprecated` instead of deleting them, because automation may
already reference the id. Then re-run `check` and `export`.
