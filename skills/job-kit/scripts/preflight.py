#!/usr/bin/env python3
"""One check before search, tailor, or apply. Run from the repository root."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.checks import check_profile  # noqa: E402
from kit.jscommon import read_csv  # noqa: E402
from kit.latextools import missing_tools  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that this clone is ready for a search, tailor, or apply run.")
    parser.add_argument("--profile", default="profile/profile.md")
    parser.add_argument("--for", dest="level", choices=["search", "tailor", "apply"], required=True)
    args = parser.parse_args()
    profile_path = Path(args.profile)
    if not profile_path.is_file():
        print("Copy profile/profile.template.md to profile/profile.md and fill it in.")
        print("Copy profile/answer_bank.template.md to profile/answer_bank.md.")
        return 2
    answer_path = profile_path.parent / "answer_bank.md"
    answer_text = answer_path.read_text(encoding="utf-8") if answer_path.is_file() else None
    if args.level == "apply" and answer_text is None:
        print("Copy profile/answer_bank.template.md to profile/answer_bank.md and confirm the answers you want used.")
    errors, warnings, prefs = check_profile(profile_path.read_text(encoding="utf-8"), answer_text, args.level)
    for warning in warnings:
        print(f"warning: {warning}")
    if errors:
        print("\n".join(errors))
        return 1
    log = read_csv(ROOT / "data" / "applications.csv")
    print(f"ok for {args.level}")
    print(f"apply_mode: {prefs.get('apply_mode', 'dry-run')}")
    print(f"apply_cap: {prefs.get('apply_cap', '')}")
    print(f"target_roles: {len(prefs.get('target_roles') or [])}")
    print(f"target_companies: {len(prefs.get('target_companies') or [])}")
    print(f"application_log_rows: {len(log)}")
    missing = missing_tools()
    print("latex: " + ("ready" if not missing else "missing " + ", ".join(missing)))
    resume = prefs.get("resume_pdf") or ""
    print(f"resume_pdf: {'found' if resume and Path(resume).is_file() else 'not built yet'} ({resume})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
