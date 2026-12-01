from __future__ import annotations

from datetime import date

import pytest

from actiontrack.models import (
    ClosedBy,
    DisplayStatus,
    Item,
    ItemStatus,
    Mention,
    OwnerResult,
    OwnerStatus,
    WarningCode,
)

TODAY = date(2026, 10, 15)


def _item(status: ItemStatus, due: date | None, owner: OwnerResult | None = None) -> Item:
    mention = Mention("a.md", 3, "- [ ] x", "Meeting", date(2026, 9, 1), False)
    return Item(
        id=1,
        owner=owner or OwnerResult.resolved("Priya Nair"),
        task="x",
        normalized_key="x",
        due=due,
        due_raw=None,
        status=status,
        closed_by=ClosedBy.NOTE if status is ItemStatus.DONE else None,
        mentions=[mention],
    )


@pytest.mark.req("REQ-7.2", "REQ-7.5")
@pytest.mark.parametrize(
    ("status", "due", "expected"),
    [
        (ItemStatus.DONE, date(2026, 9, 1), DisplayStatus.DONE),
        (ItemStatus.OPEN, date(2026, 10, 14), DisplayStatus.OVERDUE),
        (ItemStatus.OPEN, TODAY, DisplayStatus.OPEN),
        (ItemStatus.OPEN, None, DisplayStatus.OPEN),
    ],
)
def test_display_status_derives_overdue_only_for_open_past_due(
    status: ItemStatus, due: date | None, expected: DisplayStatus
) -> None:
    assert _item(status, due).display_status(TODAY) is expected


@pytest.mark.req("REQ-7.2")
def test_display_owner_per_owner_status() -> None:
    assert _item(ItemStatus.OPEN, None).display_owner() == "Priya Nair"
    amb = OwnerResult.ambiguous("Priya", ("Priya Shah", "Priya Nair"))
    assert _item(ItemStatus.OPEN, None, amb).display_owner() == "Priya (ambiguous)"
    assert _item(ItemStatus.OPEN, None, OwnerResult.unassigned()).display_owner() == "(unassigned)"


@pytest.mark.req("REQ-3.2")
def test_ambiguous_candidates_are_sorted() -> None:
    amb = OwnerResult.ambiguous("Priya", ("Priya Shah", "Priya Nair"))
    assert amb.candidates == ("Priya Nair", "Priya Shah")


@pytest.mark.req("REQ-3.2")
@pytest.mark.parametrize(
    "kwargs",
    [
        {"status": OwnerStatus.RESOLVED},
        {"status": OwnerStatus.RESOLVED, "name": "A", "candidates": ("A", "B")},
        {"status": OwnerStatus.AMBIGUOUS, "candidates": ("A", "B")},
        {"status": OwnerStatus.AMBIGUOUS, "raw": "A", "candidates": ("A",)},
        {"status": OwnerStatus.UNASSIGNED, "name": "A"},
        {"status": OwnerStatus.UNASSIGNED, "candidates": ("A", "B")},
    ],
)
def test_owner_result_invariants_raise_value_error(kwargs: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        OwnerResult(**kwargs)  # type: ignore[arg-type]


def test_first_mention_is_first_in_list() -> None:
    assert _item(ItemStatus.OPEN, None).first_mention.file == "a.md"


@pytest.mark.req("REQ-1.8", "REQ-2.3", "REQ-4.5", "REQ-10.4")
def test_warning_code_values_are_stable() -> None:
    assert {c.value for c in WarningCode} == {
        "missing-attendees",
        "table-row-task",
        "action-line",
        "ambiguous-owner",
        "owner-not-in-roster",
        "unparsed-due",
        "missing-email",
    }
