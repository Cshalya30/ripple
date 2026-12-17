# PROMPT 02 — Brand tokens (A/B/C switchable), effects, Anek fonts, money formatting (owner: Parthiv). Sun 20 Dec.

Read: CLAUDE.md; `rebrand-kit/brand/tokens.css`, `brands.css`, `effects.css`; `rebrand-kit/reference/research/08_committee_verdict.md` §6; `05_visual_effects.md` §5; run_C_design.md §B.3-B.5.
Branch: `rebrand/02-tokens` from `rebrand/main`.

Do:
1. **Tokens.**
   - Copy `tokens.css`, `brands.css` and `effects.css` to `frontend/src/brand/`, loaded only when `isRebrand()`.
   - App content uses the ledger tokens (light, flat).
   - The brand layer (`--brand-dark/--brand-signature/--brand-light/--brand-tint` plus the gradient stops) comes from `[data-brand="A|B|C"]`.
   - Default rebrand direction is **A (Kraft Board)**. Switching to B or C must be a one-line env change and nothing else.
2. **Replace hard-coded colours** in components with tokens (grep for hex and `rgb(` in `frontend/src`). Old values stay reachable under `[data-brand="legacy"]`: move them into `frontend/src/brand/legacy.css` with no visual change. The legacy Playwright suite must stay green.
3. **Effects** (from effects.css):
   - `.r-grain` hero/divider gradient, `.r-kraft` paper band, `.r-flute` divider, `.r-ripple` rings.
   - Grain ONLY on the login hero panel in the app. Never behind numbers, tables or charts.
   - Use the pre-rendered `rebrand-kit/brand/assets/grain-128.png` once generated. Until then use the data-URI. Generate the PNG with `scripts/make_grain.mjs` (sharp or canvas; 128×128 monochrome noise, ≤9 KB).
4. **Fonts:**
   - Self-host Anek Latin, Kannada, Devanagari and Tamil from `@fontsource-variable/*`.
   - Preload Anek Latin only. Load the script fonts by `unicode-range`/lang. Use `font-display: swap`.
   - Verify `tnum` by rendering ₹1,11,111 over ₹8,88,888.
5. **Money:** `frontend/src/lib/money.ts`:
   - `formatPaise(paise, opts)` ALWAYS uses `Intl.NumberFormat('en-IN', {style:'currency', currency:'INR', maximumFractionDigits:0, numberingSystem:'latn'})`, whatever the UI language. kn-IN gives Western grouping, so never use it.
   - `formatLakhWords(paise, lang)` produces "₹1.39 lakh", "₹1.39 ಲಕ್ಷ" and "₹1.39 लाख".
   - Negatives use U+2212 plus a word.
   - Keep a shared JSON test table, and a Python twin in the backend that passes the same table.
6. **Kill "k" amounts** on rebrand owner screens. Add a test that greps rendered owner screens for `/\d(\.\d)?k\b/i` and fails on a match.
7. **Brand preview route** `/_brand` (rebrand builds only). It shows the A/B/C swatches, a hero sample with grain, a button, a money table and a Kannada paragraph. This is what the founders screenshot to pick A/B/C.

Exit criteria:
- [ ] Legacy suite still green (rollback intact)
- [ ] `VITE_BRAND=A|B|C` each render `/_brand` correctly; contrast script passes
- [ ] Zero hex colours in components outside the brand files
- [ ] money.ts and the Python twin pass the same table; zero "k" amounts
- [ ] Font bytes on first English load ≤60 KB; effect bytes ≤30 KB
