# PROMPT 01 — Foundations: CI, legacy screenshot lock, budgets (owner: Parthiv). Sat 19 Dec.

Read: CLAUDE.md; `rebrand-kit/ROLLBACK.md`; `rebrand-kit/reference/personas/run_D_build.md` §1.5-1.9 and §2 (P0/P1).
Branch: `rebrand/01-foundations` from `rebrand/main`. PR into `rebrand/main`.

Do:
1. **Brand switch skeleton (no visual change yet).**
   - Add `frontend/src/brand/brand.ts` exporting `BRAND = import.meta.env.VITE_BRAND ?? 'legacy'` (type `'legacy'|'A'|'B'|'C'`) and `isRebrand()`.
   - In `main.tsx`, set `document.documentElement.dataset.brand = BRAND`.
   - When `BRAND === 'legacy'`, load ONLY the existing CSS. Rebrand CSS is imported dynamically only when `isRebrand()`, so legacy bundles stay byte-identical in behaviour.
   - Add `VITE_BRAND=legacy` to `.env.example`, and document it in README.
2. **Lock the legacy look (this is the rollback test).**
   - Playwright visual tests with a frozen clock and fixed seed, run with `VITE_BRAND=legacy`. Baselines: Login, Today (1280 and 360 wide), Khata, Munim, Engine. Store under `frontend/tests/visual/legacy/`.
   - These baselines must never be updated by later prompts. CI fails if any changes.
3. **CI** (GitHub Actions) on every PR to `rebrand/main` and `main`:
   - backend pytest, frontend tests, typecheck, lint;
   - Playwright legacy suite;
   - a second Playwright job with `VITE_BRAND=A` (empty baseline for now).
4. **Accessibility:** run `@axe-core/playwright` on the same screens. Warn on legacy; fail on serious/critical for rebrand builds.
5. **Budgets:**
   - `size-limit`: app Today route ≤170 KB gz JS.
   - Lighthouse CI on mobile (Moto G class): LCP ≤2.5 s, CLS ≤0.1. Report only now; enforce from PROMPT 06.
6. **Contrast test:** `scripts/contrast.mjs` reads `rebrand-kit/brand/tokens.css` and `brands.css` and asserts these pairs meet AA (4.5 for text; 3.0 for large text and UI):
   - text pairs listed in run_C_design.md §B.3;
   - each brand's DARK/LIGHT pair;
   - each brand's DARK-on-SIGNATURE button pair.
   - It must FAIL any rule that puts SIGNATURE text on LIGHT. That is forbidden in all directions.
7. **Live demo:** confirm the redeploy checklist (DEMO_PASSWORD unset, TRUST_PROXY, /data volume, COOKIE_SECURE=1, PUBLIC_BASE_URL) in `docs/DEPLOY.md`. Do not put secrets in the repo.

Exit criteria:
- [ ] `VITE_BRAND=legacy` build looks exactly like `pre-rebrand` (legacy baselines committed, CI green)
- [ ] CI runs both legacy and A jobs
- [ ] axe, Lighthouse and size-limit reports attached to the PR
- [ ] Contrast script passes ledger tokens and all three brands' allowed pairs
