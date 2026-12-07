#!/usr/bin/env python3
"""Turn a SimplifyJobs-style README into a lead CSV. Run from anywhere."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.jscommon import LEAD_COLUMNS, write_csv  # noqa: E402
from kit.sources import parse_simplify  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Parse a SimplifyJobs-style internship README into a lead CSV.")
    parser.add_argument("readme")
    parser.add_argument("--output", required=True)
    parser.add_argument("--source", default="curated-list")
    parser.add_argument("--include-closed", action="store_true")
    args = parser.parse_args()
    text = Path(args.readme).read_text(encoding="utf-8")
    rows = parse_simplify(text, source=args.source, include_closed=args.include_closed)
    write_csv(args.output, rows, LEAD_COLUMNS)
    print(f"wrote {len(rows)} rows to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
