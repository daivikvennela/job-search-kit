"""Classify Greenhouse application questions before a browser session.

Recognized contact fields can be filled from the profile. Voluntary demographic
questions are declined. A required question this list does not recognize blocks
the apply, so a custom essay or a pay box is never guessed.
"""

from __future__ import annotations

import re

FILL = [
    r"first name",
    r"last name",
    r"\bemail\b",
    r"\bphone\b",
    r"resume",
    r"\bcv\b",
    r"linkedin",
    r"github",
    r"website",
    r"portfolio",
    r"location",
    r"\bcountry\b",
    r"\bcity\b",
    r"authoriz",
    r"sponsor",
    r"\bvisa\b",
    r"hear about",
    r"start date",
    r"graduat",
    r"\bschool\b",
    r"university",
    r"\bdegree\b",
    r"\bmajor\b",
    r"\bgpa\b",
    r"preferred name",
    r"pronouns",
]

BLOCK = [
    r"salary",
    r"compensation",
    r"pay expectation",
    r"expected pay",
    r"\bessay\b",
    r"why (do you|us|are you)",
    r"cover letter",
    r"transcript",
    r"\bvideo\b",
    r"reference",
]

DECLINE = [
    r"\bgender\b",
    r"\brace\b",
    r"ethnic",
    r"veteran",
    r"disabilit",
    r"demographic",
    r"\bsms\b",
    r"text message",
    r"hispanic",
    r"self-identify",
    r"self identify",
]

CONSENT_OK = [
    r"privacy",
    r"\bgdpr\b",
    r"data processing",
    r"applicant notice",
]


def _matches(label: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, label, re.I) for pattern in patterns)


def classify_label(label: str, required: bool) -> str:
    """Return fill, decline, optional, or block."""
    if _matches(label, DECLINE):
        return "decline"
    if required and _matches(label, BLOCK):
        return "block"
    if _matches(label, CONSENT_OK):
        return "fill" if required else "optional"
    if _matches(label, FILL):
        return "fill" if required else "optional"
    if required:
        return "block"
    return "optional"


def classify_greenhouse_job(payload: dict) -> list[dict]:
    rows = []
    for question in payload.get("questions") or []:
        if not isinstance(question, dict):
            continue
        label = question.get("label") or ""
        required = bool(question.get("required"))
        fields = question.get("fields") or []
        types = sorted(
            {field.get("type") for field in fields if isinstance(field, dict) and field.get("type")}
        )
        rows.append(
            {
                "label": label,
                "required": required,
                "kind": classify_label(label, required),
                "types": types,
            }
        )
    return rows


def has_block(rows: list[dict]) -> bool:
    return any(row["kind"] == "block" for row in rows)
