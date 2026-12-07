# Scheduled application run

Use this only after a dry run has filled a real form correctly. Personal facts stay in `profile/profile.md`. This prompt points at that file. It does not copy it.

The paragraph that authorizes a real submit is commented out. Remove the comment only for a run you intend to send.

---

You are running a job-application pass. Use the job-apply skill and follow every rule in it.

APPLICANT: read `profile/profile.md` and the Confirmed rows of `profile/answer_bank.md`. Resume file: the `resume_pdf` path in the profile JSON.

MODE: dry-run. Fill eligible forms. Do not click Submit.

LIVE, ONLY IF YOU DELETE THIS COMMENT AND THE PROFILE apply_mode IS live:
Live submit is authorized for this run.

FINDING: use `data/shortlist.csv` if it is from today. Otherwise follow the job-search skill, then apply only to READY rows whose posting you have checked against the profile's degree, graduation, location, and work authorization.

DEDUPE: `python3 skills/job-apply/scripts/log_application.py --check` before each form. Exit 3 means skip.

SKIP when the degree or graduation window does not match, the location or term does not match, the employer or category is excluded, the form needs an essay, compensation, a transcript, video, or references, or the posting is closed.

HARD STOPS: no CAPTCHAs, passwords, new accounts, marketing consent, financial or ID numbers, cookie-banner acceptance, or a second click on Submit.

LOG: one row per posting via `skills/job-apply/scripts/log_application.py`.

LIMITS: stop at the profile's `apply_cap` or when no READY rows remain. If the browser cannot connect, log one row and stop. End with submitted, dry-run, skipped, and NEEDS YOU counts.
