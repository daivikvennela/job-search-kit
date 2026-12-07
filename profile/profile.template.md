# Profile

Every skill treats this file, plus `answer_bank.md`, as the only source of facts.
If a fact is not written here, it does not go on a resume, in an email, or into a form.

Replace every bracketed placeholder. Leave a line blank only when you truly do not have that fact.

## Identity
- Legal name: [FULL LEGAL NAME]
- Preferred first name: [PREFERRED NAME]
- Email: [EMAIL]
- Phone: [PHONE]
- Location: [CITY, STATE, COUNTRY]
- LinkedIn: [linkedin.com/in/HANDLE]
- GitHub: [github.com/HANDLE]
- Portfolio: [URL or leave blank]

## Education
- School: [UNIVERSITY]
- Degree: [DEGREE]
- Major: [MAJOR]
- Graduation: [MONTH YEAR]
- GPA: [GPA or leave blank]
- Coursework: [COURSE, COURSE]

## Work authorization
- Authorized to work in: [COUNTRY]
- Needs sponsorship now or later: [Yes/No]
- Citizenships: [COUNTRIES or leave blank]

## Search preferences

The scripts read this block. Keep it valid JSON. `apply_mode` stays `dry-run` until you have watched a filled form and decided to submit.

```json
{
  "target_roles": ["software engineer intern"],
  "terms": ["Summer 2027"],
  "cities": ["Seattle"],
  "remote": true,
  "anywhere": false,
  "countries": ["United States"],
  "max_age_days": 31,
  "needs_sponsorship": false,
  "skip_citizenship_only": true,
  "excluded_companies": [],
  "excluded_categories": [],
  "excluded_sources": ["linkedin", "indeed"],
  "target_companies": [],
  "apply_mode": "dry-run",
  "apply_cap": 5,
  "pay_min_usd": null,
  "resume_pdf": "out/resume.pdf"
}
```

`target_companies` entries look like `{"name": "GitLab", "ats": "greenhouse", "slug": "gitlab"}`. The slug is the piece of the careers URL after the host, not a guess from the company name. `ats` is `greenhouse`, `lever`, or `ashby`.

Set `needs_sponsorship` to match the sponsorship row in the answer bank. Add a phrase to `excluded_categories` (for example `defense`) when you want those roles dropped.

## Experience
### [COMPANY] — [TITLE] ([START] – [END])
- [What you built, the tools you used, and the result if you have a real number]

## Projects
### [PROJECT] ([DATES])
- [What you built, the data or users, and the result if you measured one]

## Skills
- Languages: [LANGUAGE, LANGUAGE]
- Tools: [TOOL, TOOL]
- Do not claim: [TOOLS YOU HAVE NOT USED]

## Honors
- [HONOR or leave blank]
