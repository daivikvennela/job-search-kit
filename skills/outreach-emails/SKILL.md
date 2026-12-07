---
name: outreach-emails
description: Draft a short cold email and one follow-up chat nudge from profile facts only, then lint the draft for length and filler. Use when the user wants outreach, a cold email, a recruiter note, or a shorter message.
license: MIT
compatibility: Requires Python 3.9+. Run commands from the repository root.
metadata:
  author: Daivik Vennela
  version: "1.0.0"
---

# Outreach

Facts come from `profile/profile.md`. Never mention a referral, another application, or a fact the user asked you to keep out. If the profile does not support a sentence, delete the sentence.

Flag a location or eligibility mismatch before you draft. If the role asks for more years than the profile shows, ask how they could grow into the work. Do not claim they are ready.

## Shape

70 to 110 words in the body, not counting the subject line.

```
Subject: [Role] role

Hi [First name],

I'm [Preferred name], a [status from the profile] at [School or current team].
[One or two sentences of work the profile actually describes, in the reader's words.]
[One sentence tying that work to this team's product.]

Would you have 5 minutes to talk about the [role]?

Thanks,
[Preferred name]
```

One idea per sentence. Verify any duration against the start date in the profile before you write "the past six months".

Save the draft and lint it. Exit 0 is required before you show it as finished. If the linter complains, revise and run it again.

```bash
python3 skills/outreach-emails/scripts/lint_message.py data/outreach.md
```

## Who gets the note

Send the email first when you do not know the person. Tuesday through Thursday morning is the useful window. If there is no reply after two or three business days, one chat nudge and then stop:

```
Hi [First name], I sent a short note about the [role] opening. No rush. I would value 5 minutes when you have them.
```

A warm introduction, when the user actually has one, replaces the cold email. Do not invent the introducer. Someone who already works with the user can get the chat version first.

## After a correction

If the user corrects a name, a date, or a title, update every draft in the set and show the full set again.

A worked example and a weak one are in [examples.md](references/examples.md).
