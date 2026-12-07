#!/usr/bin/env python3
"""Fill a one-page LaTeX resume to the bottom margin and refuse a bad PDF."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.latextools import LatexError, fit_page  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Search spacing so a resume fills one page without overfull lines.")
    parser.add_argument("tex")
    parser.add_argument("output")
    parser.add_argument("font", nargs="?", type=float, default=9.75)
    parser.add_argument("--expect", default="", help="Text that must appear in the extracted PDF, usually the legal name.")
    args = parser.parse_args()
    output = Path(args.output)
    if output.suffix.lower() != ".pdf":
        output = output.with_suffix(".pdf")
    try:
        print(fit_page(Path(args.tex).resolve(), output, args.font, args.expect))
    except LatexError as exc:
        print(exc, file=sys.stderr)
        message = str(exc)
        if message.startswith("Overfull") or message.startswith("PDF text") or "extractable" in message:
            return 3
        if "does not fit" in message.lower() or "bottom margin" in message.lower():
            return 1
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
