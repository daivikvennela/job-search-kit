# Job Search Kit

Claude agent skills that run a job search the way a careful automation should: the model follows a skill, Python decides what is eligible, and the browser cannot submit until a person turns that on.

I built this as a portfolio project for agent and automation work. The interesting part is not "ask Claude to apply." It is the split between language and control. Skills tell the agent what to do. Scripts enforce the gates. A live submit needs two independent signals, and a repeat application is impossible because the log is the source of truth.

The same folders load in Claude, Cursor, and any client that reads the [Agent Skills](https://agentskills.io/specification) format. Personal facts stay in two gitignored files. This repository contains no one's real biography.

Not affiliated with Simplify, Greenhouse, Lever, Ashby, Anthropic, or Cursor.

## What to review

| If you want to see | Open |
|---|---|
| How a skill stays short enough to load, and points at detail only when needed | [`skills/job-apply/SKILL.md`](skills/job-apply/SKILL.md) |
| Deterministic triage: READY, REVIEW, SKIP, with a reason on every row | [`kit/sources.py`](kit/sources.py) |
| A required application question the profile does not cover blocks the run | [`kit/questions.py`](kit/questions.py) |
| Profile facts checked before search, tailor, or apply | [`kit/checks.py`](kit/checks.py) |
| Why the browser step is dry-run by default | [`docs/PRODUCTION.md`](docs/PRODUCTION.md) |
| Tests that lock the parsers, the gates, and the skill format | [`tests/`](tests) |

## Design

```mermaid
flowchart LR
  profile[Profile and answer bank] --> preflight[Preflight]
  preflight --> collect[Public board APIs and curated lists]
  collect --> triage[READY / REVIEW / SKIP]
  triage --> tailor[One-page resume]
  triage --> note[Outreach draft]
  triage --> fill[Browser fill]
  fill --> gate{Live mode and an explicit sentence}
  gate -->|no| dry[Log DRY RUN]
  gate -->|yes| once[Submit once, then verify]
```

Three choices are the whole system:

1. **The model does not see the raw internship list.** SimplifyJobs READMEs are about a megabyte of HTML. A parser writes a CSV. The agent reads the shortlist.
2. **Eligibility is code.** Title, location, country, season, citizenship, sponsorship, published pay, exclusions, age, and the application log are decided in Python. Degree rules on a single posting stay with the agent, because the CSV deliberately does not carry job-description HTML.
3. **Submit is a separate authority.** `apply_mode: live` in the profile is not enough. The run must also contain the sentence `Live submit is authorized for this run.` The cap is clamped at 25. The template uses 5. CAPTCHAs, passwords, new accounts, and login-walled systems such as Workday are out of scope.

Company data comes from the public Greenhouse, Lever, and Ashby list endpoints. I checked those payloads, and a live Greenhouse question list, before writing the normalizers. Greenhouse links in the shortlist point at the hosted form, because the board's own URL is often the company's marketing site. Pay is the published range, or `Not shown`.

## Skills

| Skill | What a run does |
|---|---|
| [`job-kit`](skills/job-kit/SKILL.md) | Preflight, then the next step. Search does not fall through into a submit. |
| [`job-search`](skills/job-search/SKILL.md) | Named company boards plus curated lists, triaged to READY and REVIEW. |
| [`resume-tailor`](skills/resume-tailor/SKILL.md) | One-page LaTeX resume. Keywords in the profile can be added. Keywords that are not in the profile cannot. |
| [`outreach-emails`](skills/outreach-emails/SKILL.md) | A 70–110 word note, linted for filler before it is shown. |
| [`job-apply`](skills/job-apply/SKILL.md) | Browser fill on Greenhouse, Lever, Ashby, Workable, and Rippling. One log row per outcome. |

## Install

```bash
git clone https://github.com/daivikvennela/job-search-kit.git
cd job-search-kit
./install.sh
cp profile/profile.template.md profile/profile.md
cp profile/answer_bank.template.md profile/answer_bank.md
```

`install.sh` symlinks each skill into `~/.claude/skills`, `~/.cursor/skills`, and `~/.agents/skills`. This clone also works on its own: `.claude/skills`, `.cursor/skills`, and `.agents/skills` already point at `skills/`.

Confirm answer-bank rows before they are used. Leave work authorization and sponsorship unconfirmed until they are true. Leave `apply_mode` on `dry-run`.

Search and triage need Python 3.9+. Tailoring also needs TeX Live (`pdflatex`) and poppler (`pdfinfo`, `pdftotext`).

## Use it

From the repository root:

1. `python3 skills/job-kit/scripts/preflight.py --for search`
2. Ask for roles. The agent writes `data/shortlist.csv`.
3. Pick a posting and ask for a tailored resume.
4. Ask for a dry run on one READY role. The form gets filled. Submit is not clicked.
5. Set `apply_mode` to `live` only after that dry run looked right, and include `Live submit is authorized for this run.`

Gates, failure modes, and the host-by-host form notes are in [docs/PRODUCTION.md](docs/PRODUCTION.md).

## Safety

- The profile and the answer bank are the only source of facts. Employers, metrics, and visa status are not invented.
- A run stops at `apply_cap`.
- `profile/profile.md`, `profile/answer_bank.md`, `data/`, and `out/` are gitignored.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

GitHub Actions runs the same suite on push.

## License

MIT. Copyright 2026 Daivik Vennela.
