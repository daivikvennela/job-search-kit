#!/usr/bin/env python3
"""Read public Greenhouse, Lever, and Ashby boards named in the profile.

This only downloads posting lists. It never submits an application.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.checks import check_profile  # noqa: E402
from kit.jscommon import LEAD_COLUMNS, write_csv  # noqa: E402
from kit.sources import rows_from_ashby, rows_from_greenhouse, rows_from_lever  # noqa: E402

USER_AGENT = "job-search-kit/1.0 (personal job search; read-only)"


def fetch_json(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return json.loads(response.read().decode())


def board_url(ats: str, slug: str) -> str:
    if ats == "greenhouse":
        return f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?pay_transparency=true"
    if ats == "lever":
        return f"https://api.lever.co/v0/postings/{slug}?mode=json"
    if ats == "ashby":
        return f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true"
    raise ValueError(ats)


def rows_for(ats: str, payload, name: str, slug: str) -> list[dict]:
    if ats == "greenhouse":
        return rows_from_greenhouse(payload, name, slug)
    if ats == "lever":
        return rows_from_lever(payload, name)
    return rows_from_ashby(payload, name)


def main() -> int:
    parser = argparse.ArgumentParser(description="Download open jobs from the profile's target companies.")
    parser.add_argument("--profile", default="profile/profile.md")
    parser.add_argument("--output", required=True)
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
    rows: list[dict] = []
    companies = prefs.get("target_companies") or []
    if not companies:
        print("no target_companies; wrote an empty board file", file=sys.stderr)
    for company in companies:
        name, ats, slug = company["name"], company["ats"], company["slug"]
        url = board_url(ats, slug)
        try:
            payload = fetch_json(url)
        except urllib.error.HTTPError as exc:
            print(f"{name}: {ats} slug '{slug}' returned HTTP {exc.code}. Check the careers URL.", file=sys.stderr)
            continue
        except Exception as exc:  # noqa: BLE001 - one bad board should not stop the others
            print(f"{name}: {exc}", file=sys.stderr)
            continue
        found = rows_for(ats, payload, name, slug)
        print(f"{name}: {len(found)} open postings", file=sys.stderr)
        rows.extend(found)
    write_csv(args.output, rows, LEAD_COLUMNS)
    print(f"wrote {len(rows)} rows to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
