"""The workspace: imported invoices kept in a local SQLite file.

One workspace per server, no user accounts. Invoices stay on the machine that
runs the server (``TEIF_DATA_DIR``, by default ``~/.teif-checker``) until they
are deleted from the page.
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATUSES = ("rejected", "review", "compliant")

_SCHEMA = """
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    imported_at TEXT NOT NULL,
    xml BLOB NOT NULL,
    number TEXT NOT NULL DEFAULT '',
    customer TEXT NOT NULL DEFAULT '',
    total TEXT NOT NULL DEFAULT '',
    currency TEXT NOT NULL DEFAULT '',
    issued TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL,
    errors INTEGER NOT NULL DEFAULT 0,
    warnings INTEGER NOT NULL DEFAULT 0,
    signed INTEGER NOT NULL DEFAULT 0,
    filed INTEGER NOT NULL DEFAULT 0
)
"""
_SUMMARY = ("id, name, imported_at, number, customer, total, currency, issued, "
            "status, errors, warnings, signed, filed")


def data_dir() -> Path:
    return Path(os.environ.get("TEIF_DATA_DIR") or Path.home() / ".teif-checker")


def _connect() -> sqlite3.Connection:
    folder = data_dir()
    folder.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(folder / "workspace.db")
    connection.row_factory = sqlite3.Row
    connection.execute(_SCHEMA)
    return connection


def _row(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["signed"], item["filed"] = bool(item["signed"]), bool(item["filed"])
    return item


def add(name: str, xml: bytes, summary: dict[str, Any]) -> dict[str, Any]:
    """Store an invoice with the summary computed at import. Returns its row."""
    fields = {key: summary.get(key, "") for key in ("number", "customer", "total", "currency", "issued")}
    with closing(_connect()) as db, db:
        cursor = db.execute(
            "INSERT INTO invoices (name, imported_at, xml, number, customer, total, currency, issued, "
            "status, errors, warnings, signed, filed) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (name[:200], datetime.now(timezone.utc).isoformat(timespec="seconds"), xml,
             fields["number"], fields["customer"], fields["total"], fields["currency"], fields["issued"],
             summary["status"], summary.get("errors", 0), summary.get("warnings", 0),
             int(bool(summary.get("signed"))), int(bool(summary.get("filed")))))
        return get(cursor.lastrowid, db)[0]


def update(invoice_id: int, summary: dict[str, Any]) -> None:
    """Refresh the verdict of a stored invoice (the rules may have changed)."""
    with closing(_connect()) as db, db:
        db.execute("UPDATE invoices SET status=?, errors=?, warnings=?, signed=?, filed=? WHERE id=?",
                   (summary["status"], summary.get("errors", 0), summary.get("warnings", 0),
                    int(bool(summary.get("signed"))), int(bool(summary.get("filed"))), invoice_id))


def get(invoice_id: int, db: sqlite3.Connection | None = None) -> tuple[dict[str, Any], bytes] | None:
    """``(summary, xml)`` or None."""
    own = db is None
    db = db or _connect()
    try:
        row = db.execute(f"SELECT {_SUMMARY}, xml FROM invoices WHERE id=?", (invoice_id,)).fetchone()
    finally:
        if own:
            db.close()
    if row is None:
        return None
    item = _row(row)
    return item, bytes(item.pop("xml"))


def list_all(status: str | None = None) -> list[dict[str, Any]]:
    query, args = f"SELECT {_SUMMARY} FROM invoices", ()
    if status in STATUSES:
        query, args = query + " WHERE status=?", (status,)
    with closing(_connect()) as db:
        return [_row(row) for row in db.execute(query + " ORDER BY id DESC", args)]


def counts() -> dict[str, int]:
    with closing(_connect()) as db:
        found = dict(db.execute("SELECT status, COUNT(*) FROM invoices GROUP BY status").fetchall())
    result = {status: found.get(status, 0) for status in STATUSES}
    result["all"] = sum(result.values())
    return result


def documents() -> list[tuple[dict[str, Any], bytes]]:
    """Every stored invoice with its XML, oldest first."""
    with closing(_connect()) as db:
        rows = db.execute(f"SELECT {_SUMMARY}, xml FROM invoices ORDER BY id").fetchall()
    out = []
    for row in rows:
        item = _row(row)
        out.append((item, bytes(item.pop("xml"))))
    return out


def delete(invoice_id: int) -> bool:
    with closing(_connect()) as db, db:
        return db.execute("DELETE FROM invoices WHERE id=?", (invoice_id,)).rowcount > 0


def clear() -> int:
    with closing(_connect()) as db, db:
        return db.execute("DELETE FROM invoices").rowcount
