"""Skill folders match the Agent Skills spec closely enough to load."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---", text, re.S)
    if not match:
        raise AssertionError("missing frontmatter")
    fields = {}
    for line in match.group(1).splitlines():
        if not line or line.startswith(" ") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip().strip('"')
    return fields


class SpecTests(unittest.TestCase):
    def test_each_skill(self):
        found = list(SKILLS.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(found), 5)
        for path in found:
            text = path.read_text(encoding="utf-8")
            fields = frontmatter(text)
            name = fields["name"]
            self.assertEqual(name, path.parent.name)
            self.assertLessEqual(len(name), 64)
            self.assertRegex(name, r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
            description = fields["description"]
            self.assertGreater(len(description), 20)
            self.assertLessEqual(len(description), 1024)
            self.assertNotRegex(description, r"\bI can\b|\bYou can\b")
            self.assertLess(len(text.splitlines()), 500)
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
                if link.startswith("http"):
                    continue
                self.assertTrue((path.parent / link).exists(), link)

    def test_example_outreach_lints_clean(self):
        import sys

        sys.path.insert(0, str(ROOT))
        from kit.textcheck import lint_message

        text = (SKILLS / "outreach-emails" / "references" / "examples.md").read_text(encoding="utf-8")
        good = text.split("## Send this shape", 1)[1].split("## Do not", 1)[0]
        self.assertEqual(lint_message(good), [])


if __name__ == "__main__":
    unittest.main()
