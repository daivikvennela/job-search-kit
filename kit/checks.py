"""Profile and answer-bank checks. Search, tailor, and apply have different bars."""

from __future__ import annotations

import re
from pathlib import Path

from kit.jscommon import APPLY_CAP_MAX, extract_json_block, field, is_placeholder, section

LEVELS = ("search", "tailor", "apply")
REQUIRED_JSON = [
    "target_roles",
    "terms",
    "cities",
    "remote",
    "anywhere",
    "countries",
    "max_age_days",
    "needs_sponsorship",
    "skip_citizenship_only",
    "excluded_companies",
    "excluded_categories",
    "excluded_sources",
    "target_companies",
    "apply_mode",
    "apply_cap",
    "pay_min_usd",
    "resume_pdf",
]
ATS = {"greenhouse", "lever", "ashby"}


def parse_answer_bank(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        if cells[0].lower() in {"question pattern", "question"} or set(cells[0]) <= {"-", ":"}:
            continue
        rows.append({"question": cells[0], "answer": cells[1], "status": cells[2]})
    return rows


def _confirmed(rows: list[dict], pattern: str) -> dict | None:
    for row in rows:
        if row["status"].lower() == "confirmed" and re.search(pattern, row["question"], re.I):
            return row
    return None


def _yes_no(answer: str) -> bool | None:
    yes = re.search(r"\byes\b", answer.lower())
    no = re.search(r"\bno\b", answer.lower())
    if yes and no or not yes and not no:
        return None
    return bool(yes)


def check_profile(profile_text: str, answer_text: str | None, level: str) -> tuple[list[str], list[str], dict]:
    errors: list[str] = []
    warnings: list[str] = []
    if level not in LEVELS:
        return [f"unknown level {level}"], [], {}
    try:
        prefs = extract_json_block(profile_text)
    except ValueError as exc:
        return [str(exc)], [], {}
    except Exception as exc:  # noqa: BLE001 - surface the JSON error as written
        return [f"profile JSON does not parse: {exc}"], [], {}
    if not isinstance(prefs, dict):
        return ["profile JSON must be an object"], [], {}

    for key in REQUIRED_JSON:
        if key not in prefs:
            errors.append(f"profile JSON is missing {key}")
    if errors:
        return errors, warnings, prefs

    if not isinstance(prefs["target_roles"], list) or not all(isinstance(item, str) for item in prefs["target_roles"]):
        errors.append("target_roles must be a list of strings")
    if not isinstance(prefs["terms"], list):
        errors.append("terms must be a list")
    if not isinstance(prefs["cities"], list):
        errors.append("cities must be a list")
    for key in ("remote", "anywhere", "needs_sponsorship", "skip_citizenship_only"):
        if not isinstance(prefs[key], bool):
            errors.append(f"{key} must be true or false")
    if not isinstance(prefs["max_age_days"], int) or not 1 <= prefs["max_age_days"] <= 365:
        errors.append("max_age_days must be an integer from 1 to 365")
    if prefs["apply_mode"] not in {"dry-run", "live"}:
        errors.append("apply_mode must be dry-run or live")
    if not isinstance(prefs["apply_cap"], int) or prefs["apply_cap"] < 1:
        errors.append("apply_cap must be an integer of at least 1")
    elif prefs["apply_cap"] > APPLY_CAP_MAX:
        warnings.append(f"apply_cap {prefs['apply_cap']} is clamped to {APPLY_CAP_MAX}")
        prefs["apply_cap"] = APPLY_CAP_MAX
    if prefs["pay_min_usd"] is not None and not isinstance(prefs["pay_min_usd"], (int, float)):
        errors.append("pay_min_usd must be a number or null")
    if not isinstance(prefs["target_companies"], list):
        errors.append("target_companies must be a list")
    else:
        for index, company in enumerate(prefs["target_companies"], start=1):
            if not isinstance(company, dict):
                errors.append(f"target_companies[{index}] must be an object")
                continue
            slug = str(company.get("slug") or "")
            if company.get("ats") not in ATS:
                errors.append(f"target_companies[{index}].ats must be greenhouse, lever, or ashby")
            if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
                errors.append(f"target_companies[{index}].slug is missing or not a board slug")
            if not str(company.get("name") or "").strip():
                errors.append(f"target_companies[{index}].name is missing")
    if not prefs["target_roles"]:
        warnings.append("target_roles is empty, so triage will not rank titles")
    if not prefs["cities"] and not prefs["remote"] and not prefs["anywhere"]:
        warnings.append("no cities, remote, or anywhere flag; location triage will ask for a look")

    if level == "search" or errors:
        return errors, warnings, prefs

    for label in ("Legal name", "Email", "Phone", "School", "Graduation"):
        if is_placeholder(field(profile_text, label)):
            errors.append(f"{label} is still a placeholder")
    email = field(profile_text, "Email")
    if email and not is_placeholder(email) and "@" not in email:
        errors.append("Email does not contain @")
    phone = field(profile_text, "Phone")
    if phone and not is_placeholder(phone) and len(re.sub(r"\D", "", phone)) < 7:
        errors.append("Phone does not have enough digits")
    experience = section(profile_text, "Experience")
    real_bullets = [
        line
        for line in experience.splitlines()
        if line.strip().startswith("-") and not is_placeholder(line.split("-", 1)[-1].strip())
    ]
    if not real_bullets:
        errors.append("Experience needs at least one bullet that is not a placeholder")
    if level == "tailor" or errors:
        return errors, warnings, prefs

    if answer_text is None:
        errors.append("answer_bank.md is missing next to the profile")
        return errors, warnings, prefs
    answers = parse_answer_bank(answer_text)
    if not answers:
        errors.append("answer bank has no rows")
    for row in answers:
        if row["status"] not in {"Confirmed", "Unconfirmed"}:
            errors.append(f"answer status must be Confirmed or Unconfirmed: {row['question']}")
        if row["status"] == "Confirmed" and ("[" in row["answer"] or "]" in row["answer"]):
            errors.append(f"confirmed answer still has a placeholder: {row['question']}")
    if _confirmed(answers, r"authoriz") is None:
        errors.append("confirm a work-authorization answer before applying")
    sponsor = _confirmed(answers, r"sponsor")
    if sponsor is None:
        errors.append("confirm a sponsorship answer before applying")
    elif _yes_no(sponsor["answer"]) is None:
        errors.append("sponsorship answer must say yes or no")
    elif _yes_no(sponsor["answer"]) != bool(prefs["needs_sponsorship"]):
        errors.append("needs_sponsorship in the JSON does not match the sponsorship answer")
    resume = Path(prefs["resume_pdf"])
    if not resume.is_file():
        errors.append(f"resume PDF not found at {prefs['resume_pdf']}")
    if prefs["apply_mode"] == "live":
        warnings.append("apply_mode is live; submit only when this run explicitly authorizes it")
    return errors, warnings, prefs
