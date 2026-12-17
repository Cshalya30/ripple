# PROMPT 10 — Freeze, merge with a rollback point, export for the deck and video. Both founders. Sat 9 Jan.

Read: `rebrand-kit/ROLLBACK.md`, `DONE.md`.

Do:
1. **Pre-flight.**
   - Run `scripts/rollback_check.sh`.
   - The legacy Playwright suite must be green on `rebrand/main`. If it is red, stop: the rollback is broken.
   - Run `scripts/backup_db.sh` on the production database.
2. **Merge.**
   - Open a PR `rebrand/main` → `main` titled "rebrand: merge v1". Merge it with a **merge commit**, not squash or rebase, so it can be reverted as one unit.
   - Record the merge sha in `rebrand-kit/BASELINE.md`.
3. **Flip the default.** In the production env set `VITE_BRAND=<chosen A/B/C>` and `DEMO_SEED=carton`. Keep the `ripple-legacy` deployment running from tag `pre-rebrand` until after 5 Feb.
4. **Tag** `v-pitchtank-r2` on the merge commit. Deploy the app and site from the tag.
5. **Verify.**
   - Reset the demo to the box unit, and check that the ripple chain and shortfall date appear as scripted.
   - Open both the new URL and the legacy URL on a budget Android over mobile data, and note time-to-verdict.
6. **Export** to `rebrand-kit/exports/`:
   - Today verdict card PNG (2x);
   - ripple chain MP4 (1920×1080, 2 s, last frame held) plus PNG;
   - WhatsApp morning-message mock PNG;
   - stock statement PDF sample;
   - site hero PNG (desktop and mobile);
   - 3 clean product crops.
7. **Demo script.** `rebrand-kit/exports/DEMO_SCRIPT.md` covers the 90-second product segment of the video, click by click, with the exact numbers that appear.

Exit criteria:
- [ ] Merge commit sha recorded; `git revert -m 1 <sha>` dry-run explained in BASELINE.md
- [ ] Tags `pre-rebrand` and `v-pitchtank-r2` both on origin; legacy URL still live
- [ ] Exports present; demo script matches live numbers
- [ ] Pitch Tank R2 submitted before **10 Jan 11:59 AM IST**
