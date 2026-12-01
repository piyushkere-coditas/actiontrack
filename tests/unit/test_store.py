from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest

from actiontrack.models import (
    ClosedBy,
    ItemStatus,
    Mention,
    OwnerResult,
    OwnerStatus,
    ParsedItem,
    StoreError,
)
from actiontrack.store import ItemNotFound, Store, UpsertKind, normalize, owner_key

NAIR = OwnerResult.resolved("Priya Nair")
SHAH = OwnerResult.resolved("Priya Shah")
AMBIG = OwnerResult.ambiguous("Priya", ("Priya Nair", "Priya Shah"))


@pytest.fixture
def store(tmp_path: Path) -> Iterator[Store]:
    s = Store.open(tmp_path / "db" / "a.db")
    try:
        yield s
    finally:
        s.close()


def _pi(
    task: str,
    *,
    owner: OwnerResult = NAIR,
    file: str = "2026-09-01-a.md",
    line: int = 5,
    meeting: date = date(2026, 9, 1),
    due: date | None = None,
    due_raw: str | None = None,
    checked: bool = False,
    line_text: str | None = None,
) -> ParsedItem:
    text = line_text if line_text is not None else f"- [{'x' if checked else ' '}] {task}"
    return ParsedItem(
        owner=owner,
        task=task,
        due=due,
        due_raw=due_raw,
        mention=Mention(file, line, text, "Meeting", meeting, checked),
    )


# ---- S1 pure functions ----------------------------------------------------------------------


@pytest.mark.req("REQ-5.4")
def test_normalize_drops_articles_punctuation_and_dashes() -> None:
    assert normalize("send the revised quote to Acme") == "send revised quote to acme"
    assert normalize("send revised quote to Acme —") == "send revised quote to acme"
    assert normalize("  Set-up  the  A/B test, an idea!") == "set up b test idea"
    assert normalize("cut costs by 10% & more") == "cut costs by 10% & more"


@pytest.mark.req("REQ-5.5")
def test_similar_but_unequal_text_stays_separate() -> None:
    assert normalize("share first wireframes") != normalize("share updated wireframes")


@pytest.mark.req("REQ-5.5")
def test_owner_key_per_status() -> None:
    assert owner_key(NAIR) == "p:priya nair"
    assert owner_key(OwnerResult.unassigned()) == "u:"
    a1 = OwnerResult(OwnerStatus.AMBIGUOUS, raw="Priya", candidates=("Priya Shah", "Priya Nair"))
    assert owner_key(a1) == owner_key(AMBIG) == "a:priya|priya nair,priya shah"


# ---- S2 open / schema -----------------------------------------------------------------------


@pytest.mark.req("REQ-5.1")
def test_open_creates_directory_and_schema(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "dir" / "x.db"
    with Store.open(path) as s:
        assert s.all_items() == []
    assert path.exists()
    with Store.open(path) as s:  # reopen existing
        assert s.roster() == set()


def test_unknown_schema_version_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "x.db"
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA user_version=99")
    conn.close()
    with pytest.raises(StoreError, match="unsupported database version"):
        Store.open(path)


def test_transaction_rolls_back_on_error(store: Store) -> None:
    with pytest.raises(RuntimeError), store.transaction():
        store.upsert(_pi("a task"))
        raise RuntimeError("boom")
    assert store.all_items() == []


# ---- S3 roster ------------------------------------------------------------------------------


@pytest.mark.req("REQ-3.1")
def test_roster_is_case_insensitive_and_idempotent(store: Store) -> None:
    store.add_to_roster(["Priya Nair", "Sam Okafor"], "a.md")
    store.add_to_roster(["priya nair", "Sam Okafor"], "b.md")
    assert store.roster() == {"Priya Nair", "Sam Okafor"}


# ---- S4 upsert new / already seen -----------------------------------------------------------


@pytest.mark.req("REQ-5.2", "REQ-5.3", "REQ-5.9")
def test_upsert_new_then_same_mention_is_already_seen(store: Store) -> None:
    first = store.upsert(_pi("send quote", due=date(2026, 9, 4)))
    assert first.kind is UpsertKind.NEW
    again = store.upsert(_pi("send quote", due=date(2026, 9, 4)))
    assert again.kind is UpsertKind.ALREADY_SEEN
    assert again.item_id == first.item_id
    item = store.get(first.item_id)
    assert len(item.mentions) == 1
    assert item.due == date(2026, 9, 4)
    assert item.owner == NAIR
    assert item.normalized_key == "send quote"


@pytest.mark.req("REQ-5.5")
def test_duplicate_on_other_file_merges(store: Store) -> None:
    a = store.upsert(_pi("send the revised quote to Acme"))
    b = store.upsert(_pi("send revised quote to Acme", file="b.md", meeting=date(2026, 9, 8)))
    assert b.kind is UpsertKind.MERGED
    assert b.item_id == a.item_id
    assert b.changed is False
    item = store.get(a.item_id)
    assert item.task == "send the revised quote to Acme"
    assert [m.file for m in item.mentions] == ["2026-09-01-a.md", "b.md"]


@pytest.mark.req("REQ-5.5")
def test_different_owner_is_different_item(store: Store) -> None:
    a = store.upsert(_pi("sign off"))
    b = store.upsert(_pi("sign off", owner=AMBIG, file="b.md"))
    c = store.upsert(_pi("sign off", owner=OwnerResult.unassigned(), file="c.md"))
    assert len({a.item_id, b.item_id, c.item_id}) == 3


@pytest.mark.req("REQ-5.9", "REQ-3.4")
def test_suffixed_line_text_keeps_two_owner_mentions_distinct(store: Store) -> None:
    line = "- [ ] Anita & Rahul to agree"
    a = store.upsert(_pi("agree", owner=OwnerResult.resolved("Anita Desai"), line_text=line))
    b = store.upsert(
        _pi("agree", owner=OwnerResult.resolved("Rahul Mehta"), line_text=line + " #1")
    )
    assert a.kind is b.kind is UpsertKind.NEW


# ---- S5 due / status recompute --------------------------------------------------------------


@pytest.mark.req("REQ-5.6")
@pytest.mark.parametrize("newer_first", [False, True])
def test_latest_mention_due_wins_regardless_of_order(store: Store, newer_first: bool) -> None:
    older = _pi("share wireframes", due=date(2026, 9, 17), meeting=date(2026, 9, 15))
    newer = _pi("share wireframes", due=date(2026, 9, 24), meeting=date(2026, 9, 22), file="b.md")
    for p in [newer, older] if newer_first else [older, newer]:
        out = store.upsert(p)
    assert store.get(out.item_id).due == date(2026, 9, 24)


@pytest.mark.req("REQ-5.6")
def test_newer_mention_without_due_keeps_older_due(store: Store) -> None:
    store.upsert(_pi("x", due=date(2026, 9, 4)))
    out = store.upsert(_pi("x", file="b.md", meeting=date(2026, 9, 8)))
    assert out.changed is False
    assert store.get(out.item_id).due == date(2026, 9, 4)


@pytest.mark.req("REQ-5.6")
def test_later_due_sets_due_and_reports_changed(store: Store) -> None:
    store.upsert(_pi("confirm budget"))
    out = store.upsert(_pi("confirm budget", file="b.md", due=date(2026, 9, 18)))
    assert out.changed is True
    assert store.get(out.item_id).due == date(2026, 9, 18)


@pytest.mark.req("REQ-4.5")
def test_due_raw_kept_when_no_mention_has_due(store: Store) -> None:
    store.upsert(_pi("freeze", due_raw="before cutover"))
    out = store.upsert(_pi("freeze", file="b.md"))
    item = store.get(out.item_id)
    assert (item.due, item.due_raw) == (None, "before cutover")


@pytest.mark.req("REQ-5.7")
def test_checked_later_mention_closes_item(store: Store) -> None:
    store.upsert(_pi("x"))
    out = store.upsert(_pi("x", file="b.md", checked=True))
    assert out.changed is True
    item = store.get(out.item_id)
    assert item.status is ItemStatus.DONE
    assert item.closed_by is ClosedBy.NOTE


@pytest.mark.req("REQ-5.7")
def test_checked_first_mention_creates_done_item(store: Store) -> None:
    out = store.upsert(_pi("x", checked=True))
    assert store.get(out.item_id).status is ItemStatus.DONE


@pytest.mark.req("REQ-5.8")
def test_done_is_sticky_against_unchecked_mention(store: Store) -> None:
    store.upsert(_pi("x", checked=True))
    out = store.upsert(_pi("x", file="b.md", meeting=date(2026, 9, 20)))
    assert store.get(out.item_id).status is ItemStatus.DONE


# ---- S6/S7 get, mark_done -------------------------------------------------------------------


@pytest.mark.req("REQ-8.1", "REQ-8.2", "REQ-5.8")
def test_mark_done_then_unchecked_mention_stays_done_by_cli(store: Store) -> None:
    out = store.upsert(_pi("x"))
    assert store.mark_done(out.item_id) is True
    assert store.mark_done(out.item_id) is False
    store.upsert(_pi("x", file="b.md", meeting=date(2026, 9, 20)))
    item = store.get(out.item_id)
    assert item.status is ItemStatus.DONE
    assert item.closed_by is ClosedBy.CLI


@pytest.mark.req("REQ-8.2", "REQ-9.3")
def test_unknown_id_raises_item_not_found(store: Store) -> None:
    with pytest.raises(ItemNotFound):
        store.get(999)
    with pytest.raises(ItemNotFound):
        store.mark_done(999)
    with pytest.raises(ItemNotFound):
        store.assign(999, "Priya Nair")


def test_all_items_ordered_with_mentions_ordered(store: Store) -> None:
    store.upsert(_pi("b", file="z.md", meeting=date(2026, 9, 10)))
    store.upsert(_pi("a"))
    store.upsert(_pi("b", file="a.md", meeting=date(2026, 9, 2)))
    items = store.all_items()
    assert [i.task for i in items] == ["b", "a"]
    assert [m.file for m in items[0].mentions] == ["a.md", "z.md"]
    assert items[0].first_mention.file == "a.md"


# ---- S8 assign ------------------------------------------------------------------------------


@pytest.mark.req("REQ-9.1")
def test_assign_in_place(store: Store) -> None:
    out = store.upsert(_pi("sign off the cutover checklist", owner=AMBIG))
    assert store.assign(out.item_id, "Priya Shah") == out.item_id
    item = store.get(out.item_id)
    assert item.owner == SHAH
    assert item.display_owner() == "Priya Shah"


@pytest.mark.req("REQ-9.2")
def test_assign_merges_into_lower_id(store: Store) -> None:
    existing = store.upsert(
        _pi("sign off the cutover checklist", owner=SHAH, due=date(2026, 10, 1))
    )
    amb = store.upsert(
        _pi(
            "sign off cutover checklist",
            owner=AMBIG,
            file="b.md",
            meeting=date(2026, 9, 17),
            due=date(2026, 10, 5),
            checked=True,
        )
    )
    survivor = store.assign(amb.item_id, "Priya Shah")
    assert survivor == existing.item_id
    item = store.get(survivor)
    assert len(item.mentions) == 2
    assert item.status is ItemStatus.DONE
    assert item.closed_by is ClosedBy.NOTE
    assert item.due == date(2026, 10, 5)
    assert item.task == "sign off the cutover checklist"
    with pytest.raises(ItemNotFound):
        store.get(amb.item_id)


@pytest.mark.req("REQ-9.2")
def test_assign_merge_keeps_cli_closed_by(store: Store) -> None:
    a = store.upsert(_pi("x", owner=AMBIG))
    b = store.upsert(_pi("x", owner=SHAH, file="b.md"))
    store.mark_done(b.item_id)
    survivor = store.assign(a.item_id, "Priya Shah")
    assert survivor == a.item_id
    item = store.get(survivor)
    assert (item.status, item.closed_by) == (ItemStatus.DONE, ClosedBy.CLI)


@pytest.mark.req("REQ-5.2")
def test_ids_never_reused_after_merge(store: Store) -> None:
    one = store.upsert(_pi("t", owner=SHAH))
    store.upsert(_pi("other"))
    three = store.upsert(_pi("t", owner=AMBIG, file="b.md"))
    assert three.item_id == 3
    assert store.assign(three.item_id, "Priya Shah") == one.item_id
    new = store.upsert(_pi("brand new", file="c.md"))
    assert new.item_id == 4
