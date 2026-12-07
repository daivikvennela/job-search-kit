# Layout

One page, US Letter, Latin Modern, about 9.5–10pt. Side margins 0.45in. Top and bottom 0.35in. Contact details sit in the body, not in a header, so a parser still sees them.

The template defines `\bul{...}` as `\item {\parfillskip=\BFILL ...\par}`. `fit_page.py` sets `\BFILL` to `0pt`, which justifies the last line of each bullet. Run `check_bullets.py` first, with a stretchable `\BFILL`, and get every bullet to at least 0.90 of the line. The forced justification should be nearly invisible.

`fit_page.py` searches line spread, item spacing, and section spacing and keeps the one-page result whose text ends closest to the bottom margin. It compiles in a temp directory. The only file it leaves behind is the PDF you named.

Skills lines should not leave one or two words alone on a second line. Cut the least relevant item instead.

`\pdfgentounicode=1` is already on, so the PDF carries real characters rather than custom glyph names. After a successful fit, `pdftotext` must contain the legal name. If it does not, the file is not done.

Headings stay the template's words: Summary, Education, Experience, Projects, Technical Skills, Honors & Certifications. Do not replace the body with a table, a text box, an icon, or a multi-column layout.

File name: `out/Firstname_Lastname_Role.pdf`.
