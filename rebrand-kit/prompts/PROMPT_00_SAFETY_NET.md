# PROMPT 00 — Safety net + kit setup (paste into Claude Code in VS Code, repo root). Owner: Chirantan. Sat 19 Dec, ~1 hour.

You are working in the Ripple repo (FastAPI + SQLite backend, React/TS/Vite frontend). The folder `rebrand-kit/` holds the rebrand spec. **This prompt writes NO app code.** Its only job is to make every later change reversible.

Read first, in order:
1. `rebrand-kit/README.md`, `rebrand-kit/ROLLBACK.md`, `rebrand-kit/DECISIONS.md`, `rebrand-kit/DONE.md`
2. `rebrand-kit/brand/tokens.css`, `rebrand-kit/brand/effects.css`

Do, in this order. Stop and report if any step fails; do not improvise around a failure.

1. `git status` must be clean and you must be on an up-to-date `main` (`git pull`). If not, stop and tell me.
2. Show me `git log -1 --oneline` and `git tag -l`. Confirm `hackathon-final` exists. Confirm `pre-rebrand` does NOT exist yet.
3. Run the backend and frontend test suites on `main`. Record the pass counts in `rebrand-kit/BASELINE.md`, along with the commit sha and date. If tests fail on `main`, stop and tell me. Do not tag a red build.
4. Create an annotated tag on that commit: `git tag -a pre-rebrand -m "Last build before rebrand (hackathon + cleanup + security fixes)"`. Show me the command `git push origin pre-rebrand`, and run it only after I say yes.
5. Create the branch `rebrand/main` from `main` and push it. All later prompts branch from `rebrand/main` as `rebrand/NN-name` and open PRs into `rebrand/main`, never into `main`.
6. Copy `rebrand-kit/scripts/*.sh` to `scripts/` and make them executable. Run `scripts/rollback_check.sh` and paste its output in the PR.
7. Add a "Brand rules + rollback rules" section to `CLAUDE.md` (create it if missing), 30 lines or fewer:
   - It summarises DECISIONS.md "Locked" items.
   - It states: "Spec lives in /rebrand-kit. PRs go to rebrand/main only. Never force-push, never reset --hard, never delete tags, old CSS, old components or the legacy_textile seed before 5 Feb. Migrations additive only. Every visual change must keep VITE_BRAND=legacy rendering the old UI. Never write simulation, Monte Carlo, seed, run id, AI-powered, or 'k' amounts on owner screens."
8. Commit the kit as `rebrand-kit/` plus the CLAUDE.md change on branch `rebrand/00-setup`, and open a PR into `rebrand/main`.

Tell me to do two things by hand, because you can't:
- (a) GitHub › Settings › Branches: protect `main` (require PR, block force-push).
- (b) In Railway (or the current host), duplicate the app service as `ripple-legacy`, deploy it from tag `pre-rebrand`, and note its URL in `rebrand-kit/BASELINE.md`.

Exit criteria (tick in the PR):
- [ ] Tag `pre-rebrand` exists on origin and points at a green `main`
- [ ] `rebrand/main` exists; this PR targets it
- [ ] BASELINE.md has the sha, test counts and legacy URL (or "pending")
- [ ] CLAUDE.md rules present; no app code changed
