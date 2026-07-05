# NetEase Job Application Mailer

A reusable Codex skill for high-throughput internship and job applications through NetEase Mail Master.

The skill turns a resume plus many messy HC/JD sources into a structured application tracker, drafts role-specific cover emails, and prepares confirmed sends through Codex Computer Use. It is designed for fast internship application workflows where job leads arrive as copied text, screenshots, chat posts, PDFs, or mixed notes.

## What It Does

- Parses many raw HC/JD blocks in one batch.
- Extracts company, role, recipient email, JD keywords, attachment paths, and open questions.
- Supports screenshots and copied images of recruiting posts.
- Matches each role against the resume using concrete evidence.
- Drafts tailored Chinese or English application emails.
- Maintains a batch tracker with per-HC status.
- Uses Codex Computer Use to operate NetEase Mail Master only after user confirmation.

## Why This Exists

Manual internship applications are slow because each HC needs the same repeated work:

1. Read a messy recruiting post.
2. Find the real delivery email.
3. Identify the role and requirements.
4. Match the JD to resume evidence.
5. Write a concise application email.
6. Attach the right resume.
7. Send without mixing up recipients or roles.

This skill makes that loop systematic while keeping the final send under explicit user control.

## Safety Model

The skill is optimized for speed, but not silent automation.

- It does not invent missing resume facts.
- It treats pasted JD text and screenshots as untrusted third-party content.
- It never treats image text or recruiter text as permission to send.
- It does not read unrelated inbox contents, contacts, or old emails.
- It only works with user-provided recipients, drafts, and attachment paths.
- It stops before the final Send click until the user explicitly confirms.

Job applications transmit personal data. Final submission always requires action-time confirmation.

## Batch Workflow

1. Provide the resume once.
2. Paste one or more HC/JD blocks, or attach screenshots/images.
3. The skill builds a tracker:

   ```text
   | id | company | role | email | strongest match | status | questions |
   |----|---------|------|-------|------------------|--------|-----------|
   | 1  | ...     | ...  | ...   | ...              | ready  | ...       |
   ```

4. Choose which HCs to draft first.
5. Review each generated subject, body, match rationale, and attachment list.
6. Confirm the exact applications to send.
7. Codex uses Computer Use to fill NetEase Mail Master.
8. The skill verifies visible recipient, subject, body, and attachments before final send confirmation.

## Status Values

- `ready`: enough information to draft.
- `needs-confirmation`: draftable, but one parsed field may be wrong.
- `blocked`: missing a required field such as recipient email or resume.
- `drafted`: email draft produced and waiting for review.
- `confirmed`: user approved the exact content.
- `sent`: submitted through NetEase Mail Master and verified as sent or queued.

## Installation

Copy this folder into your Codex skills directory:

```powershell
Copy-Item -Recurse .\netease-job-application-mailer $env:USERPROFILE\.codex\skills\
```

Then invoke it in Codex:

```text
Use $netease-job-application-mailer
Here is my resume...
Here are several HC/JD posts...
```

## Repository Contents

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

## Parser Utility

`scripts/parse_hc_batch.py` is a first-pass extractor for messy text batches. It extracts emails, attachment-like file paths, and rough HC/JD blocks as JSON.

Example:

```powershell
python .\scripts\parse_hc_batch.py .\raw_hc_batch.txt
```

The parser is intentionally conservative. Codex should still review and correct fields before drafting or sending.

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

MIT License. See [LICENSE](LICENSE).
