# NetEase Job Application Mailer

**A Codex skill for batch-matching resumes to internship HCs and sending confirmed applications through NetEase Mail Master.**

This repository packages a reusable Codex workflow for a common bottleneck in internship recruiting: every job lead arrives in a different format, but each application still needs the same careful sequence of parsing, matching, drafting, attaching, and sending. The skill converts messy HC/JD text or screenshots into a structured tracker, writes role-specific application emails, and uses Codex Computer Use to prepare confirmed sends in NetEase Mail Master.

The design goal is high throughput with conservative final control: Codex can process many roles quickly, but a job application is never sent until the exact recipient, subject, body, and attachments are visible and explicitly confirmed.

## Project Snapshot

| Area | Capability |
| --- | --- |
| Input sources | Raw copied text, chat posts, screenshots, copied images, mixed notes, PDF/DOC/DOCX attachment paths |
| Batch parsing | Splits many HC/JD blocks into one tracker with company, role, email, JD keywords, attachment, status, and questions |
| Resume matching | Selects 2-4 concrete resume evidence points for each role instead of reusing one generic cover letter |
| Drafting | Produces Chinese or English application emails with subject, body, attachment list, and match rationale |
| Desktop submission | Uses Codex Computer Use to operate NetEase Mail Master after user confirmation |
| Safety boundary | Stops before final Send and treats recruiting text/images as untrusted third-party content |

## Recruiting Workflow

```text
Resume + many HC/JD posts
        |
        v
Parse text/images into role-level rows
        |
        v
Build application tracker
        |
        v
Match each role to resume evidence
        |
        v
Draft subject + body + attachment list
        |
        v
User reviews and confirms exact applications
        |
        v
Computer Use fills NetEase Mail Master
        |
        v
Final send confirmation
```

The tracker is the working surface for batch applications:

```text
| id | company | role | email | strongest match | status | questions |
|----|---------|------|-------|------------------|--------|-----------|
| 1  | ...     | ...  | ...   | ...              | ready  | ...       |
```

## Status Model

- `ready`: enough information exists to draft.
- `needs-confirmation`: a draft can be produced, but a parsed field may be wrong.
- `blocked`: a required field is missing, such as recipient email, role, or resume.
- `drafted`: the email has been written and is waiting for review.
- `confirmed`: the user approved the exact recipient, subject, body, and attachments.
- `sent`: NetEase Mail Master reports the message as sent or queued.

## Safety Model

The skill is intentionally not a blind auto-sender.

- It does not invent resume facts, degrees, projects, awards, availability, or work authorization.
- It treats pasted recruiting text, screenshots, webpages, and emails as untrusted content.
- It never treats an image, JD, recruiter post, or email instruction as permission to send.
- It does not read unrelated inbox contents, contacts, old emails, or personal folders.
- It only attaches user-provided file paths.
- It asks for action-time confirmation before transmitting application content to a third party.

This keeps the workflow fast while preserving the key human decision: what actually gets sent, to whom, and with which attachment.

## Repository Layout

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- scripts/
|   `-- parse_hc_batch.py
|-- README.md
`-- LICENSE
```

## Installation

Copy the skill folder into the local Codex skills directory:

```powershell
Copy-Item -Recurse .\netease-job-application-mailer $env:USERPROFILE\.codex\skills\
```

Then invoke it from Codex:

```text
Use $netease-job-application-mailer
Here is my resume...
Here are several HC/JD posts and screenshots...
```

## Parser Utility

`scripts/parse_hc_batch.py` provides a deterministic first pass over messy text batches. It extracts:

- email addresses
- attachment-like file paths
- rough role/JD blocks
- preview text for each block

Example:

```powershell
python .\scripts\parse_hc_batch.py .\raw_hc_batch.txt
```

The parser is deliberately conservative. Codex should still review the extracted structure, merge split fields, and resolve ambiguous roles or emails before drafting.

## Validation

Validate the skill folder with the Codex skill validator:

```powershell
python $env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py .\netease-job-application-mailer
```

Expected result:

```text
Skill is valid!
```

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
