#!/usr/bin/env python3
"""Flag outreach that is the wrong length, unfinished, or full of filler."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.textcheck import lint_message  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint a drafted outreach message.")
    parser.add_argument("message")
    args = parser.parse_args()
    flags = lint_message(Path(args.message).read_text(encoding="utf-8"))
    if not flags:
        print("OK")
        return 0
    print("\n".join(flags))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
