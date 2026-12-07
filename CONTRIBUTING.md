# Contributing

Open an issue or a pull request. Keep a skill’s `SKILL.md` under 500 lines and put long host notes in `references/`.

Run `python3 -m unittest discover -s tests -v` before you push. Parser changes need a fixture in `tests/test_kit.py`, not a live download. Network calls do not belong in the test suite.

Do not add your profile, a resume PDF, or an application log to the repo. The templates use placeholders on purpose. Confirmed answers in a template are limited to choices that are safe for every user, such as declining optional demographic questions.

New application hosts need a reference file and a reason they can be filled without an account. Hosts that require a login stay manual.
