"""Command line: ``teif-check invoice.xml``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .audit import audit, collect
from .audit import render_markdown as render_audit
from .explain import render_markdown
from .report import render_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="teif-check",
        description="Check Tunisian e-invoices (TEIF / El Fatoora) before sending them to TTN.",
    )
    parser.add_argument("files", nargs="+", type=Path, help="TEIF XML file(s) or folder(s) to check")
    parser.add_argument("--lang", choices=["fr", "en"], default="fr")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--explain", action="store_true",
                        help="business-language report: why each problem matters and how to fix it")
    parser.add_argument("--audit", action="store_true",
                        help="summary over all files: verdict per file and what to fix first")
    parser.add_argument("--out", type=Path, help="write the report to this file instead of the screen")
    parser.add_argument("--version", action="version", version=f"teif-check {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    for path in args.files:
        if not path.exists():
            print(f"{path}: file not found", file=sys.stderr)
            return 2
    if not collect(args.files):
        print("no XML file to check", file=sys.stderr)
        return 2
    report = audit(args.files, lang=args.lang)
    results = report.results
    if args.json:
        payload = report.to_dict() if args.audit else [r.to_dict() for r in results]
        text = json.dumps(payload, ensure_ascii=False, indent=2)
    elif args.audit:
        text = render_audit(report, args.lang)
    elif args.explain:
        text = "\n\n".join(render_markdown(r, args.lang) for r in results)
    else:
        text = "\n\n".join(render_text(r, args.lang) for r in results)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0 if all(r.valid for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
