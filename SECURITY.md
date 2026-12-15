# Security policy

Ripple handles a business's invoices, parties and payment history, so we treat security reports seriously.

## Reporting a vulnerability

Please **do not open a public issue** for a vulnerability. Email the founders at `<add security contact email>` with:

- what you found and where (endpoint, screen or file),
- steps to reproduce, and what you expected,
- whether you tried it against a demo sandbox or anything else.

Please test only against your own local copy or a private demo sandbox ("Open demo business"), never against another
person's data. We aim to acknowledge a report within three working days.

## What the app does today

- Sessions use a cookie set by the server; passwords are stored hashed. Roles are owner, accountant and supervisor; supervisors never receive money fields.
- Every query is scoped by the business of the signed-in user.
- Writes under `/api` need an `X-Ripple: 1` header (CSRF) and bodies are limited to 256 KB.
- Login, demo creation and AI calls are rate limited (in process memory, so production runs one worker).
- There is no bank connection; Ripple stores only what is entered or imported.

Open security-relevant items are listed in [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md). Ripple makes no compliance or
certification claims.
