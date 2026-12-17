# Deploy checklist

Run through this before every public redeploy (and before each pitch). It holds no secrets: set values in the host's
environment settings, never in the repo. Variable meanings are in the README's environment table.

## The app (one Docker container)

| Check | Value on a public deployment | Why |
|---|---|---|
| `DEMO_PASSWORD` | **unset** | The three shared demo accounts can't be signed into with a password; visitors use **Open demo business**, which makes a private copy |
| `TRUST_PROXY` / `TRUSTED_PROXY_HOPS` | `1` / `1` behind Railway or Render (one proxy); `0` with no proxy | Rate limits key on the client address; a wrong value lets anyone spoof it |
| `RIPPLE_DEBUG_IP` | unset | Only set briefly to check the address the app sees at `/api/debug/ip` |
| `COOKIE_SECURE` | `1` (or `auto` behind an HTTPS proxy that sets `X-Forwarded-Proto` with `TRUST_PROXY=1`) | Session cookies must never travel over plain HTTP |
| Volume | persistent volume mounted at `/data`; `DATABASE_URL=/data/ripple.db` | SQLite lives there; without a volume every redeploy wipes the data |
| `PUBLIC_BASE_URL` | the public `https://` URL | Link previews (WhatsApp, LinkedIn), sitemap, Voice webhook URL; the app warns at startup when it's missing |
| `DEMO_PHONE_OVERRIDE` | your own test number, if Ripple Voice is enabled | Demo businesses may only dial this number |
| Replicas / workers | exactly one | Rate limits, the run cache, risk jobs and drafts live in process memory |
| `VITE_BRAND` (build arg) | `legacy` until PROMPT 10 flips it | Brand switch; see `rebrand-kit/ROLLBACK.md` |

After deploy:
1. `GET /api/health` returns 200.
2. Open the site on a phone over mobile data, press **Open demo business**, and check that Today shows the shortfall line.
3. Check a cookie in the browser's dev tools: `Secure` and `HttpOnly` are set.

## Before a migration or seed change
Run `scripts/backup_db.sh` (copies the SQLite file with a timestamp into `backups/`, which is git-ignored).

## The rollback deployment (`ripple-legacy`)
Keep a second service built from tag `pre-rebrand` with `VITE_BRAND=legacy`, and note its URL in
`rebrand-kit/BASELINE.md`. If the main deployment breaks on pitch day, send that URL. Details: `rebrand-kit/ROLLBACK.md`.
