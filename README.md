# Job search kit

Open-source agent skills for a careful job search. They find postings, tailor a one-page resume, draft a short note, and fill applications. Submitting is off until you turn it on.

The skills follow the [Agent Skills](https://agentskills.io/specification) layout, so the same folders load in Claude, Cursor, and other clients that read `SKILL.md`. Your facts stay in two gitignored files. Nothing in the skills is a biography of a real person.

This project is not affiliated with Simplify, Greenhouse, Lever, Ashby, Anthropic, or Cursor.

## Install

```bash
git clone https://github.com/daivikvennela/job-search-kit.git
cd job-search-kit
./install.sh
cp profile/profile.template.md profile/profile.md
cp profile/answer_bank.template.md profile/answer_bank.md
```

`install.sh` symlinks each skill into `~/.claude/skills`, `~/.cursor/skills`, and `~/.agents/skills`. Opening this clone also works without that step: `.claude/skills`, `.cursor/skills`, and `.agents/skills` already point at `skills/`.

Fill in the profile and confirm the answer-bank rows you want used. Leave work authorization and sponsorship unconfirmed until you mean them. `apply_mode` stays `dry-run`.

Tailoring needs TeX Live (`pdflatex`) and poppler (`pdfinfo`, `pdftotext`). Search and triage need Python 3.9+.

## Use it

From the repository root, with an agent that can see the skills:

1. `python3 skills/job-kit/scripts/preflight.py --for search`
2. Ask for roles. The agent runs the job-search skill and writes `data/shortlist.csv`.
3. Pick a posting and ask for a tailored resume.
4. Ask for a dry run on one READY role. The agent fills the form and does not click Submit.
5. Change `apply_mode` to `live` only after that dry run looked right, and say `Live submit is authorized for this run.`

The operating rules, caps, and failure modes are in [docs/PRODUCTION.md](docs/PRODUCTION.md).

## Skills

| Skill | What it does |
|---|---|
| `job-kit` | Preflight and which step comes next |
| `job-search` | Public Greenhouse, Lever, and Ashby boards, plus curated lists, triaged to READY / REVIEW / SKIP |
| `resume-tailor` | One-page LaTeX resume, keyword check, bullet fill, page fit |
| `outreach-emails` | A 70–110 word note and a lint |
| `job-apply` | Browser fill on the hosted forms, dry-run by default, one log row per outcome |

## Safety

- The profile and the answer bank are the only source of facts. The skills do not invent employers, metrics, or visa status.
- Live submit needs both `apply_mode: live` and the sentence `Live submit is authorized for this run.`
- A run stops at `apply_cap` and never goes past 25.
- The agent does not solve CAPTCHAs, type passwords, create accounts, or drive Workday, iCIMS, Taleo, LinkedIn Easy Apply, or Indeed.
- `profile/profile.md`, `profile/answer_bank.md`, `data/`, and `out/` are gitignored. Do not force-add them.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

MIT. Copyright 2026 Daivik Vennela.
