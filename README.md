# Career Profile and Resume Builder

Keep your career facts in one file, `profile.json`, and build resumes from it using agent workflows in your IDE.

## How it works

1. `/build-profile` interviews you and creates `profile.json`.
2. `/update-profile` improves, adds or corrects entries.
3. `/build-resume` creates a resume from your profile.

## Project structure

```
.
├── .agent/workflows/
│   ├── build-profile.md      # Create profile.json
│   ├── update-profile.md     # Update profile.json
│   └── build-resume.md       # Build a resume
├── prompts/
│   └── profile-prompt.md     # Profile rules and JSON schema
├── output/                   # Generated resumes, reports and profile backup
├── generate_pdf.py           # PDF generation
├── match.py                  # Resume matching and cached archetypes
├── profile.json              # Source of truth for career facts
└── resume.json               # Resume data
```

## Getting started

You need an IDE with an AI agent that supports workflows in `.agent/workflows/`, and Python 3.

1. Open this folder in your IDE.
2. Check that `prompts/profile-prompt.md` contains your profile rules and schema.
3. In the agent chat, run `/build-profile`. If `profile.json` already exists, run `/update-profile` instead.
4. Run `/build-resume` and check the files in `output/`.

## Updating your profile

`/update-profile` can:

- Improve a project or add information to it
- Fix a job description
- Add a project, job, skill or certification
- Correct or remove information

It shows old and proposed values, waits for your approval, saves a backup to `output/profile_backup.json`, and validates the result. Each update replaces the previous backup.

After a profile change, the next `/build-resume` run is expected to refresh the cached resume archetypes.

## Rules for profile data

- No invented or estimated facts or metrics.
- Unknown values are `null` or `[]`.
- Bullets are 30 words or fewer.
- Dates use `YYYY-MM`.
- Personal contact details are redacted unless you approve them.

## Before you share this project

`profile.json`, `resume.json` and `output/` can contain personal data. To keep them out of git, add this to `.gitignore`:

```
profile.json
resume.json
output/
```

Files already tracked by git stay tracked until you remove them from the index. Review the prompts and scripts for personal details too.

## Review before applying

Check every resume for accuracy before sending it. Make sure you can explain each bullet in an interview.