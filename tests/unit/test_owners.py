from __future__ import annotations

import re

import pytest

from actiontrack.models import OwnerResult, OwnerStatus
from actiontrack.owners import first_name, resolve_owner, split_owner
from tests.conftest import FIXTURES

ROSTER = {
    "Priya Nair",
    "Priya Shah",
    "Rahul Mehta",
    "Rahul Verma",
    "Anita Desai",
    "Sam Okafor",
    "Meera Iyer",
    "Karan Joshi",
    "Lena Fischer",
}
BOTH_PRIYAS = ("Priya Nair", "Priya Shah", "Rahul Mehta")


@pytest.mark.req("REQ-1.9")
def test_split_first_to_separates_owner_and_task() -> None:
    s = split_owner("Priya to send the revised quote to Acme by Friday")
    assert s.phrases == ("Priya",)
    assert s.task == "send the revised quote to Acme by Friday"


@pytest.mark.req("REQ-1.9")
def test_split_handle_form() -> None:
    s = split_owner("@anita: audit colour contrast on the dashboard by Mon")
    assert s.phrases == ("@anita",)
    assert s.task == "audit colour contrast on the dashboard by Mon"


@pytest.mark.req("REQ-1.9", "REQ-3.2")
def test_split_initial_form() -> None:
    s = split_owner("Priya N. to send revised quote to Acme — by Friday")
    assert s.phrases == ("Priya N.",)


@pytest.mark.req("REQ-3.4")
@pytest.mark.parametrize(
    "text",
    [
        "Anita & Rahul to agree on the component API by Wednesday",
        "Anita and Rahul to agree on the component API by Wednesday",
    ],
)
def test_split_multiple_owners(text: str) -> None:
    s = split_owner(text)
    assert s.phrases == ("Anita", "Rahul")
    assert s.task == "agree on the component API by Wednesday"


@pytest.mark.req("REQ-3.5")
def test_split_with_suffix_moves_into_task() -> None:
    s = split_owner("Lena (with Priya) to collect user feedback on the prototype by 2026-09-25")
    assert s.phrases == ("Lena",)
    assert s.task == "(with Priya) collect user feedback on the prototype by 2026-09-25"


@pytest.mark.req("REQ-3.3")
@pytest.mark.parametrize(
    "text",
    [
        "Everyone to review the prototype",
        "Team to decide on the launch date",
        "Someone to update the CRM notes",
        "TBD to write the design-system changelog",
        "tbd to write the changelog",
    ],
)
def test_split_placeholders_are_unassigned(text: str) -> None:
    s = split_owner(text)
    assert s.phrases == ()
    assert s.task == text.split(" to ", 1)[1]


@pytest.mark.req("REQ-1.10")
@pytest.mark.parametrize("text", ["Book the venue", "Send slides to Bob", "priya to do x"])
def test_split_no_valid_owner_keeps_whole_text(text: str) -> None:
    s = split_owner(text)
    assert s.phrases == ()
    assert s.task == text


@pytest.mark.req("REQ-3.2")
def test_resolve_initial() -> None:
    assert resolve_owner("Priya N.", BOTH_PRIYAS, ROSTER) == OwnerResult.resolved("Priya Nair")
    assert resolve_owner("Priya S.", BOTH_PRIYAS, ROSTER) == OwnerResult.resolved("Priya Shah")


@pytest.mark.req("REQ-3.2")
def test_resolve_initial_falls_back_to_roster() -> None:
    assert resolve_owner("Priya S.", ("Meera Iyer",), ROSTER) == OwnerResult.resolved("Priya Shah")


@pytest.mark.req("REQ-3.2")
def test_resolve_ambiguous_first_name_among_attendees() -> None:
    r = resolve_owner("Priya", BOTH_PRIYAS, ROSTER)
    assert r.status is OwnerStatus.AMBIGUOUS
    assert r.raw == "Priya"
    assert r.candidates == ("Priya Nair", "Priya Shah")


@pytest.mark.req("REQ-3.2")
def test_resolve_single_attendee_first_name() -> None:
    assert resolve_owner("Priya", ("Priya Nair", "Meera Iyer"), ROSTER) == OwnerResult.resolved(
        "Priya Nair"
    )


@pytest.mark.req("REQ-3.2")
def test_attendee_beats_roster() -> None:
    r = resolve_owner("Rahul", ("Rahul Mehta", "Anita Desai"), ROSTER)
    assert r == OwnerResult.resolved("Rahul Mehta")


@pytest.mark.req("REQ-3.2")
def test_roster_fallback_without_attendees() -> None:
    assert resolve_owner("Sam", (), ROSTER) == OwnerResult.resolved("Sam Okafor")
    r = resolve_owner("Rahul", (), ROSTER)
    assert r.status is OwnerStatus.AMBIGUOUS
    assert r.candidates == ("Rahul Mehta", "Rahul Verma")


@pytest.mark.req("REQ-3.2")
def test_resolve_handle_case_insensitive() -> None:
    assert resolve_owner("@anita", (), ROSTER) == OwnerResult.resolved("Anita Desai")
    assert resolve_owner("@ANITA", ("Anita Desai",), ROSTER) == OwnerResult.resolved("Anita Desai")


@pytest.mark.req("REQ-3.2", "REQ-3.6")
def test_resolve_full_name_and_canonical_spelling() -> None:
    assert resolve_owner("Priya Shah", BOTH_PRIYAS, ROSTER) == OwnerResult.resolved("Priya Shah")
    assert resolve_owner("priya shah", (), ROSTER) == OwnerResult.resolved("Priya Shah")


@pytest.mark.req("REQ-3.2")
def test_not_in_roster_is_resolved_with_raw() -> None:
    r = resolve_owner("Bob", (), ROSTER)
    assert r == OwnerResult(OwnerStatus.RESOLVED, name="Bob", raw="Bob")


@pytest.mark.req("REQ-3.2")
def test_full_name_not_in_roster() -> None:
    r = resolve_owner("Bob Smith", (), ROSTER)
    assert r.name == "Bob Smith"
    assert r.raw == "Bob Smith"


def test_first_name() -> None:
    assert first_name("Priya Nair") == "Priya"
    assert first_name("  Sam  ") == "Sam"


@pytest.mark.req("REQ-3.6")
def test_every_fixture_attendee_resolves_to_itself() -> None:
    names: set[str] = set()
    for path in FIXTURES.glob("*.md"):
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        for m in re.finditer(r"^Attendees:\s*(.+)$", text, re.MULTILINE):
            names.update(n.strip() for n in m[1].split(",") if n.strip())
    assert names
    for name in names:
        assert resolve_owner(name, (), names | ROSTER) == OwnerResult.resolved(name)
