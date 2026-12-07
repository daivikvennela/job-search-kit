# Ashby

Open the `applyUrl`, which ends in `/application` on `jobs.ashbyhq.com`. There is no public questions endpoint. Read the rendered fields.

Field patterns seen on hosted Ashby forms:

- `String`, `Email`, `Phone`, `Url`: a normal input. Use `setNativeValue` when the field is controlled and a plain value does not stick.
- `LongText`: textarea. A required long answer that is not in the answer bank is `NEEDS YOU`.
- `File`: a hidden file input inside the drop zone. Upload `resume_pdf` and wait until the filename shows.
- `Location`: a combobox. Click a suggestion. Confirm the value remains.
- `Boolean`: two buttons, Yes and No. Click the text that matches the Confirmed answer.
- `ValueSelect`: radios when the list is short, a combobox when it is long. Choose by option text.
- `MultiValueSelect`: checkboxes. Leave EEO-style groups declined.

Skip the posting when `isListed` was false. The fetcher already drops those.

Success copy is along the lines of "Application submitted". An unchanged form with a validation message is not success.
