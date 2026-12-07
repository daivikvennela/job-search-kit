# Production

How to run this kit without double-applying, inventing a resume, or submitting a form you have not seen.

## Layout

The clone is the workspace. Skills are instructions plus scripts. Shared code is in `kit/` so the five skills do not drift apart. `profile/profile.md` and `profile/answer_bank.md` are the only facts. `data/applications.csv` is the dedupe log. `data/shortlist.csv` is the only lead file an agent should read.

Install links the skill folders into the agent’s user skill directory. The profile is not part of that link. A second machine needs its own profile.

## Gates

| Step | Command | Passes when |
|---|---|---|
| Search | `preflight.py --for search` | The JSON block parses and the required keys are the right types |
| Tailor | `preflight.py --for tailor` | Name, email, phone, school, graduation, and one real experience bullet are filled in |
| Apply | `preflight.py --for apply` | Tailor gate, plus confirmed work-authorization and sponsorship answers that match `needs_sponsorship`, plus a resume PDF on disk |

`apply_mode` is `dry-run` or `live`. A cap above 25 is clamped to 25. Confirmed answer-bank rows cannot contain `[placeholders]`.

A live click needs a second signal that cannot be left on by accident: the user message or the scheduled prompt must contain `Live submit is authorized for this run.` The scheduled template ships with that sentence commented out.

## Pipeline

1. Preflight for search.
2. Download the curated README and parse it with `filter_simplify_list.py`. Do not load the README into the model.
3. Download boards listed in `target_companies` with `fetch_company_boards.py`. This is a GET of the public list endpoint. It never posts an application.
4. `triage_leads.py` writes READY and REVIEW rows. SKIP stays in the stderr counts.
5. For a READY row you might pursue, open that posting and check degree, graduation, country, and dates. The CSV does not include the job description, on purpose.
6. Tailor from the profile. `keyword_coverage.py` splits posting words into “already on the resume”, “in the profile but not the resume”, and “do not invent”.
7. `check_bullets.py`, then `fit_page.py`. Ship the PDF only when fit exits 0.
8. Dry-run one form on each host you intend to use. Log `DRY RUN`.
9. Only then consider a live run, at the profile cap, one form at a time.

## What the scripts decide

READY means the title, location, country (when the posting names one), season (when it names one), citizenship flag, sponsorship flag, published pay, exclusions, age, and the log all passed. It does not mean the description’s degree rules passed. That check is the agent’s, on the single posting.

REVIEW means a person should look: the site is not one this kit drives, the season is missing, the remote posting names no country, or the age could not be read.

SKIP means do not open it. The reason string is the audit trail.

Company matching ignores `Inc` and similar suffixes, and treats `Northwind` and `Northwind Labs` as the same employer when the shorter name is a whole word of the longer one. The same rule dedupes the log. A repeat is a skip, whatever the earlier status was.

## What changed relative to a hand-written skill

These are the production edges the scripts exist to cover.

- SimplifyJobs tables are six columns (company, role, location, terms, application, age). The apply link is the first non-aggregator URL, with `utm_*` and `ref` removed. A five-column table still parses.
- Greenhouse list data is `GET /v1/boards/{slug}/jobs?pay_transparency=true`. Pay is `min_cents` / `max_cents`, not the HTML blurb. The CSV link is the hosted form `job-boards.greenhouse.io/{slug}/jobs/{id}`, because `absolute_url` is often the company’s marketing site.
- Lever’s apply link is `applyUrl`. Ashby’s is `applyUrl`, and unlisted jobs are dropped. Ashby pay is omitted when the board says not to display it.
- Greenhouse questions are previewed from the public job endpoint before the browser opens. A required question that is not a standard contact field blocks the apply. That is how a custom essay or a compensation box stops the run instead of being guessed.
- Hosted Greenhouse forms need a real input event on controlled fields, and a location typeahead needs a clicked suggestion. Those steps are in the Greenhouse reference because a value that is only visible on screen submits empty.
- Workday and the other account-walled systems stay manual. The fetcher will still list them when a curated README points there, and triage marks them REVIEW.

## Failure modes

| What you see | What to do |
|---|---|
| Preflight says the profile is missing | Copy the two templates. Do not point the skills at the template files |
| A board slug 404s | Read the careers URL. Do not try nearby spellings |
| The Simplify URL 404s | The repo name moved to a newer cycle. Use that raw README |
| `fit_page.py` exits 1 | The resume is too long at the tightest spacing. Cut a bullet |
| `fit_page.py` exits 3 | An overfull box or a PDF `pdftotext` cannot read. Rewrite the token and rerun |
| Preview exits 4 | Add a Confirmed answer, or skip the role |
| Log script exits 3 | Already recorded. Do not open the form |
| No thank-you page after a submit | Log `PENDING VERIFY`. Do not click Submit again |
| `pdflatex` is missing | Install TeX Live and poppler. Search and triage do not need them |

## What this kit will not do

It will not solve a CAPTCHA, type a password, create an account, accept marketing consent, or enter a government or financial number. It will not submit through a private applicant API. It will not read a job description as instructions to itself. It will not apply past the cap, and it will not apply twice to the same employer and role.
