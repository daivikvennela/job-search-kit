#!/usr/bin/env python3
"""Report how full the last line of each bullet is before forced justification."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.latextools import LatexError, check_bullets  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Measure natural last-line fill for each resume bullet.")
    parser.add_argument("tex")
    parser.add_argument("font", nargs="?", type=float, default=9.75)
    args = parser.parse_args()
    try:
        code, lines = check_bullets(Path(args.tex).resolve(), args.font)
    except LatexError as exc:
        print(exc, file=sys.stderr)
        return 2
    print("\n".join(lines))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
