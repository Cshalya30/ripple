# Known issues and roadmap

This is the list to turn into GitHub issues (the `gh` CLI was not available when the cleanup was done). "Verified" means it was
checked against the code during the repository cleanup; "Reported" means it comes from the independent audit of the hackathon
build and was not re-checked here. Fix each in its own pull request with a test.

## Bugs

| # | Issue | Status |
| --- | --- | --- |
| 1 | A partial-payment voice result moves the whole invoice's forecast to the promised date instead of the part. (The service documents this as a deliberate choice in `voice/service.py`; decide whether it should be.) | Reported |
| 2 | The Bolna webhook processing does not bump the business `data_version`, so cached runs may not refresh after a call result. | Reported |
| 3 | A CSV import in *merge* mode silently drops rows it cannot match. | Reported |
| 4 | Opening balance cannot be edited after setup, although a warning says it can. | Reported |
| 5 | `nan` / `inf` amounts in a CSV likely cause a 500 at approve. | Reported |
| 6 | Intake and CSV drafts are held in memory and grow without bound. | Reported |
| 7 | The CSV importer's 2 MB limit is unreachable because of the global 256 KB body limit. | Reported |
| 8 | The shared demo business can be wiped through `/api/setup/approve`, `/api/setup/csv/approve` and `/api/data/load-demo` by anyone signed in to it as owner. (`/api/data/reset` already refuses the shared demo.) | Reported |
| 9 | The Bolna webhook secret travels in the URL query string and is not compared in constant time. | Reported |
| 10 | The Dockerfile runs uvicorn with `--forwarded-allow-ips='*'`, so any client can set forwarded headers unless a trusted proxy strips them. | Verified in `Dockerfile` |
| 11 | Inviting a team member returns the temporary password in the response body. | Reported |
| 12 | `.env` is loaded inconsistently: only Munim reads it. The rest of the app needs real environment variables (`uvicorn --env-file .env`). | Verified |
| 13 | `react-router-dom` 6.30.6 has open advisories (open redirect, ReDoS). No patched 6.x exists; the fix is React Router 7, a breaking upgrade. `npm audit --omit=dev` reports 1 high and 1 moderate. | Verified |
| 14 | Some UI strings are not translated, for example the "Call customer" button in the Tamil UI. | Verified in the Tamil mobile screenshot |
| 15 | Transitive Python dependencies are not pinned (only direct ones are), and base images are pinned by tag, not digest. | Verified |

## Roadmap

1. Cash-credit / overdraft limit and drawing-power modelling (today: a single drawdown, bullet repayment).
2. Tally import (today: CSV only).
3. Configurable fix terms per business, replacing the hardcoded defaults in `services/fixes.py` (2% discount, 90% advance at 1.5% per 30 days, 10-day extension, 30% deposit).
4. Have a chartered accountant verify every tax reference: Section 37(2)(g) (earlier 43B(h)), s.269ST, s.40A(3), and the limits quoted with them. All carry `TODO(CA): verify`.
5. Add foreign keys and a real migration mechanism to the SQLite schema (or move to Postgres before running more than one replica).
6. Move rate limits, the run cache, risk jobs and drafts out of process memory so more than one worker can run.
7. Run Ripple Voice against a live Bolna account and fix whatever the first real call shows (see `docs/voice/`).
8. CA-facing outputs: stock statement, drawing-power working, CMA draft.
9. Upgrade to React Router 7 (item 13).
