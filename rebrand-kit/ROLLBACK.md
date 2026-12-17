# ROLLBACK — how to get the current build back, at any point

Read this before PROMPT 00. PROMPT 00 sets all of it up before any rebrand code is written.

## What "current build" means
There are two safe points, and both stay in the repo forever.

| Anchor | What it is | When to use it |
|---|---|---|
| `pre-rebrand` (tag, created by PROMPT 00) | Today's `main`: the M# hackathon build **plus** the 15 Dec cleanup and security fixes (PRs #1-#3) | **Default rollback.** Same product the judges saw, without the security holes |
| `hackathon-final` (tag, already exists) + `archive/hackathon-2026` (branch) | The raw hackathon submission | Only to show exactly what was submitted at M#. Has the demo-wipe and IP-spoofing bugs: do not deploy it publicly |

## The four layers of safety
1. **Git: nothing touches `main` until the end.**
   - All work goes to the integration branch `rebrand/main`. Each prompt is its own branch `rebrand/NN-name` with a PR into `rebrand/main`.
   - `main` changes once, in PROMPT 10, through **one merge commit**. To undo the whole rebrand, revert that one commit.
   - Turn on branch protection for `main` (Settings › Branches): require a PR, block force-push. A tag can be deleted, so also never run `git push --delete origin pre-rebrand`.
2. **Runtime switch: the old look stays one variable away.**
   - The app reads `VITE_BRAND` at build time, with values `legacy | A | B | C`. The default is `legacy` until PROMPT 10 flips it.
   - `legacy` loads only the old CSS and old screens. The rebrand lives in new files and `[data-brand]` selectors, and old components are left in place until after 5 Feb.
   - Honest limit: the switch covers looks and new screens. Changes to shared logic (money formatting, demo data, drawing power) are not switchable. Those are covered by layer 1 and layer 3.
   - Preview any time: `VITE_BRAND=legacy npm run dev` vs `VITE_BRAND=A npm run dev`.
3. **Data: the textile demo is kept, not deleted.**
   - PROMPT 04 adds a new seed (`carton`) next to the old one, renamed `legacy_textile`. `DEMO_SEED=legacy_textile` brings back Mahalakshmi Fabrics.
   - Migrations must be additive only (new tables or columns, nothing dropped or renamed) until after 5 Feb.
   - Before any migration, run `scripts/backup_db.sh`. It copies the SQLite file with a timestamp.
4. **Deploy: two URLs.**
   - Keep a `ripple-legacy` deployment built from tag `pre-rebrand` with `VITE_BRAND=legacy`. If the new build breaks on pitch day, send this URL.
   - The marketing site lives in `/site` and deploys separately, so it can never break the app.

## The rollback commands
Run `scripts/rollback_check.sh` first. It only reads, and it prints where you are. The commands below change things, so read each one before running it.

**A. "I don't like the new look, but keep the fixes"** (most likely, zero git work)
```
# set in the deploy env, then redeploy
VITE_BRAND=legacy
```

**B. "Undo the whole rebrand on main"** (after PROMPT 10 merged)
```
git checkout main && git pull
git log --merges --oneline -5            # find the "rebrand: merge" commit
git revert -m 1 <merge-sha>              # makes a NEW commit; history is kept
git push origin main                     # through a PR if branch protection is on
```

**C. "Undo before PROMPT 10"** (rebrand not merged yet)
Nothing to do. `main` is untouched. Deploy `main`, or deploy tag `pre-rebrand`.

**D. "Throw away one bad prompt's work"**
Close its PR without merging. If already merged into `rebrand/main`, run `git revert -m 1 <that merge>` on `rebrand/main`.

**E. "Pitch day emergency, nothing works"**
```
git checkout -b hotfix/legacy pre-rebrand   # exact pre-rebrand code
# deploy this branch with VITE_BRAND=legacy and DEMO_SEED=legacy_textile
```

## What not to do
- No `git reset --hard` or `git push --force` on `main` or `rebrand/main`. Use revert. Force-push destroys the rollback trail.
- Don't delete the old CSS, old components or the textile seed before 5 Feb.
- Don't move or delete the tags.

## Test the rollback once (PROMPT 01 does this)
- Build with `VITE_BRAND=legacy`.
- The Playwright legacy baselines from PROMPT 01 must still pass, pixel for pixel, at every PR.
- That test is the proof the rollback works. If it ever goes red, stop and fix it before the next prompt.
