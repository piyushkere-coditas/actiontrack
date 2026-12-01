"""SQLite persistence: schema, normalization, dedup, done, assign/merge (specs/store/spec.md)."""

from __future__ import annotations

import json
import re
import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from pathlib import Path

from actiontrack.models import (
    ActionTrackError,
    ClosedBy,
    Item,
    ItemStatus,
    Mention,
    OwnerResult,
    OwnerStatus,
    ParsedItem,
    StoreError,
)

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE items (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  owner_key      TEXT NOT NULL,
  owner_status   TEXT NOT NULL CHECK (owner_status IN ('resolved','ambiguous','unassigned')),
  owner_name     TEXT,
  owner_raw      TEXT,
  candidates     TEXT NOT NULL DEFAULT '[]',
  task           TEXT NOT NULL,
  normalized_key TEXT NOT NULL,
  due_date       TEXT,
  due_raw        TEXT,
  status         TEXT NOT NULL CHECK (status IN ('open','done')),
  closed_by      TEXT CHECK (closed_by IN ('note','cli')),
  UNIQUE (owner_key, normalized_key)
);
CREATE TABLE mentions (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  item_id       INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  file          TEXT NOT NULL,
  line          INTEGER NOT NULL,
  line_text     TEXT NOT NULL,
  meeting_title TEXT NOT NULL,
  meeting_date  TEXT NOT NULL,
  checked       INTEGER NOT NULL,
  due_date      TEXT,
  due_raw       TEXT,
  UNIQUE (file, line, line_text)
);
CREATE INDEX mentions_item ON mentions(item_id);
CREATE TABLE people (name TEXT PRIMARY KEY COLLATE NOCASE, first_seen_file TEXT NOT NULL);
"""

_DASHES_RE = re.compile(r"[—–-]")
_PUNCT_RE = re.compile(r"[^\w\s%&]")
_ARTICLES = frozenset({"a", "an", "the"})


class ItemNotFound(ActionTrackError):
    def __init__(self, item_id: int) -> None:
        super().__init__(f"No item with id {item_id}")
        self.item_id = item_id


class UpsertKind(StrEnum):
    NEW = "new"
    MERGED = "merged"
    ALREADY_SEEN = "already_seen"


@dataclass(frozen=True)
class UpsertOutcome:
    kind: UpsertKind
    item_id: int
    changed: bool


def normalize(task: str) -> str:
    """S-2: normalized task key (REQ-5.4)."""
    text = _DASHES_RE.sub(" ", task.casefold())
    text = _PUNCT_RE.sub(" ", text)
    return " ".join(t for t in text.split() if t not in _ARTICLES)


def owner_key(owner: OwnerResult) -> str:
    """S-3: owner part of the dedup key (REQ-5.5)."""
    if owner.status is OwnerStatus.RESOLVED:
        assert owner.name is not None
        return "p:" + owner.name.casefold()
    if owner.status is OwnerStatus.AMBIGUOUS:
        assert owner.raw is not None
        cands = ",".join(sorted(c.casefold() for c in owner.candidates))
        return f"a:{owner.raw.casefold()}|{cands}"
    return "u:"


def _iso(d: date | None) -> str | None:
    return None if d is None else d.isoformat()


def _from_iso(s: str | None) -> date | None:
    return None if s is None else date.fromisoformat(s)


class Store:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    @classmethod
    def open(cls, path: Path) -> Store:
        """Open (creating directory and schema on first use) the DB at `path` (REQ-5.1)."""
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(path), isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        store = cls(conn)
        try:
            store._init_schema()
        except BaseException:
            conn.close()
            raise
        return store

    def _init_schema(self) -> None:
        version = self._conn.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            # executescript runs its own statements; BEGIN/COMMIT makes schema + version atomic.
            self._conn.executescript(
                "BEGIN;" + SCHEMA + f"PRAGMA user_version={SCHEMA_VERSION};COMMIT;"
            )
        elif version != SCHEMA_VERSION:
            raise StoreError("unsupported database version")

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> Store:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    @contextmanager
    def transaction(self) -> Iterator[None]:
        if self._conn.in_transaction:
            yield
            return
        self._conn.execute("BEGIN")
        try:
            yield
        except BaseException:
            self._conn.execute("ROLLBACK")
            raise
        self._conn.execute("COMMIT")

    # ----- roster -----------------------------------------------------------------------------

    def roster(self) -> set[str]:
        return {r["name"] for r in self._conn.execute("SELECT name FROM people")}

    def add_to_roster(self, names: Iterable[str], source_file: str) -> None:
        with self.transaction():
            self._conn.executemany(
                "INSERT OR IGNORE INTO people(name, first_seen_file) VALUES (?, ?)",
                [(n, source_file) for n in names],
            )

    # ----- upsert -----------------------------------------------------------------------------

    def upsert(self, item: ParsedItem) -> UpsertOutcome:
        """S-4: insert or merge one mention (REQ-5.5–5.9)."""
        m = item.mention
        with self.transaction():
            seen = self._conn.execute(
                "SELECT item_id FROM mentions WHERE file=? AND line=? AND line_text=?",
                (m.file, m.line, m.line_text),
            ).fetchone()
            if seen is not None:
                return UpsertOutcome(UpsertKind.ALREADY_SEEN, seen["item_id"], False)

            okey, nkey = owner_key(item.owner), normalize(item.task)
            row = self._conn.execute(
                "SELECT * FROM items WHERE owner_key=? AND normalized_key=?", (okey, nkey)
            ).fetchone()
            if row is None:
                status = ItemStatus.DONE if m.checked else ItemStatus.OPEN
                cur = self._conn.execute(
                    "INSERT INTO items(owner_key, owner_status, owner_name, owner_raw, candidates,"
                    " task, normalized_key, due_date, due_raw, status, closed_by)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        okey,
                        item.owner.status.value,
                        item.owner.name,
                        item.owner.raw,
                        json.dumps(list(item.owner.candidates)),
                        item.task,
                        nkey,
                        _iso(item.due),
                        item.due_raw,
                        status.value,
                        ClosedBy.NOTE.value if m.checked else None,
                    ),
                )
                item_id = int(cur.lastrowid or 0)
                self._insert_mention(item_id, item)
                return UpsertOutcome(UpsertKind.NEW, item_id, False)

            item_id = int(row["id"])
            before = (row["due_date"], row["due_raw"], row["status"])
            self._insert_mention(item_id, item)
            self._recompute(item_id)
            after = self._conn.execute(
                "SELECT due_date, due_raw, status FROM items WHERE id=?", (item_id,)
            ).fetchone()
            return UpsertOutcome(UpsertKind.MERGED, item_id, before != tuple(after))

    def _insert_mention(self, item_id: int, item: ParsedItem) -> None:
        m = item.mention
        self._conn.execute(
            "INSERT INTO mentions(item_id, file, line, line_text, meeting_title, meeting_date,"
            " checked, due_date, due_raw) VALUES (?,?,?,?,?,?,?,?,?)",
            (
                item_id,
                m.file,
                m.line,
                m.line_text,
                m.meeting_title,
                m.meeting_date.isoformat(),
                int(m.checked),
                _iso(item.due),
                item.due_raw,
            ),
        )

    def _recompute(self, item_id: int) -> None:
        """Derive due/due_raw from the latest mentions; never downgrade done (REQ-5.6–5.8)."""
        due = self._conn.execute(
            "SELECT due_date, due_raw FROM mentions WHERE item_id=? AND due_date IS NOT NULL"
            " ORDER BY meeting_date DESC, file DESC, line DESC LIMIT 1",
            (item_id,),
        ).fetchone()
        if due is not None:
            due_date, due_raw = due["due_date"], due["due_raw"]
        else:
            raw = self._conn.execute(
                "SELECT due_raw FROM mentions WHERE item_id=? AND due_raw IS NOT NULL"
                " ORDER BY meeting_date DESC, file DESC, line DESC LIMIT 1",
                (item_id,),
            ).fetchone()
            due_date, due_raw = None, (raw["due_raw"] if raw is not None else None)
        self._conn.execute(
            "UPDATE items SET due_date=?, due_raw=? WHERE id=?", (due_date, due_raw, item_id)
        )
        self._conn.execute(
            "UPDATE items SET status='done', closed_by='note' WHERE id=? AND status='open'"
            " AND EXISTS (SELECT 1 FROM mentions WHERE item_id=? AND checked=1)",
            (item_id, item_id),
        )

    # ----- loading ----------------------------------------------------------------------------

    def _row_to_item(self, row: sqlite3.Row) -> Item:
        status = OwnerStatus(row["owner_status"])
        owner = OwnerResult(
            status,
            name=row["owner_name"],
            raw=row["owner_raw"],
            candidates=tuple(json.loads(row["candidates"])),
        )
        mentions = [
            Mention(
                file=m["file"],
                line=m["line"],
                line_text=m["line_text"],
                meeting_title=m["meeting_title"],
                meeting_date=date.fromisoformat(m["meeting_date"]),
                checked=bool(m["checked"]),
            )
            for m in self._conn.execute(
                "SELECT * FROM mentions WHERE item_id=? ORDER BY meeting_date, file, line",
                (row["id"],),
            )
        ]
        return Item(
            id=row["id"],
            owner=owner,
            task=row["task"],
            normalized_key=row["normalized_key"],
            due=_from_iso(row["due_date"]),
            due_raw=row["due_raw"],
            status=ItemStatus(row["status"]),
            closed_by=ClosedBy(row["closed_by"]) if row["closed_by"] else None,
            mentions=mentions,
        )

    def get(self, item_id: int) -> Item:
        row = self._conn.execute("SELECT * FROM items WHERE id=?", (item_id,)).fetchone()
        if row is None:
            raise ItemNotFound(item_id)
        return self._row_to_item(row)

    def all_items(self) -> list[Item]:
        rows = self._conn.execute("SELECT * FROM items ORDER BY id").fetchall()
        return [self._row_to_item(r) for r in rows]

    # ----- commands ---------------------------------------------------------------------------

    def mark_done(self, item_id: int) -> bool:
        """S-5: True if changed, False if already done (REQ-8)."""
        with self.transaction():
            item = self.get(item_id)
            if item.status is ItemStatus.DONE:
                return False
            self._conn.execute(
                "UPDATE items SET status='done', closed_by='cli' WHERE id=?", (item_id,)
            )
            return True

    def assign(self, item_id: int, owner_name: str) -> int:
        """S-6: set a resolved owner; merge into an existing same-key item (REQ-9.2, 9.3)."""
        with self.transaction():
            item = self.get(item_id)
            owner = OwnerResult.resolved(owner_name)
            okey = owner_key(owner)
            other = self._conn.execute(
                "SELECT * FROM items WHERE owner_key=? AND normalized_key=? AND id<>?",
                (okey, item.normalized_key, item_id),
            ).fetchone()
            if other is None:
                self._conn.execute(
                    "UPDATE items SET owner_key=?, owner_status=?, owner_name=?, owner_raw=NULL,"
                    " candidates='[]' WHERE id=?",
                    (okey, owner.status.value, owner_name, item_id),
                )
                return item_id

            survivor, loser = sorted((item_id, int(other["id"])))
            rows = {
                r["id"]: r
                for r in self._conn.execute(
                    "SELECT id, status, closed_by FROM items WHERE id IN (?, ?)", (survivor, loser)
                )
            }
            done = any(r["status"] == "done" for r in rows.values())
            closers = {r["closed_by"] for r in rows.values()}
            closed_by = None if not done else ("cli" if "cli" in closers else "note")
            self._conn.execute("UPDATE mentions SET item_id=? WHERE item_id=?", (survivor, loser))
            self._conn.execute("DELETE FROM items WHERE id=?", (loser,))
            self._conn.execute(
                "UPDATE items SET owner_key=?, owner_status=?, owner_name=?, owner_raw=NULL,"
                " candidates='[]', status=?, closed_by=? WHERE id=?",
                (
                    okey,
                    owner.status.value,
                    owner_name,
                    "done" if done else "open",
                    closed_by,
                    survivor,
                ),
            )
            self._recompute(survivor)
            return survivor
