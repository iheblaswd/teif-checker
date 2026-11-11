"""Command line: ``teif-check invoice.xml``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .engine import check
from .report import render_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="teif-check",
        description="Check Tunisian e-invoices (TEIF / El Fatoora) before sending them to TTN.",
    )
    parser.add_argument("files", nargs="+", type=Path, help="TEIF XML file(s) to check")
    parser.add_argument("--lang", choices=["fr", "en"], default="fr")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--version", action="version", version=f"teif-check {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    results = []
    for path in args.files:
        if not path.is_file():
            print(f"{path}: file not found", file=sys.stderr)
            return 2
        results.append(check(path, lang=args.lang))
    if args.json:
        print(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2))
    else:
        print("\n\n".join(render_text(r, args.lang) for r in results))
    return 0 if all(r.valid for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
