"""Keyword coverage and outreach lint. Both compare text; neither invents facts."""

from __future__ import annotations

import re

STOP = {
    "the", "and", "for", "with", "you", "your", "our", "are", "was", "were", "will",
    "this", "that", "from", "have", "has", "had", "not", "but", "can", "all", "any",
    "about", "into", "over", "than", "then", "them", "they", "their", "what", "when",
    "where", "which", "who", "how", "why", "job", "role", "team", "work", "working",
    "including", "using", "use", "used", "such", "other", "across", "within", "per",
    "year", "years", "ability", "strong", "experience", "preferred", "required",
    "requirements", "qualifications", "responsibilities", "looking", "apply",
    "application", "company", "position", "opportunity", "we", "a", "an", "of", "to",
    "in", "on", "or", "as", "at", "by", "be", "is", "it", "if",
}

BANNED = [
    "passionate about",
    "i am thrilled",
    "thrilled to",
    "excited to",
    "leverage",
    "synergy",
    "team player",
    "results-driven",
    "world-class",
    "great fit",
    "dynamic team",
    "hard worker",
    "please find attached",
    "i am writing to",
]


def tokens(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z0-9.+#-]{1,}", text.lower())
    return [word for word in words if word not in STOP and len(word) > 2]


def latex_to_text(source: str) -> str:
    text = re.sub(r"(?m)%.*$", "", source)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", text)
    return text.replace("{", " ").replace("}", " ")


def coverage(posting: str, profile: str, resume: str) -> dict[str, list[str]]:
    counts: dict[str, int] = {}
    for word in tokens(posting):
        counts[word] = counts.get(word, 0) + 1
    ranked = [word for word, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
    profile_words = set(tokens(profile))
    resume_words = set(tokens(latex_to_text(resume)))
    covered, add, missing = [], [], []
    for word in ranked:
        if word in resume_words:
            covered.append(word)
        elif word in profile_words:
            add.append(word)
        else:
            missing.append(word)
    return {
        "covered": covered[:40],
        "add_from_profile": add[:40],
        "do_not_invent": missing[:40],
    }


def lint_message(text: str) -> list[str]:
    flags = []
    if re.search(r"\[[^\]]+\]", text) or re.search(r"\b(TODO|TBD|lorem)\b", text, re.I):
        flags.append("PLACEHOLDER: replace bracketed or unfinished text")
    lowered = text.lower()
    for phrase in BANNED:
        if phrase in lowered:
            flags.append(f"BANNED: '{phrase}'")
    lines = text.splitlines()
    body_lines = []
    seen_subject = False
    for line in lines:
        if line.lower().startswith("subject:"):
            seen_subject = True
            continue
        if seen_subject and line.strip().lower() in {"thanks,", "thank you,"}:
            break
        if seen_subject:
            body_lines.append(line)
    body = "\n".join(body_lines) if seen_subject else text
    count = len(body.split())
    if not 70 <= count <= 110:
        flags.append(f"LENGTH: body is {count} words; keep it between 70 and 110")
    if not seen_subject:
        flags.append("SUBJECT: add a Subject line")
    return flags
