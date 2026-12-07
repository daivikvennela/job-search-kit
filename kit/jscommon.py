"""Profile loading, lead matching, and CSV helpers. No network and no LaTeX."""

from __future__ import annotations

import csv
import html
import json
import re
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

LEAD_COLUMNS = [
    "source",
    "employer",
    "role",
    "location",
    "pay",
    "hours_or_term",
    "status",
    "link",
    "age_days",
    "remote",
    "workplace",
    "sponsorship",
    "citizenship_required",
    "auto_apply",
    "category",
    "notes",
]

SHORTLIST_COLUMNS = LEAD_COLUMNS + ["decision", "decision_reason"]

LOG_COLUMNS = [
    "timestamp",
    "company",
    "role",
    "ats",
    "url",
    "status",
    "reason",
    "confirmation",
]

LOG_STATUSES = {
    "SUBMITTED",
    "SKIPPED",
    "NOT SUBMITTED",
    "NEEDS YOU",
    "PENDING VERIFY",
    "DRY RUN",
}

APPLY_CAP_MAX = 25

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_content",
    "utm_term",
    "ref",
    "gh_src",
}

AUTO_HOSTS = (
    "boards.greenhouse.io",
    "job-boards.greenhouse.io",
    "jobs.lever.co",
    "jobs.eu.lever.co",
    "jobs.ashbyhq.com",
    "apply.workable.com",
    "ats.rippling.com",
)

# Title words students type, and the words that actually show up in postings.
PHRASE_ALIASES = {
    "swe": "software engineer",
    "sde": "software engineer",
    "mle": "machine learning engineer",
    "ml": "machine learning",
    "pm": "product manager",
}

CITY_ALIASES = {
    "san francisco": ["san francisco", "sf", "bay area"],
    "sf": ["san francisco", "sf", "bay area"],
    "bay area": ["bay area", "san francisco", "sf"],
    "new york": ["new york", "nyc", "manhattan", "brooklyn"],
    "nyc": ["new york", "nyc", "manhattan", "brooklyn"],
    "ny": ["new york", "nyc"],
    "seattle": ["seattle"],
    "los angeles": ["los angeles", "la"],
    "la": ["los angeles", "la"],
    "boston": ["boston", "cambridge"],
    "austin": ["austin"],
    "chicago": ["chicago"],
    "denver": ["denver"],
    "atlanta": ["atlanta"],
    "washington": ["washington", "dc"],
    "dc": ["washington", "dc"],
}

COUNTRY_PATTERNS = [
    ("united states", re.compile(r"united states|\busa\b|u\.s\.a\.?|u\.s\.", re.I)),
    ("canada", re.compile(r"\bcanada\b", re.I)),
    ("united kingdom", re.compile(r"united kingdom|\buk\b|u\.k\.", re.I)),
    ("ireland", re.compile(r"\bireland\b", re.I)),
    ("germany", re.compile(r"\bgermany\b", re.I)),
    ("france", re.compile(r"\bfrance\b", re.I)),
    ("india", re.compile(r"\bindia\b", re.I)),
    ("singapore", re.compile(r"\bsingapore\b", re.I)),
    ("australia", re.compile(r"\baustralia\b", re.I)),
    ("netherlands", re.compile(r"\bnetherlands\b", re.I)),
    ("japan", re.compile(r"\bjapan\b", re.I)),
    ("mexico", re.compile(r"\bmexico\b", re.I)),
    ("brazil", re.compile(r"\bbrazil\b", re.I)),
    ("israel", re.compile(r"\bisrael\b", re.I)),
    ("china", re.compile(r"\bchina\b", re.I)),
    ("sweden", re.compile(r"\bsweden\b", re.I)),
    ("switzerland", re.compile(r"\bswitzerland\b", re.I)),
    ("poland", re.compile(r"\bpoland\b", re.I)),
    ("spain", re.compile(r"\bspain\b", re.I)),
    ("south korea", re.compile(r"south korea|\bkorea\b", re.I)),
]

COUNTRY_NAMES = {
    "us": "united states",
    "usa": "united states",
    "u.s.": "united states",
    "u.s.a.": "united states",
    "united states": "united states",
    "america": "united states",
    "uk": "united kingdom",
    "u.k.": "united kingdom",
    "united kingdom": "united kingdom",
    "britain": "united kingdom",
    "england": "united kingdom",
}


def repo_root_from_script(script_file: str | Path) -> Path:
    """skills/<name>/scripts/<file>.py -> repository root."""
    return Path(script_file).resolve().parents[3]


def extract_json_block(text: str) -> dict:
    match = re.search(r"```json\s*(.*?)\s*```", text, re.S)
    if not match:
        raise ValueError("No ```json block found")
    return json.loads(match.group(1))


def load_profile_text(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def section(text: str, name: str) -> str:
    match = re.search(rf"^## {re.escape(name)}\s*$", text, re.M)
    if not match:
        return ""
    rest = text[match.end() :]
    nxt = re.search(r"^## ", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def field(text: str, label: str) -> str:
    match = re.search(rf"^-\s*{re.escape(label)}:\s*(.*)$", text, re.M)
    return match.group(1).strip() if match else ""


def is_placeholder(value: str | None) -> bool:
    text = (value or "").strip()
    if not text:
        return True
    if "[" in text or "]" in text:
        return True
    return text.lower() in {"todo", "tbd", "xxx", "n/a", "na", "your name", "fullname"}


def canonical_country(name: str) -> str:
    key = name.lower().strip()
    return COUNTRY_NAMES.get(key, key)


def mentioned_countries(location: str) -> set[str]:
    found = set()
    for name, pattern in COUNTRY_PATTERNS:
        if pattern.search(location or ""):
            found.add(name)
    return found


def norm_company(name: str) -> str:
    text = (name or "").lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    drop = {"inc", "llc", "ltd", "co", "corp", "corporation", "company", "the"}
    return " ".join(part for part in text.split() if part not in drop)


def norm_role(name: str) -> str:
    text = (name or "").lower()
    text = re.sub(r"[^a-z0-9+#]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def norm_link(url: str) -> str:
    raw = (url or "").strip()
    parts = urllib.parse.urlsplit(raw)
    query = [
        (key, value)
        for key, value in urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        if key.lower() not in TRACKING_PARAMS
    ]
    host = parts.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = parts.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((parts.scheme.lower(), host, path, urllib.parse.urlencode(query), ""))


def host_of(url: str) -> str:
    host = urllib.parse.urlsplit(url or "").netloc.lower()
    return host[4:] if host.startswith("www.") else host


def is_auto_apply(url: str) -> bool:
    host = host_of(url)
    return any(host == allowed or host.endswith("." + allowed) for allowed in AUTO_HOSTS)


def prefer_link(hrefs: list[str]) -> str:
    cleaned = []
    for href in hrefs:
        href = html.unescape(href.strip())
        if not href or href.startswith(("#", "mailto:", "javascript:")):
            continue
        cleaned.append(norm_link(href))
    if not cleaned:
        return ""
    for href in cleaned:
        if is_auto_apply(href):
            return href
    for href in cleaned:
        if "simplify.jobs" not in host_of(href):
            return href
    return cleaned[0]


def expand_title(text: str) -> set[str]:
    lowered = (text or "").lower().replace("engineering", "engineer")
    lowered = lowered.replace("internships", "intern").replace("internship", "intern")
    tokens = re.findall(r"[a-z0-9+#]+", lowered)
    words = set(tokens)
    for token in tokens:
        extra = PHRASE_ALIASES.get(token)
        if extra:
            words.update(re.findall(r"[a-z0-9+#]+", extra))
    return words


def role_matches(title: str, target_roles: list[str]) -> bool:
    if not target_roles:
        return True
    title_words = expand_title(title)
    for role in target_roles:
        needed = [word for word in expand_title(role) if len(word) >= 4]
        if needed and all(word in title_words for word in needed):
            return True
    return False


def wants_only_internships(target_roles: list[str]) -> bool:
    if not target_roles:
        return False
    return all(
        any(word in role.lower() for word in ("intern", "co-op", "coop"))
        for role in target_roles
    )


def names_a_cycle(text: str) -> bool:
    lowered = (text or "").lower()
    if any(season in lowered for season in ("summer", "winter", "fall", "spring", "autumn")):
        return True
    return re.search(r"20\d{2}", lowered) is not None


def term_ok(hours_or_term: str, terms: list[str]) -> bool:
    if not terms or not (hours_or_term or "").strip():
        return True
    if not names_a_cycle(hours_or_term):
        return True
    blob = hours_or_term.lower()
    return any(term.lower() in blob for term in terms)


def city_match(location: str, cities: list[str]) -> bool:
    loc = location or ""
    for city in cities:
        key = city.lower().strip()
        names = CITY_ALIASES.get(key, [key])
        for name in names:
            if re.search(rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])", loc, re.I):
                return True
    return False


def location_decision(location: str, workplace: str, prefs: dict) -> tuple[str, str]:
    """Return (keep|review|skip, reason)."""
    if prefs.get("anywhere"):
        return "keep", ""
    cities = prefs.get("cities") or []
    want_remote = bool(prefs.get("remote"))
    loc = location or ""
    workplace = (workplace or "unknown").lower()
    city_hit = city_match(loc, cities)
    is_remote = workplace == "remote" or "remote" in loc.lower()
    is_hybrid = workplace == "hybrid" or "hybrid" in loc.lower()
    allowed = {canonical_country(name) for name in prefs.get("countries") or []}
    mentioned = mentioned_countries(loc)
    if allowed and mentioned and not (mentioned & allowed):
        return "skip", "country is outside the profile"
    if city_hit:
        return "keep", ""
    if is_remote and want_remote:
        if allowed and not mentioned:
            return "review", "remote posting does not name a country"
        return "keep", ""
    if is_hybrid and want_remote and not cities:
        return "keep", ""
    if is_hybrid and want_remote:
        return "review", "hybrid role is outside your cities"
    if not cities and not want_remote:
        return "review", "location preferences are incomplete"
    return "skip", "location is outside the profile"


def workplace_of(location: str, explicit: str | None = None) -> str:
    if explicit:
        value = explicit.lower().replace("-", "").replace("_", "")
        if value in {"remote"}:
            return "remote"
        if value in {"hybrid"}:
            return "hybrid"
        if value in {"onsite"}:
            return "onsite"
    loc = (location or "").lower()
    if "hybrid" in loc:
        return "hybrid"
    if "remote" in loc:
        return "remote"
    if location:
        return "onsite"
    return "unknown"


def usd_amounts(pay: str) -> list[int]:
    text = pay or ""
    if text.lower() in {"", "not shown"}:
        return []
    codes = set(re.findall(r"\b[A-Z]{3}\b", text))
    if codes and "USD" not in codes and "$" not in text:
        return []
    amounts = []
    for match in re.finditer(r"\$?\s*(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\s*([kK])?", text):
        number = float(match.group(1).replace(",", ""))
        if match.group(2):
            number *= 1000
        if number >= 1000:
            amounts.append(int(number))
    return amounts


def pay_ok(pay: str, pay_min_usd: int | float | None) -> bool:
    if not pay_min_usd:
        return True
    amounts = usd_amounts(pay)
    if not amounts:
        return True
    return max(amounts) >= pay_min_usd


def same_company(left: str, right: str) -> bool:
    first, second = norm_company(left), norm_company(right)
    if not first or not second:
        return False
    if first == second:
        return True
    shorter, longer = (first, second) if len(first) <= len(second) else (second, first)
    if len(shorter) < 3:
        return False
    return re.search(rf"\b{re.escape(shorter)}\b", longer) is not None


def company_excluded(employer: str, excluded: list[str]) -> bool:
    return any(same_company(employer, raw) for raw in excluded)


def category_excluded(blob: str, excluded: list[str]) -> str:
    text = (blob or "").lower()
    for phrase in excluded:
        token = phrase.lower().strip()
        if token and token in text:
            return token
    return ""


def age_from_label(label: str) -> int | None:
    match = re.search(
        r"(\d+)\s*(hours|hour|hrs|hr|days|day|weeks|week|months|month|mo|h|d|w)\b",
        (label or "").lower(),
    )
    if not match:
        return None
    count = int(match.group(1))
    unit = match.group(2)
    if unit in {"h", "hr", "hrs", "hour", "hours"}:
        return 0
    if unit in {"d", "day", "days"}:
        return count
    if unit in {"w", "week", "weeks"}:
        return count * 7
    return count * 30


def age_from_timestamp(value, now: datetime | None = None) -> int | None:
    if value is None or value == "":
        return None
    moment = now or datetime.now(timezone.utc)
    if isinstance(value, (int, float)):
        # Lever's createdAt is milliseconds. Greenhouse ISO strings are handled below.
        seconds = value / 1000 if value > 10_000_000_000 else value
        then = datetime.fromtimestamp(seconds, timezone.utc)
    else:
        text = str(value).replace("Z", "+00:00")
        then = datetime.fromisoformat(text)
        if then.tzinfo is None:
            then = then.replace(tzinfo=timezone.utc)
    return max(0, (moment - then.astimezone(timezone.utc)).days)


def greenhouse_pay(ranges: list | None) -> str:
    parts = []
    for item in ranges or []:
        if not isinstance(item, dict):
            continue
        currency = item.get("currency_type") or ""
        minimum = item.get("min_cents")
        maximum = item.get("max_cents")

        def dollars(cents):
            return None if cents is None else int(round(cents / 100))

        low, high = dollars(minimum), dollars(maximum)
        if low and high:
            parts.append(f"{currency} {low}-{high}".strip())
        elif low or high:
            parts.append(f"{currency} {low or high}".strip())
    return " | ".join(parts) if parts else "Not shown"


def ashby_pay(job: dict) -> str:
    if not job.get("shouldDisplayCompensationOnJobPostings", True):
        return "Not shown"
    compensation = job.get("compensation") or {}
    text = compensation.get("scrapeableCompensationSalarySummary") or compensation.get(
        "compensationTierSummary"
    ) or ""
    text = re.split(r"[•|]", text)[0].strip()
    return text or "Not shown"


def clean_text(value: str) -> str:
    text = html.unescape(value or "")
    text = re.sub(r"<br\s*/?>", " / ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("\N{FIRE}", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def write_csv(path: str | Path, rows: list[dict], columns: list[str]) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in columns})


def read_csv(path: str | Path) -> list[dict]:
    file = Path(path)
    if not file.exists():
        return []
    with file.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def blank_lead() -> dict:
    return {key: "" for key in LEAD_COLUMNS}
