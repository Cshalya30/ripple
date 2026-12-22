# Known issues and roadmap

This is the list to turn into GitHub issues (the `gh` CLI was not available when the cleanup was done). "Verified" means it was
checked against the code during the repository cleanup; "Reported" means it comes from the independent audit of the hackathon
build and was not re-checked here. Fix each in its own pull request with a test.

## Bugs

| # | Issue | Status |
| --- | --- | --- |
| 1 | A partial-payment voice result moves the whole invoice's forecast to the promised date instead of the part. (The service documents this as a deliberate choice in `voice/service.py`; decide whether it should be.) | Reported |
| 2 | The Bolna webhook processing does not bump the business `data_version`, so cached runs may not refresh after a call result. | Reported |
| 3 | ~~A CSV import in *merge* mode silently drops rows it cannot match.~~ **Fixed** in `finish/v5`: records that were already there are counted as `already_there`. | Fixed |
| 4 | Opening balance cannot be edited after setup, although a warning says it can. | Reported |
| 5 | ~~`nan` / `inf` amounts in a CSV likely cause a 500 at approve.~~ **Fixed** in `finish/v5`: they are listed as invalid amounts in the preview. | Fixed |
| 6 | Intake drafts are held in memory and grow without bound. CSV and Tally uploads are now limited and expire (`services/drafts.py`). | Partly fixed |
| 7 | ~~The CSV importer's 2 MB limit is unreachable because of the global 256 KB body limit.~~ **Fixed** in `finish/v5`: the two upload paths have their own limit (`UPLOAD_BYTES` in `main.py`); everything else keeps 256 KB. | Fixed |
| 8 | ~~The shared demo business can be wiped through `/api/setup/approve`, `/api/setup/csv/approve` and `/api/data/load-demo`.~~ **Fixed** in the security-fixes PR (`fix/security-before-public-demo`): every destructive or bulk route refuses the shared demo (`SHARED_DEMO_PROTECTED`), the shared accounts have no built-in password (they cannot sign in unless `DEMO_PASSWORD` is set), and the shared demo is restored when its records change (`SHARED_DEMO_RESEED_HOURS`). Change detection follows `data_version`, so a write that does not bump it (a Guard review, a note) is not restored. | Fixed |
| 9 | ~~The Bolna webhook secret travels in the URL query string and is not compared in constant time.~~ **Fixed** in the security-fixes PR: the token is compared with `hmac.compare_digest` and masked in uvicorn's access log. It still travels in the query string, because it is not known whether Bolna can send a custom header; if it can, move the secret to a header. | Fixed (query string remains) |
| 10 | ~~The Dockerfile runs uvicorn with `--forwarded-allow-ips='*'`.~~ **Fixed** in the security-fixes PR: uvicorn starts with `--no-proxy-headers`, the app reads forwarded headers only in `core/auth.py` (`client_ip`, `request_is_https`) and only when `TRUST_PROXY=1`, and the webhook allowlist uses the same helper. | Fixed |
| 11 | Inviting a team member returns the temporary password in the response body. It is shown once by design. The response is now sent with `Cache-Control: no-store` and the password is never logged. The real fix is an invite link with a one-time token, once the app can send email. | Mitigated |
| 12 | ~~`.env` is loaded inconsistently: only Ask Ripple reads it.~~ **Fixed**: `core/env.py` loads it once at startup (real environment variables win; `RIPPLE_ENV_FILE` overrides the path), and Ask Ripple's private reader is gone. | Fixed |
| 13 | ~~`react-router-dom` 6.30.6 has open advisories (open redirect, ReDoS).~~ **Fixed** in `finish/v5`: React Router 7.18.8. `npm audit --omit=dev` reports 0. The build tools (vite, vitest, esbuild) still have advisories; they run only on a developer's machine. | Fixed |
| 14 | Some UI strings are not translated. **Partly fixed**: the shell, Today, Book, Khata and the voice-call dialog now use `lib/i18n.ts` (a test checks that Tamil and Hindi have every English key). Still English: Engine, Orders, Inventory, Settings, Setup, Ask Ripple, composed sentences with embedded components (Today's "what changed", Book's net-position line), and everything the server writes. The Tamil and Hindi additions need a native speaker's review. | Partly fixed |
| 15 | Transitive Python dependencies are not pinned (only direct ones are), and base images are pinned by tag, not digest. | Verified |

## Roadmap

1. ~~Cash-credit / overdraft limit and drawing-power modelling.~~ Done in `finish/v5`: see "Bank limit" in `docs/ENGINE.md`.
2. ~~Tally import.~~ Done in `finish/v5` for three reports, see `docs/TALLY.md`. Not yet tested on a real factory's file.
3. ~~Configurable fix terms per business.~~ Done in `finish/v5`: Settings, "Terms you can offer or get".
4. Have a chartered accountant verify every tax reference: Section 37(2)(g) (earlier 43B(h)), s.269ST, s.40A(3), and the limits quoted with them. All carry `TODO(CA): verify`.
5. Add foreign keys and a real migration mechanism to the SQLite schema (or move to Postgres before running more than one replica).
6. Move rate limits, the run cache, risk jobs and drafts out of process memory so more than one worker can run.
7. Run Ripple Voice against a live Bolna account and fix whatever the first real call shows (see `docs/voice/`).
8. ~~CA-facing outputs: stock statement, drawing-power working.~~ Done in `finish/v5`: CA client list, monthly statement, Excel and PDF. A CA still has to check the layout. A CMA draft is not built.
9. ~~Upgrade to React Router 7 (item 13).~~ Done in `finish/v5`. Next: vite and vitest, which need a major upgrade.
