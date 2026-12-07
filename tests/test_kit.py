"""Behavior tests for parsing, triage, profile checks, and the small CLIs."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from kit.applylog import append_row, is_duplicate, new_row  # noqa: E402
from kit.checks import check_profile  # noqa: E402
from kit.jscommon import (  # noqa: E402
    age_from_label,
    age_from_timestamp,
    blank_lead,
    greenhouse_pay,
    norm_link,
    usd_amounts,
)
from kit.questions import classify_label  # noqa: E402
from kit.sources import (  # noqa: E402
    parse_simplify,
    rows_from_ashby,
    rows_from_greenhouse,
    rows_from_lever,
    triage,
)
from kit.textcheck import coverage, lint_message  # noqa: E402

NOW = datetime(2026, 12, 7, tzinfo=timezone.utc)


def prefs(**overrides):
    base = {
        "target_roles": ["software engineer intern"],
        "terms": ["Winter 2027"],
        "cities": ["Seattle"],
        "remote": True,
        "anywhere": False,
        "countries": ["United States"],
        "max_age_days": 31,
        "needs_sponsorship": False,
        "skip_citizenship_only": True,
        "excluded_companies": ["Initech"],
        "excluded_categories": ["defense"],
        "excluded_sources": ["linkedin"],
        "target_companies": [],
        "apply_mode": "dry-run",
        "apply_cap": 5,
        "pay_min_usd": None,
        "resume_pdf": "out/resume.pdf",
    }
    base.update(overrides)
    return base


def lead(**overrides):
    row = blank_lead()
    row.update(
        {
            "source": "test",
            "employer": "Northwind",
            "role": "Software Engineer Intern",
            "location": "Remote, United States",
            "pay": "Not shown",
            "hours_or_term": "Winter 2027",
            "status": "Open",
            "link": "https://job-boards.greenhouse.io/northwind/jobs/1",
            "age_days": "2",
            "remote": "yes",
            "workplace": "remote",
            "sponsorship": "unknown",
            "citizenship_required": "no",
            "auto_apply": "yes",
            "category": "Software",
        }
    )
    row.update(overrides)
    return row


def decide(row, **overrides):
    return triage([row], prefs(**overrides), [])[0]


SAMPLE = """
## Software Engineering Internship Roles

<table>
<tr>
<td>🔥 <strong><a href="https://simplify.jobs/c/Northwind">Northwind</a></strong></td>
<td>Software Engineer Intern 🛂</td>
<td>Remote, United States</td>
<td>Winter 2027</td>
<td><a href="https://boards.greenhouse.io/northwind/jobs/1?utm_source=Simplify&amp;ref=Simplify">Apply</a>
<a href="https://simplify.jobs/p/abc?utm_source=GHList">Simplify</a></td>
<td>2d</td>
</tr>
<tr>
<td>↳</td>
<td>Software Engineer Intern 🇺🇸</td>
<td>Seattle, WA</td>
<td>Winter 2027</td>
<td><a href="https://jobs.lever.co/northwind/abc/apply">Apply</a></td>
<td>1w</td>
</tr>
<tr>
<td>Maple Soft</td>
<td>Software Engineer Intern</td>
<td>Guelph, ON, Canada</td>
<td>Winter 2027</td>
<td><a href="https://jobs.example/9">Apply</a></td>
<td>3d</td>
</tr>
<tr>
<td>ClosedCo</td>
<td>Software Engineer Intern 🔒</td>
<td>Seattle, WA</td>
<td>Winter 2027</td>
<td><a href="https://jobs.ashbyhq.com/closed/1/application">Apply</a></td>
<td>0d</td>
</tr>
</table>
"""


class ParseTests(unittest.TestCase):
    def test_simplify_rows(self):
        rows = parse_simplify(SAMPLE, source="off-season")
        self.assertEqual(len(rows), 3)
        first, second, third = rows
        self.assertEqual(first["employer"], "Northwind")
        self.assertEqual(first["role"], "Software Engineer Intern")
        self.assertEqual(first["sponsorship"], "none")
        self.assertEqual(first["link"], "https://boards.greenhouse.io/northwind/jobs/1")
        self.assertEqual(first["auto_apply"], "yes")
        self.assertEqual(first["age_days"], "2")
        self.assertEqual(first["category"], "Software Engineering Internship Roles")
        self.assertEqual(second["employer"], "Northwind")
        self.assertEqual(second["citizenship_required"], "yes")
        self.assertEqual(second["age_days"], "7")
        self.assertEqual(third["location"], "Guelph, ON, Canada")
        self.assertEqual(third["auto_apply"], "no")

    def test_closed_rows_are_optional(self):
        self.assertEqual(len(parse_simplify(SAMPLE, include_closed=True)), 4)

    def test_five_column_row(self):
        text = """
        <tr><td>Acme</td><td>SWE Intern</td><td>SF</td>
        <td><a href="https://jobs.ashbyhq.com/acme/1/application">Apply</a></td>
        <td>5h</td></tr>
        """
        row = parse_simplify(text)[0]
        self.assertEqual(row["hours_or_term"], "")
        self.assertEqual(row["age_days"], "0")
        self.assertEqual(row["auto_apply"], "yes")
        self.assertEqual(row["workplace"], "onsite")

    def test_age_labels(self):
        self.assertEqual(age_from_label("5h"), 0)
        self.assertEqual(age_from_label("3 days"), 3)
        self.assertEqual(age_from_label("2 weeks"), 14)
        self.assertEqual(age_from_label("1mo"), 30)
        self.assertIsNone(age_from_label("yesterday"))

    def test_tracking_params_drop(self):
        self.assertEqual(
            norm_link("https://Jobs.Lever.co/acme/abc/apply?utm_source=Simplify&ref=Simplify&x=1"),
            "https://jobs.lever.co/acme/abc/apply?x=1",
        )


class BoardTests(unittest.TestCase):
    def test_greenhouse_pay_and_hosted_link(self):
        payload = {
            "jobs": [
                {
                    "id": 42,
                    "title": "Backend Engineer",
                    "company_name": "GitLab",
                    "absolute_url": "https://about.gitlab.com/job/?gh_jid=42",
                    "first_published": "2026-12-05T00:00:00Z",
                    "location": {"name": "Remote, United States"},
                    "pay_input_ranges": [
                        {"min_cents": 11520000, "max_cents": 16200000, "currency_type": "USD", "blurb": "<p>ignore</p>"}
                    ],
                }
            ]
        }
        row = rows_from_greenhouse(payload, "GitLab", "gitlab", NOW)[0]
        self.assertEqual(row["link"], "https://job-boards.greenhouse.io/gitlab/jobs/42")
        self.assertEqual(row["pay"], "USD 115200-162000")
        self.assertEqual(row["age_days"], "2")
        self.assertEqual(row["workplace"], "remote")
        self.assertIn("about.gitlab.com", row["notes"])
        self.assertNotIn("ignore", row["pay"])

    def test_lever_apply_url(self):
        payload = [
            {
                "text": "Software Engineer Intern",
                "categories": {"commitment": "Internship", "location": "Seattle", "team": "Students", "allLocations": ["Seattle"]},
                "applyUrl": "https://jobs.lever.co/spotify/abc/apply",
                "createdAt": int(datetime(2026, 12, 6, tzinfo=timezone.utc).timestamp() * 1000),
                "workplaceType": "hybrid",
            }
        ]
        row = rows_from_lever(payload, "Spotify", NOW)[0]
        self.assertEqual(row["link"], "https://jobs.lever.co/spotify/abc/apply")
        self.assertEqual(row["hours_or_term"], "Internship")
        self.assertEqual(row["workplace"], "hybrid")
        self.assertEqual(row["age_days"], "1")

    def test_ashby_skips_unlisted_and_hidden_pay(self):
        payload = {
            "jobs": [
                {"title": "Hidden", "isListed": False, "applyUrl": "https://jobs.ashbyhq.com/x/1/application"},
                {
                    "title": "Product Engineer",
                    "isListed": True,
                    "employmentType": "FullTime",
                    "location": "Seattle",
                    "workplaceType": "OnSite",
                    "applyUrl": "https://jobs.ashbyhq.com/ashby/1/application",
                    "publishedAt": "2026-11-01T00:00:00+00:00",
                    "shouldDisplayCompensationOnJobPostings": False,
                    "compensation": {"compensationTierSummary": "$200K • Equity"},
                },
            ]
        }
        rows = rows_from_ashby(payload, "Ashby", NOW)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["pay"], "Not shown")
        self.assertEqual(rows[0]["workplace"], "onsite")
        self.assertEqual(rows[0]["hours_or_term"], "FullTime")


class TriageTests(unittest.TestCase):
    def test_ready_remote_us_internship(self):
        row = decide(lead())
        self.assertEqual(row["decision"], "READY")

    def test_alias_and_city(self):
        row = decide(lead(role="SWE Intern", location="SF", workplace="onsite", remote="no", hours_or_term="Winter 2027"), cities=["San Francisco"], remote=False)
        self.assertEqual(row["decision"], "READY")

    def test_skips(self):
        cases = [
            (lead(employer="Initech"), "do-not-apply"),
            (lead(citizenship_required="yes"), "citizenship"),
            (lead(sponsorship="none"), "sponsorship", {"needs_sponsorship": True}),
            (lead(age_days="40"), "older than"),
            (lead(hours_or_term="Summer 2027"), "term"),
            (lead(role="Data Analyst Intern"), "title"),
            (lead(location="Guelph, ON, Canada", workplace="onsite", remote="no"), "country"),
            (lead(location="Milpitas, CA", workplace="onsite", remote="no"), "location"),
            (lead(status="Closed"), "closed"),
            (lead(category="defense systems"), "defense"),
            (lead(pay="USD 80000-90000"), "pay", {"pay_min_usd": 100000}),
            (lead(hours_or_term="FullTime", role="Software Engineer"), "full-time"),
        ]
        for item in cases:
            overrides = item[2] if len(item) == 3 else {}
            row = decide(item[0], **overrides)
            self.assertEqual(row["decision"], "SKIP", row)
            self.assertIn(item[1], row["decision_reason"])

    def test_pay_overlap_is_kept(self):
        row = decide(lead(pay="USD 90000-120000"), pay_min_usd=100000)
        self.assertEqual(row["decision"], "READY")

    def test_manual_site_is_review(self):
        row = decide(lead(link="https://company.wd1.myworkdayjobs.com/job/1", auto_apply="no"))
        self.assertEqual(row["decision"], "REVIEW")
        self.assertIn("auto-apply", row["decision_reason"])

    def test_missing_season_is_review(self):
        row = decide(lead(hours_or_term="Intern"))
        self.assertEqual(row["decision"], "REVIEW")
        self.assertIn("season", row["decision_reason"])

    def test_duplicate_company_role_or_url(self):
        logged = [{"company": "Northwind Labs", "role": "Software Engineer Intern", "url": ""}]
        row = triage([lead(employer="Northwind, Inc.")], prefs(), logged)[0]
        self.assertEqual(row["decision"], "SKIP")
        logged = [{"company": "Other", "role": "Other", "url": "https://job-boards.greenhouse.io/northwind/jobs/1?utm_source=x"}]
        row = triage([lead()], prefs(), logged)[0]
        self.assertIn("already", row["decision_reason"])

    def test_usd_parser_ignores_other_currencies(self):
        self.assertEqual(usd_amounts("CAD 90000-120000"), [])
        self.assertEqual(max(usd_amounts("$207K - $285K")), 285000)
        self.assertEqual(greenhouse_pay([{"min_cents": 100, "max_cents": None, "currency_type": "USD"}]), "USD 1")


class QuestionTests(unittest.TestCase):
    def test_live_gitlab_shapes(self):
        self.assertEqual(classify_label("First Name", True), "fill")
        self.assertEqual(classify_label("Resume/CV", True), "fill")
        self.assertEqual(classify_label("Cover Letter", False), "optional")
        self.assertEqual(classify_label("Cover Letter", True), "block")
        self.assertEqual(
            classify_label("Are you subject to any employment agreements and/or post-employment restrictions?", True),
            "block",
        )
        self.assertEqual(classify_label("Gender", False), "decline")
        self.assertEqual(classify_label("Will you now or in the future require sponsorship?", True), "fill")


class ProfileTests(unittest.TestCase):
    def test_template_search_ok_apply_blocked(self):
        template = (ROOT / "profile" / "profile.template.md").read_text(encoding="utf-8")
        errors, _, _ = check_profile(template, None, "search")
        self.assertEqual(errors, [])
        errors, _, _ = check_profile(template, None, "apply")
        self.assertTrue(errors)

    def test_ready_profile_passes_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            resume = folder / "resume.pdf"
            resume.write_bytes(b"%PDF-1.4")
            profile = (ROOT / "tests" / "fixtures" / "profile.md").read_text(encoding="utf-8")
            profile = profile.replace("out/resume.pdf", str(resume))
            answers = (ROOT / "tests" / "fixtures" / "answer_bank.md").read_text(encoding="utf-8")
            errors, warnings, prefs = check_profile(profile, answers, "apply")
            self.assertEqual(errors, [], warnings)
            self.assertEqual(prefs["apply_mode"], "dry-run")

    def test_sponsorship_mismatch(self):
        profile = (ROOT / "tests" / "fixtures" / "profile.md").read_text(encoding="utf-8")
        head, rest = profile.split("```json", 1)
        body, tail = rest.split("```", 1)
        data = json.loads(body)
        data["needs_sponsorship"] = True
        profile = head + "```json\n" + json.dumps(data, indent=2) + "\n```" + tail
        answers = (ROOT / "tests" / "fixtures" / "answer_bank.md").read_text(encoding="utf-8")
        errors, _, _ = check_profile(profile, answers, "apply")
        self.assertTrue(any("needs_sponsorship" in error for error in errors))


class LogAndTextTests(unittest.TestCase):
    def test_log_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applications.csv"
            append_row(path, new_row("Acme", "SWE Intern", "greenhouse", "https://job-boards.greenhouse.io/acme/jobs/1", "DRY RUN", "filled"))
            self.assertTrue(is_duplicate([], "nope", "nope") is False)
            from kit.applylog import load_log

            rows = load_log(path)
            self.assertTrue(is_duplicate(rows, "Acme Inc", "SWE Intern"))
            self.assertTrue(is_duplicate(rows, "Other", "Other", "https://job-boards.greenhouse.io/acme/jobs/1?ref=x"))

    def test_coverage_and_lint(self):
        report = coverage(
            "We need Python and Kubernetes experience for this role.",
            "Languages: Python, Go",
            r"\textbf{Python} services",
        )
        self.assertIn("python", report["covered"])
        self.assertIn("kubernetes", report["do_not_invent"])
        self.assertNotIn("kubernetes", report["add_from_profile"])
        words = " ".join(["built"] * 80)
        flags = lint_message(f"Subject: Intern role\n\nHi Ada,\n\n{words}\n\nThanks,\nRiver\n")
        self.assertEqual(flags, [])
        flagged = lint_message("Subject: Hi\n\nI am passionate about synergy and [Name].\n\nThanks,\nRiver\n")
        self.assertTrue(any(flag.startswith("BANNED") for flag in flagged))
        self.assertTrue(any(flag.startswith("PLACEHOLDER") for flag in flagged))
        self.assertTrue(any(flag.startswith("LENGTH") for flag in flagged))

    def test_validate_cli(self):
        script = ROOT / "skills" / "job-kit" / "scripts" / "validate_profile.py"
        result = subprocess.run(
            [sys.executable, str(script), str(ROOT / "profile" / "profile.template.md"), "--for", "search"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run(
            [sys.executable, str(script), str(ROOT / "profile" / "profile.template.md"), "--for", "apply"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
