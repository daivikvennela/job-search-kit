#!/usr/bin/env python3
"""Check the profile at the search, tailor, or apply bar."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.checks import check_profile  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate profile.md and, for apply, answer_bank.md.")
    parser.add_argument("profile")
    parser.add_argument("--for", dest="level", choices=["search", "tailor", "apply"], required=True)
    args = parser.parse_args()
    profile_path = Path(args.profile)
    if not profile_path.is_file():
        print(f"missing {profile_path}", file=sys.stderr)
        return 2
    answer_path = profile_path.parent / "answer_bank.md"
    answer_text = answer_path.read_text(encoding="utf-8") if answer_path.is_file() else None
    errors, warnings, _ = check_profile(profile_path.read_text(encoding="utf-8"), answer_text, args.level)
    for warning in warnings:
        print(f"warning: {warning}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"ok for {args.level}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
