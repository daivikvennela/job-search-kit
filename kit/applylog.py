"""Append-only application log. The CSV is the dedupe source of truth."""

from __future__ import annotations

import csv
from datetime import datetime, timezone
from pathlib import Path

from kit.jscommon import LOG_COLUMNS, LOG_STATUSES, norm_link, norm_role, read_csv, same_company

try:
    import fcntl
except ImportError:  # pragma: no cover - non-Unix
    fcntl = None


def log_path(root: Path, override: str | None = None) -> Path:
    return Path(override) if override else root / "data" / "applications.csv"


def is_duplicate(rows: list[dict], company: str, role: str, url: str = "") -> bool:
    role_key = norm_role(role)
    link_key = norm_link(url) if url else ""
    for row in rows:
        same_role = same_company(company, row.get("company", "")) and norm_role(row.get("role", "")) == role_key
        same_link = bool(link_key) and norm_link(row.get("url", "")) == link_key
        if same_role or same_link:
            return True
    return False


def new_row(company: str, role: str, ats: str, url: str, status: str, reason: str, confirmation: str = "") -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "company": company,
        "role": role,
        "ats": ats,
        "url": url,
        "status": status,
        "reason": reason,
        "confirmation": confirmation,
    }


def append_row(path: Path, row: dict) -> None:
    if row.get("status") not in LOG_STATUSES:
        raise ValueError(f"status must be one of: {', '.join(sorted(LOG_STATUSES))}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+", encoding="utf-8", newline="") as handle:
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        handle.seek(0)
        existing = handle.read()
        handle.seek(0, 2)
        writer = csv.DictWriter(handle, fieldnames=LOG_COLUMNS, extrasaction="ignore", lineterminator="\n")
        if not existing.strip():
            writer.writeheader()
        writer.writerow({key: row.get(key, "") for key in LOG_COLUMNS})
        if fcntl is not None:
            fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def load_log(path: Path) -> list[dict]:
    return read_csv(path)
