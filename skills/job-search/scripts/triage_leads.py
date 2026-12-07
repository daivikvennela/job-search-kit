#!/usr/bin/env python3
"""Mark leads READY, REVIEW, or SKIP. The default CSV omits SKIP rows."""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.applylog import load_log  # noqa: E402
from kit.checks import check_profile  # noqa: E402
from kit.jscommon import SHORTLIST_COLUMNS, read_csv, write_csv  # noqa: E402
from kit.sources import triage  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Triage lead CSVs against the profile and the application log.")
    parser.add_argument("--profile", default="profile/profile.md")
    parser.add_argument("--leads", action="append", required=True)
    parser.add_argument("--log", default="")
    parser.add_argument("--output", required=True)
    parser.add_argument("--include-skips", action="store_true")
    args = parser.parse_args()
    profile_path = Path(args.profile)
    if not profile_path.is_file():
        print(f"missing {profile_path}. Copy profile/profile.template.md and fill it in.", file=sys.stderr)
        return 2
    errors, warnings, prefs = check_profile(profile_path.read_text(encoding="utf-8"), None, "search")
    for warning in warnings:
        print(f"warning: {warning}", file=sys.stderr)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    leads = []
    for path in args.leads:
        leads.extend(read_csv(path))
    log_rows = load_log(Path(args.log)) if args.log else []
    decided = triage(leads, prefs, log_rows)
    counts = Counter(row["decision"] for row in decided)
    reasons = Counter(row["decision_reason"] for row in decided if row["decision"] == "SKIP")
    visible = decided if args.include_skips else [row for row in decided if row["decision"] != "SKIP"]
    write_csv(args.output, visible, SHORTLIST_COLUMNS)
    print(
        f"READY {counts['READY']}  REVIEW {counts['REVIEW']}  SKIP {counts['SKIP']}",
        file=sys.stderr,
    )
    for reason, count in reasons.most_common(12):
        print(f"  skip {count}: {reason}", file=sys.stderr)
    print(f"wrote {len(visible)} rows to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
