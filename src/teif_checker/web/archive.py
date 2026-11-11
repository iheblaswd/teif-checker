"""Reading invoices out of a ZIP archive, defensively.

An archive is untrusted input: entry names are never used as paths, nothing
is written to disk, and size limits are enforced on the *declared and the
actual* uncompressed size, so a small file that expands enormously is refused.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import PurePosixPath

from .reporting import MAX_BYTES

MAX_ENTRIES = 200
MAX_ARCHIVE_BYTES = 20 * 1024 * 1024


class ArchiveError(ValueError):
    pass


def read_invoices(data: bytes) -> tuple[list[tuple[str, bytes]], list[dict[str, str]]]:
    """``(invoices, skipped)``: XML entries as ``(name, bytes)``, and what was left out and why."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ArchiveError("not a ZIP archive") from exc
    invoices: list[tuple[str, bytes]] = []
    skipped: list[dict[str, str]] = []
    with archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = PurePosixPath(info.filename.replace("\\", "/")).name or "facture.xml"
            if not name.lower().endswith(".xml"):
                skipped.append({"name": name, "reason": "not_xml"})
            elif len(invoices) >= MAX_ENTRIES:
                skipped.append({"name": name, "reason": "too_many"})
            elif info.file_size > MAX_BYTES:
                skipped.append({"name": name, "reason": "too_large"})
            else:
                with archive.open(info) as entry:
                    content = entry.read(MAX_BYTES + 1)  # never trust the declared size
                if len(content) > MAX_BYTES:
                    skipped.append({"name": name, "reason": "too_large"})
                elif not content.strip():
                    skipped.append({"name": name, "reason": "empty"})
                else:
                    invoices.append((name, content))
    return invoices, skipped
