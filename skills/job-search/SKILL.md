---
name: job-search
description: Find recent jobs and internships from Greenhouse, Lever, and Ashby boards the user named and from curated GitHub lists, then triage them into READY and REVIEW rows. Use when the user asks to find, list, refresh, or research roles, internships, new-grad jobs, or postings.
license: MIT
compatibility: Requires Python 3.9+ and network access to public job-board APIs. Run commands from the repository root.
metadata:
  author: Daivik Vennela
  version: "1.0.0"
---

# Job search

Read `profile/profile.md`. Run `python3 skills/job-kit/scripts/preflight.py --for search` first. Ask once if `target_roles`, `terms`, or location fields are empty. In an unattended run, state the assumption and continue.

Do not read a SimplifyJobs README into the chat. Those files are about a megabyte. The scripts reduce them.

## Collect

```bash
mkdir -p data
curl -fsSL -o data/offseason.md \
  https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/README-Off-Season.md
python3 skills/job-search/scripts/filter_simplify_list.py data/offseason.md \
  --source simplify-off-season --output data/list.csv
python3 skills/job-search/scripts/fetch_company_boards.py \
  --profile profile/profile.md --output data/boards.csv
python3 skills/job-search/scripts/triage_leads.py \
  --profile profile/profile.md \
  --leads data/list.csv --leads data/boards.csv \
  --log data/applications.csv \
  --output data/shortlist.csv
```

If the Simplify URL 404s, the list has moved to a newer `Summer20xx-Internships` repository. Use that raw README and keep going. Summer roles are in `README.md` in the same repository. Company boards come only from `target_companies`. A 404 on a slug means the slug is wrong. Do not guess a second slug.

`fetch_company_boards.py` only downloads public posting lists. It does not submit applications.

## How a row earns READY

Triage already applied the profile JSON: title, season when the posting names one, city and remote, country when the location names one, citizenship flag, sponsorship flag, pay floor, excluded employers and categories, age, and the application log.

READY is not yet eligible. Before you recommend a READY row, open that one posting and compare it with the prose profile:

- degree, major, and graduation window
- work authorization and the country in `countries`
- term dates against the user's calendar
- full-time, internship, or co-op

If any of those conflict, say so and do not tailor or apply. A posting that does not name a season is REVIEW, because a board API often omits "Summer 2027" even when the page has it.

## Read the result

`data/shortlist.csv` has READY and REVIEW only. SKIP counts are on stderr. In chat, give the top READY rows with the link, the pay if it is not `Not shown`, and the one fact the user should confirm. Then list REVIEW rows that are a near fit, with the reason column. Do not paste the whole file.

REVIEW `auto-apply does not drive this site` means the user can open the link. Workday, iCIMS, Taleo, LinkedIn, and Indeed are in that bucket on purpose.

Pay is copied from the board when the employer published it. `Not shown` means the board did not publish a number. Do not estimate pay.

## Sources

Board slugs, list URLs, and what the columns mean are in [sources.md](references/sources.md).
