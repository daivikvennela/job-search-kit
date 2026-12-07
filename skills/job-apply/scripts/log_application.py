#!/usr/bin/env python3
"""Append one application outcome, or check whether a role was already logged."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.applylog import append_row, is_duplicate, load_log, log_path, new_row  # noqa: E402
from kit.jscommon import LOG_STATUSES  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Read or append data/applications.csv.")
    parser.add_argument("--log", default="")
    parser.add_argument("--company", required=True)
    parser.add_argument("--role", required=True)
    parser.add_argument("--url", default="")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--ats", default="")
    parser.add_argument("--status", choices=sorted(LOG_STATUSES))
    parser.add_argument("--reason", default="")
    parser.add_argument("--confirmation", default="")
    args = parser.parse_args()
    path = log_path(ROOT, args.log or None)
    rows = load_log(path)
    if args.check or not args.status:
        state = "DUPLICATE" if is_duplicate(rows, args.company, args.role, args.url) else "NEW"
        print(state)
        return 3 if state == "DUPLICATE" else 0
    if is_duplicate(rows, args.company, args.role, args.url):
        print("DUPLICATE", file=sys.stderr)
        return 3
    append_row(
        path,
        new_row(args.company, args.role, args.ats, args.url, args.status, args.reason, args.confirmation),
    )
    print(f"logged {args.status} {args.company} / {args.role}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
