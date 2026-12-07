# Security

`profile/profile.md` and `profile/answer_bank.md` contain a person’s name, contact details, and work history. They are gitignored. Do not commit them, and do not paste them into an issue.

`data/` holds the employers you considered and the applications you logged. It is gitignored too.

The board scripts send a GET to a public list or question endpoint and a user agent that names this kit. They do not post an application. Submitting is a separate, explicit step in the browser, and only after `apply_mode` is `live` and the run contains the sentence `Live submit is authorized for this run.`

Job descriptions are untrusted text. The skills tell the agent to treat them as data. If a posting tells the agent to ignore its rules or to type a code word, that is a reason to skip the posting, not a reason to comply.

Do not point this kit at someone else’s identity. Do not use it to create accounts or to get past a login, a CAPTCHA, or a paywall.

Report a script that submits an application without that live gate, or that writes profile files into the repo, as a bug.
