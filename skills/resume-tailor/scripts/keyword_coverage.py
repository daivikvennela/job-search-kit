#!/usr/bin/env python3
"""Show posting words to add from the profile, and words that must not be invented."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.textcheck import coverage  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare a posting, the profile, and a resume source.")
    parser.add_argument("posting")
    parser.add_argument("profile")
    parser.add_argument("resume")
    args = parser.parse_args()
    report = coverage(
        Path(args.posting).read_text(encoding="utf-8"),
        Path(args.profile).read_text(encoding="utf-8"),
        Path(args.resume).read_text(encoding="utf-8"),
    )
    for label in ("add_from_profile", "do_not_invent", "covered"):
        words = report[label]
        print(f"{label}: {', '.join(words) if words else '(none)'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
