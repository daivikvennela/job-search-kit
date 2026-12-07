# Lever

Open the `applyUrl` (`https://jobs.lever.co/{slug}/{id}/apply`, or `jobs.eu.lever.co`). The page is server-rendered. The posting API does not include the questions, so the form itself is the list.

Each control's `name` is its id: `name`, `email`, `phone`, `urls[LinkedIn]`, `resume`, `location`. Custom questions sit in `.application-question`. The label text is `.application-label`. Required questions show a mark or a `required` attribute.

- Location is `#location-input`. Type the city, click a row in `.dropdown-results`, and confirm the hidden `selectedLocation` field was set. A typed city that was not clicked does not submit.
- Resume is the file input. Required on most postings. Wait until the filename is visible.
- Radios and checkboxes: click the label whose text matches. Do not click by index.
- EEO selects (`eeo[gender]`, race, veteran, disability): decline or leave unanswered. A disability signature field appears only after a disability answer. Do not open that path.
- `consent[marketing]` stays unchecked. `consent[store]` is sometimes the privacy acknowledgement and may be required. Read the label. Privacy acknowledgement is allowed. Marketing is not.
- The "Apply with LinkedIn" row is on every posting. Do not use it.

There is no public question list, so an unrecognized required field is `NEEDS YOU`.

Success is a thank-you URL or heading. Do not treat the posting page itself as success.
