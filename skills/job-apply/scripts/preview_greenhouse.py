#!/usr/bin/env python3
"""Read a Greenhouse job's public questions and mark any that block an automatic apply.

Exit 4 when a required question is not covered by the profile. That is a stop,
not a guess.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from kit.questions import classify_greenhouse_job, has_block  # noqa: E402

USER_AGENT = "job-search-kit/1.0 (personal job search; read-only)"


def job_parts(url: str) -> tuple[str, str]:
    match = re.search(r"greenhouse\.io/([^/]+)/jobs/(\d+)", url)
    if not match:
        raise ValueError("URL is not a Greenhouse job URL (expected ...greenhouse.io/<board>/jobs/<id>)")
    return match.group(1), match.group(2)


def main() -> int:
    parser = argparse.ArgumentParser(description="Classify questions on a public Greenhouse posting.")
    parser.add_argument("url")
    args = parser.parse_args()
    try:
        slug, job_id = job_parts(args.url)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 2
    endpoint = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs/{job_id}?questions=true"
    request = urllib.request.Request(endpoint, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.loads(response.read().decode())
    rows = classify_greenhouse_job(payload)
    for row in rows:
        required = "required" if row["required"] else "optional"
        print(f"{row['kind']}\t{required}\t{row['label']}")
    if has_block(rows):
        print("BLOCK: a required question is not in the standard profile. Log NEEDS YOU.", file=sys.stderr)
        return 4
    print("no blocking questions", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
