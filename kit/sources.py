"""Pure parsers and triage. Network lives in the fetch script."""

from __future__ import annotations

import re

from kit.jscommon import (
    LEAD_COLUMNS,
    age_from_label,
    age_from_timestamp,
    ashby_pay,
    blank_lead,
    category_excluded,
    clean_text,
    company_excluded,
    greenhouse_pay,
    is_auto_apply,
    location_decision,
    names_a_cycle,
    norm_company,
    norm_link,
    norm_role,
    pay_ok,
    prefer_link,
    role_matches,
    same_company,
    term_ok,
    wants_only_internships,
    workplace_of,
)

LOCK = "\N{LOCK}"
NO_SPONSORSHIP = "\N{PASSPORT CONTROL}"
US_FLAG = "\N{REGIONAL INDICATOR SYMBOL LETTER U}\N{REGIONAL INDICATOR SYMBOL LETTER S}"


def _plain(text: str) -> str:
    for mark in (LOCK, NO_SPONSORSHIP, US_FLAG, "\ufe0f"):
        text = text.replace(mark, "")
    return clean_text(text)


def _heading(text: str) -> str:
    text = re.sub(r"^#+\s*", "", text or "")
    text = re.sub(r"[^A-Za-z0-9 &/,-]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_simplify(text: str, source: str = "curated-list", include_closed: bool = False) -> list[dict]:
    """Parse a SimplifyJobs-style README. Age and location are left for triage."""
    headings = [(match.start(), _heading(match.group(1))) for match in re.finditer(r"^##\s+(.+)$", text, re.M)]
    rows = []
    last_company = ""
    for match in re.finditer(r"<tr>(.*?)</tr>", text, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", match.group(1), re.S)
        if len(cells) < 5:
            continue
        company = _plain(cells[0])
        if company.startswith("↳") or company in {"", "↳"}:
            company = last_company
        else:
            last_company = company
        role = _plain(cells[1])
        location = _plain(cells[2])
        if len(cells) >= 6:
            term, application, age_label = cells[3], cells[4], cells[-1]
        else:
            term, application, age_label = "", cells[3], cells[-1]
        raw = match.group(0)
        closed = LOCK in raw
        if closed and not include_closed:
            continue
        link = prefer_link(re.findall(r'href="([^"]+)"', application))
        category = ""
        for position, heading in headings:
            if position < match.start():
                category = heading
            else:
                break
        age = age_from_label(clean_text(age_label))
        place = workplace_of(location)
        lead = blank_lead()
        lead.update(
            {
                "source": source,
                "employer": company,
                "role": role,
                "location": location,
                "pay": "Not shown",
                "hours_or_term": _plain(term),
                "status": "Closed" if closed else "Open",
                "link": link,
                "age_days": "" if age is None else str(age),
                "remote": "yes" if place == "remote" else "no",
                "workplace": place,
                "sponsorship": "none" if NO_SPONSORSHIP in raw else "unknown",
                "citizenship_required": "yes" if US_FLAG in raw else "no",
                "auto_apply": "yes" if is_auto_apply(link) else "no",
                "category": category,
                "notes": "",
            }
        )
        rows.append(lead)
    return rows


def _lead_from_board(
    *,
    source: str,
    employer: str,
    role: str,
    location: str,
    pay: str,
    hours: str,
    link: str,
    age: int | None,
    workplace: str,
    category: str,
    notes: str = "",
) -> dict:
    place = workplace_of(location, workplace)
    lead = blank_lead()
    lead.update(
        {
            "source": source,
            "employer": employer,
            "role": role or "",
            "location": location or "",
            "pay": pay or "Not shown",
            "hours_or_term": hours or "",
            "status": "Open",
            "link": link,
            "age_days": "" if age is None else str(age),
            "remote": "yes" if place == "remote" else "no",
            "workplace": place,
            "sponsorship": "unknown",
            "citizenship_required": "no",
            "auto_apply": "yes" if is_auto_apply(link) else "no",
            "category": category or "",
            "notes": notes,
        }
    )
    return lead


def rows_from_greenhouse(payload: dict, company: str, slug: str, now=None) -> list[dict]:
    rows = []
    for job in payload.get("jobs") or []:
        if not isinstance(job, dict) or not job.get("id"):
            continue
        location = ""
        if isinstance(job.get("location"), dict):
            location = job["location"].get("name") or ""
        link = f"https://job-boards.greenhouse.io/{slug}/jobs/{job['id']}"
        published = job.get("first_published") or job.get("updated_at")
        absolute = job.get("absolute_url") or ""
        notes = f"board url {absolute}" if absolute and norm_link(absolute) != norm_link(link) else ""
        title = job.get("title") or ""
        rows.append(
            _lead_from_board(
                source="greenhouse",
                employer=job.get("company_name") or company,
                role=title,
                location=location,
                pay=greenhouse_pay(job.get("pay_input_ranges")),
                hours="Intern" if "intern" in title.lower() else "",
                link=link,
                age=age_from_timestamp(published, now),
                workplace="",
                category="",
                notes=notes,
            )
        )
    return rows


def rows_from_lever(payload, company: str, now=None) -> list[dict]:
    rows = []
    for job in payload if isinstance(payload, list) else []:
        if not isinstance(job, dict):
            continue
        categories = job.get("categories") or {}
        location = categories.get("location") or ""
        extras = [str(item) for item in (categories.get("allLocations") or []) if item]
        extra = ", ".join(item for item in extras if item.lower() not in location.lower())
        if extra:
            location = f"{location}; {extra}".strip("; ")
        rows.append(
            _lead_from_board(
                source="lever",
                employer=company,
                role=job.get("text") or "",
                location=location,
                pay="Not shown",
                hours=categories.get("commitment") or "",
                link=job.get("applyUrl") or job.get("hostedUrl") or "",
                age=age_from_timestamp(job.get("createdAt"), now),
                workplace=job.get("workplaceType") or "",
                category=categories.get("team") or categories.get("department") or "",
            )
        )
    return rows


def rows_from_ashby(payload: dict, company: str, now=None) -> list[dict]:
    rows = []
    for job in payload.get("jobs") or []:
        if not isinstance(job, dict) or job.get("isListed") is False:
            continue
        locations = [job.get("location") or ""]
        for extra in job.get("secondaryLocations") or []:
            if isinstance(extra, dict) and extra.get("location"):
                locations.append(extra["location"])
        rows.append(
            _lead_from_board(
                source="ashby",
                employer=company,
                role=job.get("title") or "",
                location="; ".join(item for item in locations if item),
                pay=ashby_pay(job),
                hours=job.get("employmentType") or "",
                link=job.get("applyUrl") or job.get("jobUrl") or "",
                age=age_from_timestamp(job.get("publishedAt"), now),
                workplace=job.get("workplaceType") or "",
                category=job.get("team") or job.get("department") or "",
            )
        )
    return rows


def triage(rows: list[dict], prefs: dict, log_rows: list[dict] | None = None) -> list[dict]:
    """Mark every lead READY, REVIEW, or SKIP. The first matching reason wins."""
    logged = log_rows or []
    max_age = prefs.get("max_age_days")
    intern_only = wants_only_internships(prefs.get("target_roles") or [])
    terms = prefs.get("terms") or []
    decided = []
    for row in rows:
        lead = {key: row.get(key, "") for key in LEAD_COLUMNS}
        lead["decision"], lead["decision_reason"] = _decide(lead, prefs, logged, max_age, intern_only, terms)
        decided.append(lead)
    order = {"READY": 0, "REVIEW": 1, "SKIP": 2}

    def sort_key(item: dict):
        age = item.get("age_days")
        age_key = int(age) if str(age).isdigit() else 10_000
        return (order.get(item["decision"], 9), age_key, item.get("employer", ""), item.get("role", ""))

    decided.sort(key=sort_key)
    return decided


def _decide(lead, prefs, log_rows, max_age, intern_only, terms) -> tuple[str, str]:
    employer = lead.get("employer") or ""
    role = lead.get("role") or ""
    link = lead.get("link") or ""
    for logged in log_rows:
        same_role = norm_role(role) == norm_role(logged.get("role", ""))
        same_link = bool(link) and bool(logged.get("url")) and norm_link(link) == norm_link(logged.get("url", ""))
        if (same_role and same_company(employer, logged.get("company", ""))) or same_link:
            return "SKIP", "already in the application log"
    if (lead.get("status") or "").lower() == "closed":
        return "SKIP", "posting is closed"
    if company_excluded(employer, prefs.get("excluded_companies") or []):
        return "SKIP", "employer is on the do-not-apply list"
    blob = " ".join([employer, role, lead.get("category") or "", lead.get("notes") or ""])
    blocked = category_excluded(blob, prefs.get("excluded_categories") or [])
    if blocked:
        return "SKIP", f"matches excluded category '{blocked}'"
    if lead.get("citizenship_required") == "yes" and prefs.get("skip_citizenship_only", True):
        return "SKIP", "requires citizenship"
    if lead.get("sponsorship") == "none" and prefs.get("needs_sponsorship"):
        return "SKIP", "does not offer sponsorship"
    age_text = str(lead.get("age_days") or "")
    if max_age is not None and age_text.isdigit() and int(age_text) > int(max_age):
        return "SKIP", f"older than {max_age} days"
    hours = lead.get("hours_or_term") or ""
    cycle_text = f"{hours} {role}"
    if not term_ok(cycle_text, terms):
        return "SKIP", "term does not match the profile"
    if intern_only and hours.lower() in {"fulltime", "full-time", "full time"}:
        return "SKIP", "full-time role, profile is looking for internships"
    if not role_matches(role, prefs.get("target_roles") or []):
        return "SKIP", "title does not match target roles"
    place, place_reason = location_decision(lead.get("location") or "", lead.get("workplace") or "", prefs)
    if place == "skip":
        return "SKIP", place_reason
    if not pay_ok(lead.get("pay") or "", prefs.get("pay_min_usd")):
        return "SKIP", "published pay is below pay_min_usd"
    reasons = []
    if place == "review":
        reasons.append(place_reason)
    if lead.get("auto_apply") != "yes":
        reasons.append("auto-apply does not drive this site; open it yourself")
    if "simplify.jobs" in link:
        reasons.append("link is an aggregator; open the employer posting first")
    if not age_text:
        reasons.append("age is unknown")
    if not (prefs.get("target_roles") or []):
        reasons.append("no target roles set, so nothing was ranked")
    if any(names_a_cycle(term) for term in terms) and not names_a_cycle(cycle_text):
        reasons.append("posting does not name a season or year; confirm it before applying")
    if reasons:
        return "REVIEW", "; ".join(reasons)
    return "READY", "matches the profile"
