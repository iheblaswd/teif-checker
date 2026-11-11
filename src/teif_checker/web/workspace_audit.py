"""What to fix first across the whole workspace.

A problem on one invoice is a typo. The same problem on forty invoices is a
setting in the invoicing software: one correction fixes them all. Problems
are ranked by the number of invoices they touch for that reason.
"""

from __future__ import annotations

from typing import Any

from . import store
from .importing import verdict

ORDER = {"error": 0, "warning": 1}


def audit(lang: str = "fr") -> dict[str, Any]:
    problems: dict[str, dict[str, Any]] = {}
    tally = {"rejected": 0, "review": 0, "compliant": 0}
    for invoice, xml in store.documents():
        report, fields = verdict(xml, lang)
        tally[fields["status"]] += 1
        label = invoice["number"] or invoice["name"]
        for finding in report["findings"]:
            if finding["severity"] == "info":
                continue
            entry = problems.setdefault(finding["code"], {
                "code": finding["code"], "severity": finding["severity"], "message": finding["message"],
                "fix": finding["fix"], "inferred": finding["inferred"], "files": 0, "invoices": []})
            entry["files"] += 1
            if len(entry["invoices"]) < 20:
                entry["invoices"].append({"id": invoice["id"], "label": label})
    ranking = sorted(problems.values(), key=lambda p: (ORDER[p["severity"]], -p["files"], p["code"]))
    return {"files": sum(tally.values()), **tally, "ranking": ranking}
