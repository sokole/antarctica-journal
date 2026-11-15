# "Ask a Scientist" Google Form: setup

Create this at https://forms.google.com using your personal Google account (about 10 minutes).

## Form title and description
**Title:** Ask a Scientist in Antarctica!

**Description:**
> Send questions to Dr. Eric Sokol while he does science fieldwork in Antarctica (Dec 2026 – Jan 2027). Teachers or parents, please fill this in for your students.
> **Please use first names only, or no names at all.** Answers appear as "Mailbag" posts on the journal site. Internet in Antarctica is limited, so replies may take a week or more.

## Questions
| # | Question | Type | Required |
|---|----------|------|----------|
| 1 | Who is sending this? | Multiple choice: *Teacher (for a class)* / *Parent or family* / *Other* | Yes |
| 2 | Class nickname or teacher name (e.g. "Ms. R's class") | Short answer | No |
| 3 | Grade | Dropdown: K, 1, 2, 3, 4, 5, Other | No |
| 4 | Your question(s) — one per line is great! | Paragraph | Yes |
| 5 | Is it OK for Eric to quote this question (without names) on the website? | Multiple choice: *Yes* / *No, just for Eric* | Yes |
| 6 | Anything else you'd like to share? (drawings: please describe or email a photo separately) | Paragraph | No |

## Settings
- **Responses:**
  - **Collect email addresses: Off.** Kids' privacy matters more here than being able to reply directly.
  - **Limit to 1 response: Off.** Leave this off so people don't need to sign in.
- **Link to Sheets:** go to Responses → Link to Sheets, so you can read everything quickly at Scott Base.
- **Notifications:** go to Responses → ⋮ → *Get email notifications for new responses*.
- **No file-upload question.** File uploads make every respondent sign in to Google, which many school accounts block.

## Then
1. Click **Send → 🔗 link** and copy the long `https://docs.google.com/forms/d/e/.../viewform` URL. The embed needs the long URL, not the shortened `forms.gle` link.
2. Paste it as `formUrl` in `src/data/site.json` (or in Pages CMS under **Site settings**). The Ask a Scientist page then embeds it automatically.
