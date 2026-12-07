# Greenhouse

Hosted forms are `https://job-boards.greenhouse.io/{slug}/jobs/{id}` (older links use `boards.greenhouse.io`). The form element is `form#application-form`. Required fields expose `aria-required="true"`. The visible asterisk is not the thing to trust.

Run `preview_greenhouse.py` on the URL first. The public job endpoint returns the question labels. `block` stops you before the browser.

What the page actually renders:

- Text and textarea: use `setNativeValue` from the skill. Do not only type into the DOM.
- Phone: a country combobox plus `input[type=tel]#phone`. Set the country, then the number, then read both back.
- Location: a combobox that suggests as you type. Type the city from the profile, click the suggestion, and confirm the field kept it. Typing alone leaves the hidden latitude and longitude empty, and the form will reject the submit.
- Resume: the file input inside the upload control. Upload `resume_pdf`. Use "Enter manually" only if the file input rejects the PDF, and paste the resume's own text.
- Selects: open the combobox, read the options, click the one whose text matches, read the value back.
- Checkboxes: click the visible label. Leave SMS and marketing unchecked. An applicant privacy notice may be required. That one acknowledgement is allowed. A talent-pool or marketing box is not.
- Education or employment rows appear on some boards after you start. Re-read the form after the resume upload and fill only rows you have facts for.
- EEO questions are optional follow-ups. Decline. On boards that reveal a race question only after a Hispanic/Latino answer, decline and move on. Do not hunt for the hidden question.

Custom required questions that the preview marked `block` include things like employment restrictions. Do not invent the answer.

Success is a confirmation URL or a thank-you heading, with no error banner. The board's `absolute_url` in the lead notes may be the company's own site. Apply on the hosted Greenhouse URL unless that page redirects you to a login.
