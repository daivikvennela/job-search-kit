# Sources

## Company boards

The fetcher calls three public, keyless list endpoints. It does not post an application.

| Profile `ats` | List URL | Link written to the CSV |
|---|---|---|
| `greenhouse` | `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?pay_transparency=true` | `https://job-boards.greenhouse.io/{slug}/jobs/{id}` |
| `lever` | `https://api.lever.co/v0/postings/{slug}?mode=json` | the posting's `applyUrl` |
| `ashby` | `https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true` | the posting's `applyUrl` |

The slug is the path segment on the hosted board, such as `gitlab` in `job-boards.greenhouse.io/gitlab`. Company career sites that embed a board often use a different host. The Greenhouse link in the CSV is the hosted form, and the employer's own URL is kept in `notes` when it differs.

Ashby hides pay when `shouldDisplayCompensationOnJobPostings` is false. Unlisted Ashby jobs are dropped. Greenhouse pay uses `pay_input_ranges` in dollars, not the HTML blurb.

## Curated lists

SimplifyJobs and Pitt CSC publish HTML tables inside the README. Current off-season file, checked December 2026:

`https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/README-Off-Season.md`

Columns are Company, Role, Location, Terms, Application, Age. A five-column table without Terms is still parsed. The apply link is preferred over `simplify.jobs`. Tracking parameters `utm_*` and `ref` are removed. `🛂` means the employer does not offer sponsorship. `🇺🇸` means the posting requires U.S. citizenship. `🔒` means closed. A `↳` row continues the previous company. `🔥` is ignored.

Age labels such as `5h`, `2d`, `1w`, and `1mo` become `age_days`. An age the parser cannot read is left blank and triage marks the row REVIEW.

## Column contract

`source, employer, role, location, pay, hours_or_term, status, link, age_days, remote, workplace, sponsorship, citizenship_required, auto_apply, category, notes`

Triage adds `decision` (`READY`, `REVIEW`, `SKIP`) and `decision_reason`.

`auto_apply=yes` only for `job-boards.greenhouse.io`, `boards.greenhouse.io`, `jobs.lever.co`, `jobs.eu.lever.co`, `jobs.ashbyhq.com`, `apply.workable.com`, and `ats.rippling.com`.
