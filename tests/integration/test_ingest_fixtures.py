"""Integration: ingest the sample notes and assert every row of requirements §11."""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pytest

from actiontrack.ingest import IngestSummary, run_ingest
from actiontrack.models import Item, ItemStatus, OwnerStatus, WarningCode
from actiontrack.store import Store
from tests.conftest import FIXTURES


@dataclass
class Ingested:
    store: Store
    summary: IngestSummary
    items: list[Item]
    seconds: float

    def find(self, task_part: str) -> list[Item]:
        return [i for i in self.items if task_part in i.task]

    def one(self, task_part: str) -> Item:
        found = self.find(task_part)
        assert len(found) == 1, [i.task for i in found]
        return found[0]


@pytest.fixture(scope="module")
def ing(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Ingested]:
    store = Store.open(tmp_path_factory.mktemp("db") / "a.db")
    start = time.perf_counter()
    summary = run_ingest(FIXTURES, store)
    seconds = time.perf_counter() - start
    try:
        yield Ingested(store, summary, store.all_items(), seconds)
    finally:
        store.close()


def _codes(ing: Ingested, file: str) -> list[WarningCode]:
    return [w.code for w in ing.summary.warnings if w.file == file]


@pytest.mark.req("REQ-2.1", "REQ-2.2", "REQ-2.4", "REQ-5.10", "REQ-5.11", "REQ-6.1")
def test_summary_counts(ing: Ingested) -> None:
    s = ing.summary
    assert s.notes_parsed == 31
    assert s.ignored == 1
    assert {(k.file, k.reason) for k in s.skipped} == {
        ("2026-09-09-notes-final-v2.md", "empty file"),
        ("scratch.md", "binary content"),
        ("untitled.md", "no header"),
        ("2026-10-03-sales-pipeline.md", "unparseable meeting date: 'sometime last week'"),
    }
    assert s.exit_code == 0
    # I8 pinned counts
    assert (s.items_new, s.items_updated, s.duplicate_mentions, s.already_seen) == (91, 20, 23, 0)
    assert len(s.warnings) == 11


@pytest.mark.req("REQ-2.3", "REQ-3.2")
def test_standup_without_attendees(ing: Ingested) -> None:
    f = "2026-09-23-standup.md"
    assert _codes(ing, f) == [WarningCode.MISSING_ATTENDEES, WarningCode.AMBIGUOUS_OWNER]
    assert ing.one("rotate the staging credentials").owner.name == "Sam Okafor"
    rahul = ing.one("rebase the feature branch").owner
    assert rahul.status is OwnerStatus.AMBIGUOUS
    assert rahul.candidates == ("Rahul Mehta", "Rahul Verma")


@pytest.mark.req("REQ-1.4", "REQ-1.2")
def test_alternate_date_forms_and_frontmatter_parsed(ing: Ingested) -> None:
    files = {m.file for i in ing.items for m in i.mentions}
    for f in [
        "2026-09-09-qa-standup.md",
        "2026-09-14-onboarding-flow-design.md",
        "2026-09-16-standup.md",
        "2026-09-30-standup.md",
    ]:
        assert f in files


@pytest.mark.req("REQ-1.3", "REQ-1.6", "REQ-4.7")
def test_finance_sync_crlf_and_last_marker(ing: Ingested) -> None:
    sam = ing.one("cut cloud costs")
    assert sam.task == "cut cloud costs by 10% — proposal"
    assert sam.due == date(2026, 10, 9)
    assert ing.one("approve the Q4 cloud spend").status is ItemStatus.DONE
    assert _codes(ing, "2026-10-02-finance-sync.md") == []


@pytest.mark.req("REQ-5.5", "REQ-5.7", "REQ-3.2")
def test_revised_quote_is_one_done_item_for_priya_nair(ing: Ingested) -> None:
    item = ing.one("revised quote to Acme")
    assert item.owner.name == "Priya Nair"
    assert item.status is ItemStatus.DONE
    assert len(item.mentions) == 3


@pytest.mark.req("REQ-5.6", "REQ-5.7")
def test_cloud_budget_due_set_by_later_mention_then_done(ing: Ingested) -> None:
    item = ing.one("confirm cloud budget with finance")
    assert item.owner.name == "Sam Okafor"
    assert item.due == date(2026, 9, 18)
    assert item.status is ItemStatus.DONE
    assert len(item.mentions) == 3


@pytest.mark.req("REQ-5.6")
def test_updated_wireframes_latest_due(ing: Ingested) -> None:
    item = ing.one("share updated wireframes")
    assert item.due == date(2026, 9, 24)
    assert len(item.mentions) == 2


@pytest.mark.req("REQ-5.5")
def test_first_and_updated_wireframes_are_separate(ing: Ingested) -> None:
    assert len(ing.find("wireframes")) == 2


@pytest.mark.req("REQ-3.2")
def test_billing_sync_priya_ambiguous(ing: Ingested) -> None:
    item = ing.one("sign off the cutover checklist")
    assert item.owner.status is OwnerStatus.AMBIGUOUS
    assert _codes(ing, "2026-09-17-billing-migration-sync.md") == [WarningCode.AMBIGUOUS_OWNER]


@pytest.mark.req("REQ-3.2")
def test_initials_resolve_both_priyas(ing: Ingested) -> None:
    assert ing.one("run the invoice rounding tests").owner.name == "Priya Shah"
    assert ing.one("notify customers about the maintenance window").owner.name == "Priya Nair"


@pytest.mark.req("REQ-1.5", "REQ-1.8", "REQ-3.2", "REQ-3.3")
def test_q4_offsite(ing: Ingested) -> None:
    f = "2026-09-30-q4-offsite.md"
    offsite = [i for i in ing.items if any(m.file == f for m in i.mentions)]
    assert len(offsite) == 7
    assert ing.one("validate targets against the budget").owner.name == "Karan Joshi"
    assert ing.one("run the customer survey").due == date(2026, 10, 15)
    assert ing.one("propose the on-call rotation").due == date(2026, 10, 15)
    assert ing.one("finalise the Q4 sales targets").due == date(2026, 10, 3)
    assert ing.one("own the hiring plan").owner.status is OwnerStatus.AMBIGUOUS
    assert ing.one("prepare the architecture overview").owner.status is OwnerStatus.AMBIGUOUS
    assert ing.one("submit their Q4 goals").owner.status is OwnerStatus.UNASSIGNED
    assert _codes(ing, f) == [
        WarningCode.AMBIGUOUS_OWNER,
        WarningCode.AMBIGUOUS_OWNER,
        WarningCode.TABLE_ROW_TASK,
        WarningCode.ACTION_LINE,
    ]
    assert not ing.find("brand kit")
    assert not ing.find("circulate the offsite summary")


@pytest.mark.req("REQ-3.2")
def test_standup_rahul_ambiguous(ing: Ingested) -> None:
    assert ing.one("review Anita's PR").owner.status is OwnerStatus.AMBIGUOUS


@pytest.mark.req("REQ-1.9", "REQ-3.3", "REQ-3.4", "REQ-3.5", "REQ-4.5")
def test_design_review(ing: Ingested) -> None:
    assert ing.one("audit colour contrast").owner.name == "Anita Desai"
    api = ing.find("agree on the component API")
    assert sorted(i.owner.name or "" for i in api) == ["Anita Desai", "Rahul Mehta"]
    lena = ing.one("collect user feedback on the prototype")
    assert lena.owner.name == "Lena Fischer"
    assert lena.task.startswith("(with Priya) ")
    review = ing.one("review the prototype")
    assert review.owner.status is OwnerStatus.UNASSIGNED
    assert review.due_raw == "before the next review"
    assert ing.one("design-system changelog").owner.status is OwnerStatus.UNASSIGNED
    assert _codes(ing, "2026-09-18-design-review.md") == [WarningCode.UNPARSED_DUE]


@pytest.mark.req("REQ-3.3")
def test_someone_and_team_unassigned(ing: Ingested) -> None:
    assert ing.one("update the CRM notes").owner.status is OwnerStatus.UNASSIGNED
    assert ing.one("decide on the launch date").owner.status is OwnerStatus.UNASSIGNED


@pytest.mark.req("REQ-1.7")
def test_incident_review_blockquote_ignored(ing: Ingested) -> None:
    refund = ing.one("refund affected customers")
    assert refund.owner.name == "Karan Joshi"
    assert refund.due is None
    assert len(refund.mentions) == 1


@pytest.mark.req("REQ-1.7")
def test_security_review_fence_and_comment_ignored(ing: Ingested) -> None:
    assert not ing.find("remediate")
    assert not ing.find("hardware tokens")


@pytest.mark.req("REQ-4.1", "REQ-4.7", "REQ-5.5")
def test_freeze_invoice_edits_one_item_from_marker(ing: Ingested) -> None:
    item = ing.one("freeze invoice edits")
    assert item.due == date(2026, 10, 9)
    assert len(item.mentions) == 2


@pytest.mark.req("REQ-4.6")
def test_for_november_has_no_due(ing: Ingested) -> None:
    item = ing.one("quarterly business review for November")
    assert (item.due, item.due_raw) == (None, None)


@pytest.mark.req("REQ-3.2", "REQ-4.5")
def test_other_files_only_have_expected_warnings(ing: Ingested) -> None:
    expected_files = {
        "2026-09-03-billing-migration-sync.md",  # 'before cutover' (REQ-4.5)
        "2026-09-17-billing-migration-sync.md",
        "2026-09-18-design-review.md",
        "2026-09-23-standup.md",
        "2026-09-30-q4-offsite.md",
        "2026-10-07-standup.md",
        # Both Priyas attend and the line says just "Priya" → ambiguous per REQ-3.2 step 6.
        # Not listed in requirements §11 (raised with the user).
        "2026-10-08-billing-go-no-go.md",
    }
    assert {w.file for w in ing.summary.warnings} == expected_files
    unparsed = [w for w in ing.summary.warnings if w.file == "2026-09-03-billing-migration-sync.md"]
    assert [w.code for w in unparsed] == [WarningCode.UNPARSED_DUE]


@pytest.mark.req("REQ-5.9")
def test_reingest_is_idempotent(ing: Ingested) -> None:
    again = run_ingest(FIXTURES, ing.store)
    assert (again.items_new, again.items_updated, again.duplicate_mentions) == (0, 0, 0)
    assert again.already_seen == 114
    assert len(ing.store.all_items()) == len(ing.items)


@pytest.mark.req("REQ-12.1")
def test_ingest_is_fast(ing: Ingested) -> None:
    assert ing.seconds < 2.0
