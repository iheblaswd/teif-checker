"""Measure the checker on seeded defects.

    python -m eval.evaluate            # table
    python -m eval.evaluate --json     # machine-readable

Two numbers matter:

* detection: of the seeded defects, how many raise the expected code;
* noise: on clean invoices, how many errors or warnings are raised (must be 0).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from teif_checker.engine import check

from .mutations import MUTATIONS

FIXTURES = Path(__file__).parent.parent / "fixtures"
CLEAN = ("valid-invoice.xml", "signed-invoice.xml")


def run() -> dict:
    bases = {name: (FIXTURES / name).read_text(encoding="utf-8") for name in CLEAN}
    rows = []
    for mutation in MUTATIONS:
        result = check(mutation.apply(bases[mutation.base]))
        codes = result.codes()
        rows.append({
            "name": mutation.name,
            "expected": mutation.expected,
            "detected": mutation.expected in codes,
            "raised": sorted(set(codes) - {"I_SIG_000"}),
        })
    noise = {}
    for name, xml in bases.items():
        result = check(xml)
        noise[name] = [f.code for f in result.findings if f.severity != "info"]
    detected = sum(row["detected"] for row in rows)
    return {
        "mutations": len(rows),
        "detected": detected,
        "detection_rate": round(detected / len(rows), 4),
        "rules_covered": len({row["expected"] for row in rows if row["detected"]}),
        "false_alarms_on_clean_invoices": sum(len(v) for v in noise.values()),
        "noise": noise,
        "rows": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    report = run()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for row in report["rows"]:
            mark = "ok  " if row["detected"] else "MISS"
            print(f"{mark} {row['name']:<40} expects {row['expected']:<13} raised {' '.join(row['raised'])}")
        print(f"\ndetected {report['detected']}/{report['mutations']} seeded defects "
              f"({report['detection_rate']:.0%}), covering {report['rules_covered']} rules")
        print(f"false alarms on clean invoices: {report['false_alarms_on_clean_invoices']}")
    ok = report["detected"] == report["mutations"] and report["false_alarms_on_clean_invoices"] == 0
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
